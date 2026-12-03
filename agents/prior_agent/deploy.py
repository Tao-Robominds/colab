from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Callable

from prior_agent.client import OpusClient, env_with_file, parse_action
from prior_agent.experience import load_all_experience_pages
from prior_agent.loop import api_model_for, seal_prediction
from prior_agent.runner import (
    clone_params,
    filter_overrides,
    model_slug,
    relay_output,
    start_stage_from_overrides,
)


ChatFn = Callable[[list[dict[str, str]]], str]

SAFEGUARD_IDS = (
    "surface_support",
    "joint_agreement",
    "ring_coverage_min",
)

DEPLOY_INSTRUCTIONS = """
You are the prior agent for CoLab_V2 deployment tuning on scan 5-1.

Family: complex. Baseline pack: configs/families/complex. Do not edit that pack.
Output: data/deployment/5-1/<model>/tune. Stages 1-5 only. Do not run evaluation.
Do not read ground truth. Do not open data/development/5-1. Do not ask for mean IoU.

Target: frozen proxy score 0.85 under staggered_quality_v2.
Keep rule: proxy rise greater than 0.01 versus the parent, and no fall among
surface_support, joint_agreement, and ring_coverage_min.

Wisdom under dikw/wisdom is a guideline only. It was measured on a 5.5 m, 6-segment,
repeating-K tunnel. This scan is 7.5 m, 7 segments, irregular K. Translate mechanisms
onto the complex pack. Do not copy 2.70-2.79 denoise radii, ring-2 shifts, or 6-class
label ids. Prefer one-knob tries: denoise band near 3.65-3.9, angle near 9.8, mirror,
proud cut, dark cut. If a wisdom-guided try fails the keep rule, drop that mechanism.

Allowed actions:
1. full_run — clone the complex pack (or a parent pack) and run stages 1-5.
2. replay — source_arm required; resume from the earliest overridden stage (2-5).
3. stop — only when full runs are spent or the kept proxy has reached 0.85.

Reply with one JSON object only:
{
  "action": "full_run" | "replay" | "stop",
  "name": "arm_name",
  "rationale": "short",
  "predicted_proxy": 0.0,
  "predicted_cloud_change": "feature units only",
  "falsifier": "feature units only",
  "overrides": {"parameters_sam.json": {"mirror_k_geometry": true}},
  "source_arm": "optional existing arm for replay",
  "stop_reason": "optional"
}
""".strip()


def case_root_for_family(root: Path, family: str) -> Path:
    return Path(root) / "sam4tun" / family


def keep_decision(
    parent_proxy: float | None,
    child_proxy: float,
    parent_safeguards: dict | None,
    child_safeguards: dict,
    *,
    min_rise: float = 0.01,
) -> bool:
    if parent_proxy is None:
        return True
    if float(child_proxy) - float(parent_proxy) <= float(min_rise):
        return False
    parent_safeguards = parent_safeguards or {}
    for key in SAFEGUARD_IDS:
        before = parent_safeguards.get(key)
        after = child_safeguards.get(key)
        if before is None or after is None:
            return False
        if float(after) < float(before):
            return False
    return True


def score_final_csv(
    final_csv: Path,
    proxy_path: Path,
    *,
    lining_label_max: int = 7,
) -> dict:
    src = str(Path(__file__).resolve().parents[2] / "src")
    if src not in sys.path:
        sys.path.insert(0, src)
    from rsi4tun.quality_proxy import (
        load_proxy_record,
        load_standing_proxy,
        measure_from_final_csv,
        predict_with_proxy_record,
        proxy_formula_present,
    )

    if not proxy_formula_present(proxy_path, version="v2"):
        raise ValueError(f"proxy_absent:{proxy_path}")
    record = load_proxy_record(proxy_path, version="v2")
    measured = measure_from_final_csv(
        Path(final_csv),
        lining_label_max=lining_label_max,
    )
    proxy = load_standing_proxy(proxy_path, version="v2")
    features = dict(measured["features"])
    score = float(predict_with_proxy_record(features, proxy, record))
    return {
        "proxy_id": record.get("proxy_id") or proxy.proxy_id,
        "proxy_score": score,
        "features": features,
        "safeguards": dict(measured["safeguards"]),
        "intensity_floor": measured.get("intensity_floor"),
        "lining_label_max": int(lining_label_max),
    }


