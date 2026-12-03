from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path
from typing import Callable

from prior_agent.artifacts import write_arm_diff
from prior_agent.client import OpusClient, env_with_file, parse_action
from prior_agent.dikw import rebuild_tune_shelves
from prior_agent.experience import load_all_experience_pages, render_experience_page
from prior_agent.prompt import build_system_prompt, load_identity
from prior_agent.runner import (
    clone_params,
    model_slug,
    parse_performance,
    replay_pipeline,
    run_full_pipeline,
    spill_count,
    start_stage_from_overrides,
)


def api_model_for(root: Path, model_id: str | None) -> str | None:
    """Map a tune-directory model id to the hub chat model name."""
    if model_id is None:
        return None
    if model_id == "opus":
        return env_with_file(root).get("LLM_MODEL_OPUS", "claude-opus-5.5")
    return model_id


ChatFn = Callable[[list[dict[str, str]]], str]
RunFullFn = Callable[[Path, Path, str, Path, Path, str], Path]
ReplayFn = Callable[[Path, Path, str, str, Path, Path, str, int], Path]

_KNOB_KEYS = (
    "ring_label_shifts",
    "ring_theta_split",
    "dark_lining_below",
    "proud_radius_m",
    "proud_residual_mm",
    "angle",
    "mirror_k_geometry",
    "template_scale",
    "K_height",
    "AB_height",
    "mask_r_low",
    "mask_r_high",
)


def evidence_message(
    tunnel_id: str,
    history: list[dict],
    full_runs_left: int,
    target: float,
    best: dict,
    notice: dict | None = None,
    prior_best: list[dict] | None = None,
) -> str:
    payload = {
        "tunnel_id": tunnel_id,
        "target_miou": target,
        "full_runs_left": full_runs_left,
        "best": best,
        "history": history,
        "prior_best": prior_best or [],
    }
    if notice:
        payload["notice"] = notice
    return json.dumps(payload, indent=2)