def _pipeline_env(
    root: Path,
    tune_root: Path,
    params_dir: Path,
    scan_path: Path,
    subset_id: str,
    family: str,
) -> dict:
    case_root = case_root_for_family(root, family)
    env = os.environ.copy()
    env["MPLBACKEND"] = "Agg"
    env["PROXY4TUN_OUT_ROOT"] = str(tune_root)
    env["PROXY4TUN_INPUT_TXT"] = str(scan_path)
    env["PROXY4TUN_PARAMS_DIR"] = str(params_dir)
    env["PROXY4TUN_TUNNEL_META"] = str(root / "configs/meta/tunnel_meta.json")
    env["PROXY4TUN_SUBSET"] = subset_id
    env["PYTHONPATH"] = os.pathsep.join(
        [
            str(case_root),
            str(root / "sam4tun/segment-anything"),
            str(root / "src"),
            env.get("PYTHONPATH", ""),
        ]
    )
    return env


def _python(root: Path) -> str:
    python = root / "venv/bin/python"
    return str(python) if python.is_file() else sys.executable


def run_complex_stages(
    root: Path,
    tune_root: Path,
    arm_name: str,
    params_dir: Path,
    scan_path: Path,
    subset_id: str,
    *,
    family: str = "complex",
    through_stage: int = 5,
    start_stage: int = 1,
) -> Path:
    if through_stage > 5:
        raise ValueError("deployment_forbids_evaluation_stage")
    if not 1 <= start_stage <= through_stage:
        raise ValueError(f"stage_range_invalid:{start_stage}:{through_stage}")
    root = Path(root)
    tune_root = Path(tune_root)
    dest = tune_root / arm_name
    case_root = case_root_for_family(root, family)
    env = _pipeline_env(root, tune_root, params_dir, scan_path, subset_id, family)
    exe = _python(root)
    stage_log = tune_root / f"{arm_name}_stages.log"
    if start_stage == 1:
        if dest.exists():
            shutil.rmtree(dest)
        command = [
            exe,
            "-u",
            str(case_root / "run_stages.py"),
            arm_name,
            "--through-stage",
            str(through_stage),
            "--out-root",
            str(tune_root),
            "--input",
            str(scan_path),
        ]
        proc = subprocess.Popen(
            command,
            cwd=str(root),
            env=env,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
        )
        assert proc.stdout is not None
        with stage_log.open("wb") as log_fp:
            relay_output(proc.stdout, log_fp)
        code = proc.wait()
        if code != 0:
            raise subprocess.CalledProcessError(code, command)
        return dest

    scripts = {
        1: "1_unfolding.py",
        2: "2_denoising.py",
        3: "3_enhancing.py",
        4: "4_detection.py",
        5: "5_sam.py",
    }
    with stage_log.open("ab") as log_fp:
        for stage in range(start_stage, through_stage + 1):
            script = case_root / scripts[stage]
            command = [exe, "-u", str(script), arm_name]
            proc = subprocess.Popen(
                command,
                cwd=str(root),
                env=env,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
            )
            assert proc.stdout is not None
            relay_output(proc.stdout, log_fp)
            code = proc.wait()
            if code != 0:
                raise subprocess.CalledProcessError(code, command)
    return dest


def _delete_from_stage(dest: Path, start_stage: int) -> None:
    outputs = {
        1: ("unwrapped.csv",),
        2: ("denoised.csv",),
        3: (
            "enhanced.csv",
            "depth_map.npy",
            "depth_map.png",
            "depth_map_outlier.npy",
            "depth_map_viridis.png",
            "pixel_to_point.pkl",
        ),
        4: (
            "initial_points.csv",
            "detected_lines.png",
            "initial_prompt_points.png",
            "k_row_gate.json",
        ),
        5: (
            "results.pkl",
            "final.csv",
            "only_label.csv",
            "segmentation_results.png",
            "sam_depth_input.png",
            "sam_sample_block.png",
        ),
    }
    for stage in range(start_stage, 6):
        for name in outputs.get(stage, ()):
            path = dest / name
            if path.is_dir():
                shutil.rmtree(path)
            elif path.is_file():
                path.unlink()


def run_deployment_arm(
    root: Path,
    *,
    tunnel_id: str,
    model_id: str,
    name: str,
    overrides: dict | None = None,
    source_arm: str | None = None,
    action: str = "full_run",
    family: str = "complex",
    proxy_path: Path | None = None,
    predicted_cloud_change: str = "",
    falsifier: str = "",
    rationale: str = "",
) -> dict:
    root = Path(root)
    slug = model_slug(model_id)
    tune_root = root / "data/deployment" / tunnel_id / slug / "tune"
    tune_root.mkdir(parents=True, exist_ok=True)
    family_dir = root / "configs/families" / family
    scan_path = root / "data/scans" / f"{tunnel_id}.txt"
    proxy_path = Path(
        proxy_path or root / "dikw/wisdom" / f"{family}_miou_proxy.md"
    )
    overrides = filter_overrides(overrides or {})

    source_arm = (source_arm or "").strip() or None
    parent_entry = None
    if source_arm:
        parent_path = tune_root / f"{source_arm}_result.json"
        if parent_path.is_file():
            parent_entry = json.loads(parent_path.read_text())
    elif name != "baseline_complex_pack":
        prior_rows = load_deployment_arms(root, tunnel_id, model_id)
        kept_prior = [row for row in prior_rows if row.get("kept")]
        if kept_prior:
            parent_entry = max(
                kept_prior,
                key=lambda row: float(row.get("proxy_score") or 0.0),
            )

    if action == "full_run":
        base = family_dir
        if source_arm:
            source_params = tune_root / "params" / source_arm
            if source_params.is_dir():
                base = source_params
        params_dir = clone_params(base, tune_root / "params" / name, overrides)
        run_dir = run_complex_stages(
            root,
            tune_root,
            name,
            params_dir,
            scan_path,
            tunnel_id,
            family=family,
            through_stage=5,
            start_stage=1,
        )
    elif action == "replay":
        if not source_arm:
            raise ValueError("replay_requires_source_arm")
        source_dir = tune_root / source_arm
        if not source_dir.is_dir():
            raise FileNotFoundError(f"replay_source_missing:{source_arm}")
        start_stage = start_stage_from_overrides(overrides)
        if start_stage == 1:
            raise ValueError("unfolding_requires_full_run")
        if start_stage > 5:
            raise ValueError("deployment_forbids_evaluation_stage")
        source_params = tune_root / "params" / source_arm
        base = source_params if source_params.is_dir() else family_dir
        params_dir = clone_params(base, tune_root / "params" / name, overrides)
        dest = tune_root / name
        if dest.exists():
            shutil.rmtree(dest)
        shutil.copytree(source_dir, dest)
        _delete_from_stage(dest, start_stage)
        run_dir = run_complex_stages(
            root,
            tune_root,
            name,
            params_dir,
            scan_path,
            tunnel_id,
            family=family,
            through_stage=5,
            start_stage=start_stage,
        )
    else:
        raise ValueError(f"unsupported_action:{action}")

    src = str(Path(__file__).resolve().parents[2] / "src")
    if src not in sys.path:
        sys.path.insert(0, src)
    from rsi4tun.quality_proxy import proxy_formula_present

    parent_proxy = None if parent_entry is None else parent_entry.get("proxy_score")
    parent_safe = None if parent_entry is None else parent_entry.get("safeguards")
    parent_name = source_arm
    if parent_name is None and parent_entry is not None:
        parent_name = parent_entry.get("arm")
    if proxy_formula_present(proxy_path, version="v2"):
        scored = score_final_csv(
            run_dir / "final.csv",
            proxy_path,
            lining_label_max=7,
        )
        kept = keep_decision(
            parent_proxy,
            scored["proxy_score"],
            parent_safe,
            scored["safeguards"],
        )
        delta = None
        if parent_proxy is not None:
            delta = float(scored["proxy_score"]) - float(parent_proxy)
    else:
        scored = {
            "proxy_id": None,
            "proxy_score": None,
            "features": {},
            "safeguards": {},
            "intensity_floor": None,
        }
        kept = False
        delta = None
    entry = {
        "arm": name,
        "model": slug,
        "action": action,
        "parent": parent_name,
        "overrides": overrides,
        "proxy_id": scored["proxy_id"],
        "proxy_score": scored["proxy_score"],
        "parent_proxy_score": parent_proxy,
        "proxy_delta": delta,
        "cloud_features": scored["features"],
        "safeguards": scored["safeguards"],
        "intensity_floor": scored.get("intensity_floor"),
        "lining_label_max": 7,
        "kept": kept,
        "proxy_status": (
            "development_fit_pending"
            if scored["proxy_id"] is not None
            else "proxy_absent"
        ),
        "min_rise": 0.01,
        "family": family,
        "predicted_cloud_change": predicted_cloud_change,
        "falsifier": falsifier,
        "rationale": rationale,
    }
    (tune_root / f"{name}_result.json").write_text(json.dumps(entry, indent=2) + "\n")
    return entry