def seal_prediction(path: Path, action: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    required = ("action", "predicted_miou", "rationale")
    for key in required:
        if key not in action:
            raise ValueError(f"prediction_missing:{key}")
    path.write_text(json.dumps(action, indent=2) + "\n")


def load_completed(tune_root: Path) -> list[dict]:
    entries = []
    for path in sorted(tune_root.glob("*_result.json")):
        entry = json.loads(path.read_text())
        if not entry.get("name"):
            entry["name"] = path.name[: -len("_result.json")]
        entries.append(entry)
    return entries


def _arm_knobs(tune_root: Path, entry: dict) -> dict:
    knobs: dict = {}
    name = entry.get("name")
    if name:
        denoise = tune_root / "params" / name / "parameters_denoising.json"
        if denoise.is_file():
            data = json.loads(denoise.read_text())
            for key in ("mask_r_low", "mask_r_high"):
                if key in data:
                    knobs[key] = data[key]
        sam = tune_root / "params" / name / "parameters_sam.json"
        if sam.is_file():
            data = json.loads(sam.read_text())
            for key in _KNOB_KEYS:
                if key in data:
                    knobs[key] = data[key]
    for key in _KNOB_KEYS:
        if key in entry:
            knobs[key] = entry[key]
    overrides = entry.get("overrides") or {}
    if isinstance(overrides, dict):
        for patch in overrides.values():
            if isinstance(patch, dict):
                for key, value in patch.items():
                    if key in _KNOB_KEYS:
                        knobs[key] = value
    return knobs


def load_prior_best(root: Path, tunnel_id: str) -> list[dict]:
    development = root / "data/development" / tunnel_id
    if not development.is_dir():
        return []
    rows: list[dict] = []
    for model_dir in sorted(p for p in development.iterdir() if p.is_dir()):
        tune_root = model_dir / "tune"
        if not tune_root.is_dir():
            continue
        best_entry = None
        best_miou = float("-inf")
        for entry in load_completed(tune_root):
            miou = entry.get("mIoU")
            if miou is None:
                continue
            if float(miou) > best_miou:
                best_miou = float(miou)
                best_entry = entry
        if best_entry is None:
            continue
        rows.append(
            {
                "model": model_dir.name,
                "name": best_entry.get("name"),
                "mIoU": best_entry.get("mIoU"),
                "parent": best_entry.get("source_arm")
                or best_entry.get("source_stack"),
                "classes": best_entry.get("classes") or {},
                "knobs": _arm_knobs(tune_root, best_entry),
            }
        )
    return rows


def attach_arm_quality(root: Path, tune_root: Path, entry: dict) -> dict:
    quality = entry.get("quality")
    if isinstance(quality, dict) and "intensity_floor" in quality:
        return entry
    name = entry.get("name")
    if not name:
        return entry
    final_csv = tune_root / name / "final.csv"
    if not final_csv.is_file():
        return entry
    src = str(root / "src")
    if src not in sys.path:
        sys.path.insert(0, src)
    from rsi4tun.quality_proxy import write_arm_measurement

    try:
        quality = write_arm_measurement(tune_root, name)
    except ValueError:
        return entry
    entry["quality"] = quality
    result_path = tune_root / f"{name}_result.json"
    if result_path.is_file():
        result_path.write_text(json.dumps(entry, indent=2) + "\n")
    return entry


def clear_incomplete_arm(tune_root: Path, name: str) -> None:
    if (tune_root / f"{name}_result.json").is_file():
        return
    arm_dir = tune_root / name
    if arm_dir.exists():
        shutil.rmtree(arm_dir)
    for suffix in ("_PREDICTION.md", "_diff.json", "_stages.log"):
        path = tune_root / f"{name}{suffix}"
        if path.is_file():
            path.unlink()
    params = tune_root / "params" / name
    if params.exists():
        shutil.rmtree(params)


def _clone_source_params(
    family_dir: Path,
    tune_root: Path,
    source_arm: str | None,
    dest: Path,
    overrides: dict,
    *,
    family: str | None = None,
) -> Path:
    if source_arm:
        source_params = tune_root / "params" / source_arm
        base = source_params if source_params.is_dir() else family_dir
    else:
        base = family_dir
    return clone_params(base, dest, overrides, family=family)


def run_episode(
    root: Path,
    tunnel_id: str = "1-1",
    target: float | None = None,
    max_full_runs: int = 12,
    model_id: str | None = None,
    chat: ChatFn | None = None,
    run_full: RunFullFn | None = None,
    run_replay: ReplayFn | None = None,
    write_wisdom: bool = True,
) -> dict:
    root = root.resolve()
    if chat is None:
        client = OpusClient(root, model=api_model_for(root, model_id))
        chat = client.complete
        if model_id is None:
            model_id = "opus" if client.model else "model"
    if model_id is None:
        model_id = "model"
    slug = model_slug(model_id)
    tune_root = root / "data/development" / tunnel_id / slug / "tune"
    tune_root.mkdir(parents=True, exist_ok=True)
    from prior_agent.plan_rules import (
        MAX_NO_RISE,
        apply_try_result,
        family_for_tunnel,
        plan_stopped,
        target_for_family,
    )

    family = family_for_tunnel(tunnel_id)
    family_dir = root / "configs/families" / (
        "staggered" if family == "sample" else family
    )
    if tunnel_id == "sample":
        family_dir = root / "configs/families/sample"
    if target is None:
        target = target_for_family(family)
    scan_path = root / "data/scans" / f"{tunnel_id}.txt"
    identity_path = root / ".cursor/rules/private/identity.mdc"
    identity = load_identity(identity_path) if identity_path.is_file() else ""
    experience = load_all_experience_pages(root)
    system = build_system_prompt(identity, experience)
    prior_best = load_prior_best(root, tunnel_id)
    if run_full is None:
        run_full = run_full_pipeline
    if run_replay is None:
        run_replay = replay_pipeline

    history = load_completed(tune_root)
    if tunnel_id == "1-1":
        history = [
            attach_arm_quality(root, tune_root, entry) for entry in history
        ]
    done_names = {entry["name"] for entry in history}
    for path in sorted(tune_root.glob("*_PREDICTION.md")):
        name = path.name[: -len("_PREDICTION.md")]
        if name not in done_names:
            clear_incomplete_arm(tune_root, name)

    full_runs = 0
    best = {"name": None, "mIoU": 0.0}
    for entry in history:
        if entry.get("action") == "full_run":
            full_runs += 1
        if entry.get("kept") and entry.get("mIoU", 0) > best["mIoU"]:
            best = {"name": entry["name"], "mIoU": entry["mIoU"]}
        elif entry.get("mIoU", 0) > best["mIoU"] and best["name"] is None:
            best = {"name": entry["name"], "mIoU": entry["mIoU"]}
    parent_arm = best["name"] or ""
    parent_miou = float(best["mIoU"] or 0.0)
    no_rise = 0
    for entry in reversed(history):
        if entry.get("kept") and float(entry.get("mIoU") or 0.0) + 1e-12 >= parent_miou:
            break
        if entry.get("action") == "stop":
            continue
        no_rise += 1

    system_message = {"role": "system", "content": system}
    notice: dict | None = None

    while not plan_stopped(parent_miou, no_rise, target=target) and full_runs < max_full_runs:
        raw = chat(
            [
                system_message,
                {
                    "role": "user",
                    "content": evidence_message(
                        tunnel_id,
                        history,
                        max_full_runs - full_runs,
                        target,
                        best,
                        notice,
                        prior_best=prior_best,
                    ),
                },
            ]
        )
        notice = None
        try:
            action = parse_action(raw)
        except (ValueError, json.JSONDecodeError) as exc:
            notice = {
                "error": "action_json_invalid",
                "detail": str(exc),
                "hint": (
                    "Reply with one JSON object only: action, name, "
                    "rationale, predicted_miou, and optional overrides."
                ),
            }
            continue
        name = str(action.get("name") or f"arm_{len(history) + 1}")
        if name in done_names:
            notice = {
                "error": "arm_name_already_scored",
                "name": name,
                "hint": "Choose a new name. Completed arms are in history.",
            }
            continue
        prediction_path = tune_root / f"{name}_PREDICTION.md"
        seal_prediction(prediction_path, action)
        if not prediction_path.is_file():
            raise RuntimeError("prediction_not_sealed")

        kind = action.get("action")
        if kind == "stop":
            if not plan_stopped(parent_miou, no_rise, target=target):
                notice = {
                    "error": "stop_rejected_budget_remaining",
                    "full_runs_left": max_full_runs - full_runs,
                    "no_rise": no_rise,
                    "no_rise_budget": MAX_NO_RISE,
                    "best_miou": parent_miou,
                    "target_miou": target,
                    "hint": (
                        "Do not stop while the no-rise budget remains and mean "
                        "IoU is below the target. A rise resets the 10-try budget."
                    ),
                }
                prediction_path.unlink(missing_ok=True)
                continue
            history.append(
                {
                    "name": name,
                    "action": "stop",
                    "stop_reason": action.get("stop_reason", ""),
                    "predicted_miou": action.get("predicted_miou"),
                }
            )
            break

        overrides = action.get("overrides") or {}
        source = action.get("source_arm")
        try:
            if kind == "full_run":
                start_stage = 1
                params_dir = clone_params(
                    family_dir,
                    tune_root / "params" / name,
                    overrides,
                    family=family,
                )
                run_dir = run_full(
                    root,
                    tune_root,
                    name,
                    params_dir,
                    scan_path,
                    tunnel_id,
                )
                full_runs += 1
            elif kind == "replay":
                if not source:
                    notice = {
                        "error": "replay_requires_source_arm",
                        "hint": "Name source_arm for a replay.",
                    }
                    prediction_path.unlink(missing_ok=True)
                    continue
                start_stage = start_stage_from_overrides(overrides, family=family)
                if start_stage == 1:
                    notice = {
                        "error": "unfolding_requires_full_run",
                        "hint": "Unfolding overrides must use full_run.",
                    }
                    prediction_path.unlink(missing_ok=True)
                    continue
                params_dir = _clone_source_params(
                    family_dir,
                    tune_root,
                    str(source),
                    tune_root / "params" / name,
                    overrides,
                    family=family,
                )
                run_dir = run_replay(
                    root,
                    tune_root,
                    name,
                    str(source),
                    params_dir,
                    scan_path,
                    tunnel_id,
                    start_stage,
                )
            else:
                raise ValueError(f"unknown_action:{kind}")
        except ValueError as exc:
            notice = {
                "error": str(exc),
                "hint": (
                    "Use only keys that exist in the stage parameter files. "
                    "Proud cut uses proud_residual_mm and proud_radius_m. "
                    "ring_theta_split uses ring, source_label, theta, "
                    "below_label, and at_or_above_label."
                ),
            }
            prediction_path.unlink(missing_ok=True)
            clear_incomplete_arm(tune_root, name)
            continue
        except Exception as exc:
            notice = {
                "error": f"pipeline_failed:{type(exc).__name__}:{exc}",
                "hint": (
                    "The stage script failed. Fix the overrides and retry with "
                    "a new arm name. ring_theta_split fields are ring, "
                    "source_label, theta, below_label, at_or_above_label."
                ),
            }
            prediction_path.unlink(missing_ok=True)
            clear_incomplete_arm(tune_root, name)
            continue

        metrics = parse_performance(run_dir / "evaluation" / "performance.md")
        spill = spill_count(run_dir, scan_path) if (run_dir / "only_label.csv").is_file() else 0
        parent_miou = None
        if source:
            for entry in history:
                if entry.get("name") == source and "mIoU" in entry:
                    parent_miou = float(entry["mIoU"])
                    break
            if parent_miou is None:
                parent_perf = tune_root / source / "evaluation" / "performance.md"
                if parent_perf.is_file():
                    parent_miou = float(parse_performance(parent_perf)["mIoU"])
        kept = parent_miou is None or metrics["mIoU"] > parent_miou
        if parent_miou is None and not history:
            kept = True
        stop_note = ""
        if parent_miou is not None and not kept:
            stop_note = (
                f"Mean IoU {metrics['mIoU']} did not rise above parent {parent_miou}."
            )
        write_arm_diff(tune_root, name, str(source) if source else None)
        entry = {
            "name": name,
            "action": kind,
            "predicted_miou": action.get("predicted_miou"),
            "mIoU": metrics["mIoU"],
            "spill": spill,
            "kept": kept,
            "classes": metrics["classes"],
            "source_arm": source,
            "overrides": overrides,
            "start_stage": start_stage,
            "rationale": action.get("rationale", ""),
            "stop_note": stop_note,
        }
        if tunnel_id == "1-1":
            entry = attach_arm_quality(root, tune_root, entry)
        history.append(entry)
        done_names.add(name)
        (tune_root / f"{name}_result.json").write_text(json.dumps(entry, indent=2) + "\n")
        parent_arm, parent_miou, no_rise = apply_try_result(
            parent_arm=parent_arm or name,
            parent_miou=parent_miou if parent_arm else -1.0,
            no_rise=no_rise,
            child_arm=name,
            child_miou=float(metrics["mIoU"]),
        )
        best = {"name": parent_arm, "mIoU": parent_miou}
        (tune_root / "progress.json").write_text(
            json.dumps(
                {
                    "best": best,
                    "full_runs": full_runs,
                    "no_rise": no_rise,
                    "last": entry,
                    "completed": len(history),
                    "model_id": model_id,
                },
                indent=2,
            )
            + "\n"
        )
        if plan_stopped(parent_miou, no_rise, target=target):
            break

    rebuild_tune_shelves(root, tunnel_id)

    wisdom_path = None
    proxy_written = False
    if write_wisdom:
        wisdom_path = render_experience_page(root, model_id, tunnel_id, history, chat=chat)
        if tunnel_id == "1-1":
            src = str(root / "src")
            if src not in sys.path:
                sys.path.insert(0, src)
            from rsi4tun.quality_proxy import maybe_write_quality_proxy

            _, proxy_written = maybe_write_quality_proxy(
                path=root / "dikw/wisdom/staggered_miou_proxy.md",
                development_case=root / "data/development" / tunnel_id,
            )

    summary = {
        "tunnel_id": tunnel_id,
        "model_id": model_id,
        "target": target,
        "reached_target": parent_miou >= target,
        "best": best,
        "full_runs": full_runs,
        "no_rise": no_rise,
        "history": history,
        "tune_root": str(tune_root),
        "wisdom_path": str(wisdom_path) if wisdom_path else None,
        "proxy_written": proxy_written,
    }
    from prior_agent.close_plan import close_plan

    close_summary = None
    if plan_stopped(parent_miou, no_rise, target=target):
        close_summary = close_plan(root, family)
        if not close_summary.get("architecture_ok", True):
            raise RuntimeError(
                "architecture_audit_open:"
                + ",".join(
                    item["id"] for item in close_summary.get("architecture_audit") or []
                )
            )
    summary["close_plan"] = close_summary
    (tune_root / "episode_summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    (tune_root / "progress.json").write_text(
        json.dumps(
            {
                "best": best,
                "full_runs": full_runs,
                "completed": len(history),
                "done": True,
                "model_id": model_id,
            },
            indent=2,
        )
        + "\n"
    )
    return summary