def load_deployment_arms(
    root: Path,
    tunnel_id: str,
    model_id: str,
) -> list[dict]:
    tune_root = Path(root) / "data/deployment" / tunnel_id / model_slug(model_id) / "tune"
    rows = []
    if not tune_root.is_dir():
        return rows
    for path in sorted(tune_root.glob("*_result.json")):
        entry = json.loads(path.read_text())
        if "proxy_score" not in entry:
            continue
        if not entry.get("arm"):
            entry["arm"] = path.name[: -len("_result.json")]
        rows.append(entry)
    rows.sort(
        key=lambda row: (
            -float(row.get("proxy_score") or 0.0),
            str(row.get("arm") or ""),
        )
    )
    return rows


def rebuild_deployment_shelves(
    root: Path,
    tunnel_id: str = "5-1",
    model_id: str = "grok",
    *,
    family: str = "complex",
    proxy_id: str = "staggered_quality_v2",
) -> dict[str, Path]:
    return {}


def _best_kept(rows: list[dict]) -> dict:
    kept = [row for row in rows if row.get("kept")]
    if kept:
        return max(kept, key=lambda row: float(row.get("proxy_score") or 0.0))
    if rows:
        return max(rows, key=lambda row: float(row.get("proxy_score") or 0.0))
    return {"arm": None, "proxy_score": 0.0}


def run_deployment_episode(
    root: Path,
    *,
    tunnel_id: str = "5-1",
    target: float = 0.85,
    max_full_runs: int = 12,
    model_id: str = "grok",
    family: str = "complex",
    chat: ChatFn | None = None,
    run_arm: Callable[..., dict] | None = None,
) -> dict:
    root = Path(root).resolve()
    slug = model_slug(model_id)
    tune_root = root / "data/deployment" / tunnel_id / slug / "tune"
    tune_root.mkdir(parents=True, exist_ok=True)
    if chat is None:
        env = env_with_file(root)
        chat_model = api_model_for(root, model_id)
        if model_id == "grok" and not env.get("LLM_MODEL_GROK"):
            chat_model = env.get("LLM_MODEL_OPUS", "claude-opus-5.5")
        client = OpusClient(root, model=chat_model)
        chat = client.complete
    if run_arm is None:
        run_arm = run_deployment_arm

    history = load_deployment_arms(root, tunnel_id, model_id)
    done = {row["arm"] for row in history}
    full_runs = sum(1 for row in history if row.get("action") == "full_run")
    best = _best_kept(history)

    if "baseline_complex_pack" not in done:
        entry = run_arm(
            root,
            tunnel_id=tunnel_id,
            model_id=model_id,
            name="baseline_complex_pack",
            overrides={},
            action="full_run",
            family=family,
            predicted_cloud_change="unmodified complex pack on 5-1",
            falsifier="pipeline fails before final.csv",
            rationale="Baseline copy of configs/families/complex with no overrides.",
        )
        history.append(entry)
        done.add(entry["arm"])
        full_runs += 1
        best = _best_kept(history)
        rebuild_deployment_shelves(root, tunnel_id, model_id, family=family)

    experience = load_all_experience_pages(root)
    system = "\n\n".join(
        [
            DEPLOY_INSTRUCTIONS,
            "Loaded tune experience (guideline only; geometry may not transfer):",
            experience,
        ]
    )
    notice: dict | None = None
    while full_runs < max_full_runs and float(best.get("proxy_score") or 0.0) < target:
        payload = {
            "tunnel_id": tunnel_id,
            "family": family,
            "target_proxy": target,
            "full_runs_left": max_full_runs - full_runs,
            "best_kept": {
                "arm": best.get("arm"),
                "proxy_score": best.get("proxy_score"),
                "safeguards": best.get("safeguards"),
            },
            "history": [
                {
                    "arm": row.get("arm"),
                    "action": row.get("action"),
                    "parent": row.get("parent"),
                    "proxy_score": row.get("proxy_score"),
                    "proxy_delta": row.get("proxy_delta"),
                    "kept": row.get("kept"),
                    "overrides": row.get("overrides"),
                    "safeguards": row.get("safeguards"),
                    "cloud_features": row.get("cloud_features"),
                }
                for row in history
            ],
        }
        if notice:
            payload["notice"] = notice
        raw = chat(
            [
                {"role": "system", "content": system},
                {"role": "user", "content": json.dumps(payload, indent=2)},
            ]
        )
        notice = None
        try:
            action = parse_action(raw)
        except (ValueError, json.JSONDecodeError) as exc:
            notice = {"error": "action_json_invalid", "detail": str(exc)}
            continue
        name = str(action.get("name") or f"arm_{len(history) + 1}")
        if name in done:
            notice = {"error": "arm_name_already_scored", "name": name}
            continue
        prediction_path = tune_root / f"{name}_PREDICTION.md"
        seal_prediction(
            prediction_path,
            {
                "action": action.get("action"),
                "predicted_miou": action.get("predicted_proxy")
                or action.get("predicted_miou")
                or 0.0,
                "rationale": action.get("rationale") or "",
                "name": name,
                "overrides": action.get("overrides") or {},
                "source_arm": action.get("source_arm"),
                "predicted_cloud_change": action.get("predicted_cloud_change") or "",
                "falsifier": action.get("falsifier") or "",
            },
        )
        kind = action.get("action")
        if kind == "stop":
            if full_runs < max_full_runs and float(best.get("proxy_score") or 0.0) < target:
                notice = {
                    "error": "stop_rejected_budget_remaining",
                    "full_runs_left": max_full_runs - full_runs,
                    "best_proxy": best.get("proxy_score"),
                    "target_proxy": target,
                }
                prediction_path.unlink(missing_ok=True)
                continue
            break
        try:
            entry = run_arm(
                root,
                tunnel_id=tunnel_id,
                model_id=model_id,
                name=name,
                overrides=action.get("overrides") or {},
                source_arm=action.get("source_arm"),
                action=kind,
                family=family,
                predicted_cloud_change=str(action.get("predicted_cloud_change") or ""),
                falsifier=str(action.get("falsifier") or ""),
                rationale=str(action.get("rationale") or ""),
            )
        except Exception as exc:
            notice = {"error": "arm_failed", "detail": str(exc), "name": name}
            prediction_path.unlink(missing_ok=True)
            continue
        history.append(entry)
        done.add(entry["arm"])
        if entry.get("action") == "full_run":
            full_runs += 1
        best = _best_kept(history)
        rebuild_deployment_shelves(root, tunnel_id, model_id, family=family)

    shelves = rebuild_deployment_shelves(root, tunnel_id, model_id, family=family)
    return {
        "reached_target": float(best.get("proxy_score") or 0.0) >= target,
        "best": best,
        "full_runs": full_runs,
        "arms": len(history),
        "model_id": model_id,
        "tune_root": str(tune_root),
        "shelves": {key: str(path) for key, path in shelves.items()},
    }


def main(argv: list[str] | None = None) -> int:
    import argparse

    parser = argparse.ArgumentParser(prog="prior_agent.deploy")
    parser.add_argument("--root", type=Path, default=Path.cwd())
    parser.add_argument("--tunnel-id", default="5-1")
    parser.add_argument("--target", type=float, default=0.85)
    parser.add_argument("--max-full-runs", type=int, default=12)
    parser.add_argument("--model-id", default="grok")
    parser.add_argument("--family", default="complex")
    parser.add_argument(
        "--baseline-only",
        action="store_true",
        help="Run only the unmodified complex pack.",
    )
    args = parser.parse_args(argv)
    root = args.root.resolve()
    if args.baseline_only:
        entry = run_deployment_arm(
            root,
            tunnel_id=args.tunnel_id,
            model_id=args.model_id,
            name="baseline_complex_pack",
            overrides={},
            action="full_run",
            family=args.family,
            predicted_cloud_change="unmodified complex pack on 5-1",
            falsifier="pipeline fails before final.csv",
            rationale="Baseline copy of configs/families/complex with no overrides.",
        )
        shelves = rebuild_deployment_shelves(
            root, args.tunnel_id, args.model_id, family=args.family
        )
        print(
            json.dumps(
                {
                    "arm": entry["arm"],
                    "proxy_score": entry["proxy_score"],
                    "kept": entry["kept"],
                    "shelves": {key: str(path) for key, path in shelves.items()},
                }
            ),
            flush=True,
        )
        return 0
    summary = run_deployment_episode(
        root,
        tunnel_id=args.tunnel_id,
        target=args.target,
        max_full_runs=args.max_full_runs,
        model_id=args.model_id,
        family=args.family,
    )
    print(json.dumps(summary), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
