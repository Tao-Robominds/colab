"""Fixed-budget proxy refinement episode."""
from __future__ import annotations

import argparse
import json
import shutil
from pathlib import Path

from prior_agent.deployment_best import family_for_subset, pack_dir, scan_path
from prior_agent.runner import (
    _run_stage_scripts,
    clone_params,
    model_slug,
    parse_performance,
    replay_pipeline,
    run_full_pipeline,
    start_stage_from_overrides,
)

from refinement_agent.propose import SC_EDGE_WEAK, load_env_file, load_k_layout, propose_try
from refinement_agent.proxy import load_formula, load_pack, score_arm
from refinement_agent.queue import select_subsets

THROUGH_STAGE = 5

FILL_ONLY_KEYS = frozenset(
    {"dark_lining_below", "proud_radius_m", "proud_residual_mm"}
)
EARLY_STAGE_FILES = frozenset(
    {
        "parameters_unfolding.json",
        "parameters_denoising.json",
        "parameters_enhancing.json",
        "parameters_detecting.json",
    }
)


def refinement_root(root: Path, model: str, subset_id: str) -> Path:
    return Path(root) / "data" / "refinement" / model_slug(model) / subset_id


def deployment_arm(root: Path, subset_id: str) -> Path:
    path = Path(root) / "data" / "deployment" / subset_id
    if not path.is_dir():
        raise FileNotFoundError(f"deployment_arm_missing:{path}")
    return path


def _write_json(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


def prepare_baseline(
    root: Path,
    *,
    subset_id: str,
    family: str,
    tune_root: Path,
    formula: dict,
    baseline_src: Path | None = None,
    params_dir: Path | None = None,
) -> dict:
    """Copy a scored stage tree into the tune baseline and clone its params.

    Defaults copy ``data/deployment/<subset>`` and the development ``PACK_REL``
    pack. Callers such as GA pass the expert anchor tree and
    ``configs/families/<family>``.
    """
    src = Path(baseline_src) if baseline_src is not None else deployment_arm(root, subset_id)
    if not src.is_dir():
        raise FileNotFoundError(f"baseline_src_missing:{src}")
    params = Path(params_dir) if params_dir is not None else pack_dir(root, family)
    if not params.is_dir():
        raise FileNotFoundError(f"params_dir_missing:{params}")
    baseline = tune_root / "baseline"
    if baseline.exists():
        shutil.rmtree(baseline)
    scan = scan_path(root, subset_id)
    has_stage = (src / "label_map.npy").is_file() or (src / "state.pkl").is_file()
    if has_stage:
        shutil.copytree(src, baseline)
    else:
        # Stripped deployment tip: rebuild baseline from scan + family pack.
        run_full_pipeline(
            root,
            tune_root,
            "baseline",
            params,
            scan,
            subset_id,
            family=family,
            through_stage=THROUGH_STAGE,
        )
    # Old stage trees may lack label_map.npy; regenerate via stage 5 only.
    if not (baseline / "label_map.npy").is_file():
        if not (baseline / "state.pkl").is_file():
            raise FileNotFoundError(f"baseline_state_missing:{baseline}")
        # Replay stage 5 in place: copy baseline as source, then replace.
        tmp_name = "_baseline_relabel"
        replay_pipeline(
            root,
            tune_root,
            tmp_name,
            "baseline",
            params,
            scan,
            subset_id,
            5,
            family=family,
            through_stage=THROUGH_STAGE,
        )
        regenerated = tune_root / tmp_name
        if baseline.exists():
            shutil.rmtree(baseline)
        regenerated.rename(baseline)
        log_path = tune_root / f"{tmp_name}_stages.log"
        if log_path.is_file():
            log_path.rename(tune_root / "baseline_relabel_stages.log")
    pack = load_pack(params)
    depth_thr = float(
        (pack.get("parameters_enhancing.json") or {}).get(
            "depth_threshold_high", 0.015
        )
    )
    scored = score_arm(baseline, formula, depth_threshold_high=depth_thr)
    clone_params(params, tune_root / "params" / "baseline", {}, family=family)
    src_kind = "expert anchor" if baseline_src is not None else "deployment"
    entry = {
        "arm": "baseline",
        "subset": subset_id,
        "family": family,
        "action": "baseline",
        "parent": None,
        "overrides": {},
        "proxy": scored["proxy"],
        "features": scored["features"],
        "kept": True,
        "rationale": f"{src_kind} baseline scored with compact proxy",
    }
    _write_json(tune_root / "baseline_result.json", entry)
    return entry


def proxy_kept(child_proxy: float, parent_proxy: float, *, min_delta: float = 0.0) -> bool:
    """Keep only when the proxy rises by more than min_delta."""
    return float(child_proxy) > float(parent_proxy) + float(min_delta)


def is_fill_only(overrides: dict) -> bool:
    """True when every override key is a stage-5 fill filter."""
    keys: list[str] = []
    for fname, patch in (overrides or {}).items():
        if fname in EARLY_STAGE_FILES:
            return False
        if not isinstance(patch, dict) or not patch:
            continue
        keys.extend(str(key) for key in patch)
    if not keys:
        return False
    return all(key in FILL_ONLY_KEYS for key in keys)


def should_keep_try(
    child_proxy: float,
    parent_proxy: float,
    *,
    min_delta: float = 0.0,
    k_layout: str | None = None,
    parent_features: dict | None = None,
    overrides: dict | None = None,
) -> tuple[bool, str | None]:
    """Apply proxy rise and layout fill-only gate. Return (kept, reject_reason)."""
    if not proxy_kept(child_proxy, parent_proxy, min_delta=min_delta):
        return False, "no_proxy_rise"
    layout = (k_layout or "").strip()
    edge = float((parent_features or {}).get("sc_edge") or 1.0)
    if (
        layout == "repeating_pattern"
        and edge < SC_EDGE_WEAK
        and is_fill_only(overrides or {})
    ):
        return False, "fill_only_layout_gate"
    return True, None


def highest_kept(history: list[dict]) -> dict:
    """Return the highest-proxy kept arm (baseline counts as kept)."""
    kept = [row for row in history if row.get("kept")]
    if not kept:
        raise ValueError("highest_kept_empty")
    return max(kept, key=lambda row: float(row["proxy"]))


def run_try(
    root: Path,
    *,
    subset_id: str,
    family: str,
    tune_root: Path,
    name: str,
    overrides: dict,
    parent_arm: str,
    formula: dict,
    rationale: str = "",
    min_delta: float = 0.0,
    k_layout: str | None = None,
    params_dir: Path | None = None,
) -> dict:
    start_stage = start_stage_from_overrides(overrides, family=family)
    parent_params = tune_root / "params" / parent_arm
    family_dir = Path(params_dir) if params_dir is not None else pack_dir(root, family)
    base = parent_params if parent_params.is_dir() else family_dir
    params_dir = clone_params(
        base, tune_root / "params" / name, overrides, family=family
    )
    scan = scan_path(root, subset_id)
    parent_dir = tune_root / parent_arm
    can_replay = (
        start_stage >= 2
        and parent_dir.is_dir()
        and (parent_dir / "state.pkl").is_file()
    )
    if can_replay:
        run_dir = replay_pipeline(
            root,
            tune_root,
            name,
            parent_arm,
            params_dir,
            scan,
            subset_id,
            start_stage,
            family=family,
            through_stage=THROUGH_STAGE,
        )
        action = "replay"
    else:
        run_dir = run_full_pipeline(
            root,
            tune_root,
            name,
            params_dir,
            scan,
            subset_id,
            family=family,
            through_stage=THROUGH_STAGE,
        )
        action = "full_run"
    pack = load_pack(params_dir)
    depth_thr = float(
        (pack.get("parameters_enhancing.json") or {}).get(
            "depth_threshold_high", 0.015
        )
    )
    scored = score_arm(run_dir, formula, depth_threshold_high=depth_thr)
    parent_entry = json.loads(
        (tune_root / f"{parent_arm}_result.json").read_text(encoding="utf-8")
    )
    parent_proxy = float(parent_entry["proxy"])
    parent_features = dict(parent_entry.get("features") or {})
    layout = k_layout
    if layout is None:
        layout = load_k_layout(root, subset_id)
    kept, reject_reason = should_keep_try(
        scored["proxy"],
        parent_proxy,
        min_delta=min_delta,
        k_layout=layout,
        parent_features=parent_features,
        overrides=overrides,
    )
    entry = {
        "arm": name,
        "subset": subset_id,
        "family": family,
        "action": action,
        "parent": parent_arm,
        "overrides": overrides,
        "proxy": scored["proxy"],
        "parent_proxy": parent_proxy,
        "delta": float(scored["proxy"]) - parent_proxy,
        "min_delta": float(min_delta),
        "features": scored["features"],
        "kept": kept,
        "reject_reason": reject_reason,
        "k_layout": layout,
        "rationale": rationale,
        "start_stage": start_stage if can_replay else 1,
    }
    _write_json(tune_root / f"{name}_result.json", entry)
    return entry


def load_history(tune_root: Path) -> list[dict]:
    """Load all *_result.json rows, baseline first, then by mtime."""
    tune_root = Path(tune_root)
    baseline_path = tune_root / "baseline_result.json"
    if not baseline_path.is_file():
        return []
    rows = [json.loads(baseline_path.read_text(encoding="utf-8"))]
    others = []
    for path in tune_root.glob("*_result.json"):
        if path.name == "baseline_result.json":
            continue
        entry = json.loads(path.read_text(encoding="utf-8"))
        if not entry.get("arm"):
            entry["arm"] = path.name[: -len("_result.json")]
        others.append((path.stat().st_mtime, entry))
    others.sort(key=lambda item: item[0])
    rows.extend(entry for _, entry in others)
    return rows


def resume_parent(history: list[dict]) -> tuple[str, float, dict, list[dict], int]:
    """Return parent arm/proxy/features, tried rows, and current no-rise streak."""
    if not history:
        raise ValueError("resume_history_empty")
    baseline = history[0]
    tried = [row for row in history if row.get("arm") != "baseline"]
    kept = [row for row in history if row.get("kept")]
    best = max(kept, key=lambda row: float(row["proxy"]))
    parent_arm = str(best["arm"])
    parent_proxy = float(best["proxy"])
    parent_features = dict(best.get("features") or baseline.get("features") or {})
    no_rise = 0
    for row in reversed(tried):
        if row.get("kept") and str(row.get("arm")) == parent_arm:
            break
        no_rise += 1
    return parent_arm, parent_proxy, parent_features, tried, no_rise


def highest_proxy(history: list[dict]) -> float:
    """Return the max proxy score in the episode history."""
    if not history:
        raise ValueError("highest_proxy_empty")
    return max(float(row["proxy"]) for row in history)


def write_ledger(
    tune_root: Path,
    *,
    subset_id: str,
    family: str,
    model: str,
    history: list[dict],
    max_no_rise: int | None = None,
    final_no_rise: int | None = None,
    until_proxy: float | None = None,
    min_delta: float = 0.0,
    best_miou: float | None = None,
) -> Path:
    baseline = history[0]
    best = highest_kept(history)
    n_tries = max(0, len(history) - 1)
    if until_proxy is not None:
        stop_line = (
            f"Stop: highest kept proxy {float(best['proxy']):.6f} "
            f"(target > {float(until_proxy):.6f}). Tries so far: {n_tries}."
        )
    elif max_no_rise is not None:
        stop_line = (
            f"Stop: {final_no_rise or 0} consecutive proxy no-rises "
            f"(limit {max_no_rise}). Tries so far: {n_tries}."
        )
    else:
        stop_line = f"Budget tries: {n_tries}"
    lines = [
        f"# Refinement {subset_id}",
        "",
        f"Family: {family}",
        f"Model: {model}",
        f"Keep rule: child_proxy > parent_proxy + {float(min_delta):.6f}",
        "Layout gate: refuse fill-only keeps on repeating_pattern when "
        f"parent sc_edge < {SC_EDGE_WEAK:.2f}.",
        stop_line,
        "",
        "## Parent chain",
        "",
        "| Arm | Parent | Proxy | Kept |",
        "| --- | --- | ---: | --- |",
    ]
    for row in history:
        lines.append(
            f"| `{row['arm']}` | `{row.get('parent')}` | {float(row['proxy']):.6f} | "
            f"{'yes' if row.get('kept') else 'no'} |"
        )
    best_lines = [
        "",
        "## Best",
        "",
        f"- arm: `{best['arm']}`",
        f"- proxy: {float(best['proxy']):.6f}",
        f"- baseline proxy: {float(baseline['proxy']):.6f}",
    ]
    if best_miou is not None:
        best_lines.append(f"- mIoU (stage 6 post-stop): {float(best_miou):.6f}")
    best_lines.extend(
        [
            "",
            "Selection uses the compact proxy only. This ledger does not update "
            "`dikw/wisdom/best.md`.",
            "",
        ]
    )
    lines.extend(best_lines)
    path = tune_root / "refinement.md"
    path.write_text("\n".join(lines), encoding="utf-8")
    return path


def evaluate_best_arm(
    root: Path,
    *,
    subset_id: str,
    family: str,
    tune_root: Path,
    best_arm: str,
) -> dict:
    """Run stage 6 only on the highest-proxy arm and return its mIoU."""
    tune_root = Path(tune_root)
    arm_dir = tune_root / best_arm
    if not arm_dir.is_dir():
        raise FileNotFoundError(f"best_arm_missing:{arm_dir}")
    params_dir = tune_root / "params" / best_arm
    if not params_dir.is_dir():
        params_dir = pack_dir(root, family)
    eval_dir = arm_dir / "evaluation"
    if eval_dir.exists():
        shutil.rmtree(eval_dir)
    _run_stage_scripts(
        root,
        tune_root,
        best_arm,
        params_dir,
        scan_path(root, subset_id),
        subset_id,
        6,
        6,
        family=family,
    )
    metrics = parse_performance(arm_dir / "evaluation" / "performance.md")
    return {
        "arm": best_arm,
        "mIoU": float(metrics["mIoU"]),
        "classes": dict(metrics.get("classes") or {}),
    }


def run_subset_episode(
    root: Path,
    *,
    subset_id: str,
    family: str,
    model: str,
    budget: int | None = 5,
    max_no_rise: int | None = None,
    until_proxy: float | None = None,
    min_delta: float = 0.0,
    formula: dict | None = None,
    propose_fn=propose_try,
    eval_best: bool = False,
    tune_root: Path | None = None,
    baseline_src: Path | None = None,
    params_dir: Path | None = None,
) -> dict:
    root = Path(root).resolve()
    if until_proxy is not None:
        if float(until_proxy) <= 0:
            raise ValueError("until_proxy_nonpositive")
    elif max_no_rise is None and (budget is None or budget < 1):
        raise ValueError("budget_nonpositive")
    if max_no_rise is not None and max_no_rise < 1:
        raise ValueError("max_no_rise_nonpositive")
    if family_for_subset(subset_id) != family:
        raise ValueError(f"subset_family_mismatch:{subset_id}:{family}")
    load_env_file(root)
    formula = formula or load_formula(root)
    k_layout = load_k_layout(root, subset_id)
    if tune_root is None:
        tune_root = refinement_root(root, model, subset_id)
    else:
        tune_root = Path(tune_root)
    tune_root.mkdir(parents=True, exist_ok=True)
    resolved_params = Path(params_dir) if params_dir is not None else None

    existing = load_history(tune_root)
    if existing:
        history = existing
        baseline = history[0]
        parent_arm, parent_proxy, parent_features, tried, no_rise = resume_parent(
            history
        )
        # until-proxy ignores a stored no-rise streak so a finished episode can continue.
        if until_proxy is not None:
            no_rise = 0
        # Re-launch after a finished max-no-rise stop starts a fresh streak.
        elif max_no_rise is not None and no_rise >= max_no_rise:
            no_rise = 0
        print(
            f"resume subset={subset_id} parent={parent_arm} "
            f"proxy={parent_proxy:.6f} no_rise={no_rise} tried={len(tried)} "
            f"k_layout={k_layout}"
            + (
                f" until_proxy={float(until_proxy):.6f}"
                if until_proxy is not None
                else ""
            ),
            flush=True,
        )
    else:
        baseline = prepare_baseline(
            root,
            subset_id=subset_id,
            family=family,
            tune_root=tune_root,
            formula=formula,
            baseline_src=baseline_src,
            params_dir=resolved_params,
        )
        history = [baseline]
        parent_arm = "baseline"
        parent_proxy = float(baseline["proxy"])
        parent_features = dict(baseline["features"])
        tried = []
        no_rise = 0

    step = 0
    while True:
        if until_proxy is not None:
            if highest_proxy(history) > float(until_proxy):
                break
        elif max_no_rise is not None:
            if no_rise >= max_no_rise:
                break
        else:
            if step >= int(budget or 0):
                break
        step += 1
        parent_params = load_pack(tune_root / "params" / parent_arm)
        try:
            proposal = propose_fn(
                root,
                family=family,
                subset_id=subset_id,
                model=model,
                parent_params=parent_params,
                parent_proxy=parent_proxy,
                parent_features=parent_features,
                tried=tried,
            )
        except Exception as first_exc:
            try:
                proposal = propose_fn(
                    root,
                    family=family,
                    subset_id=subset_id,
                    model=model,
                    parent_params=parent_params,
                    parent_proxy=parent_proxy,
                    parent_features=parent_features,
                    tried=tried
                    + [
                        {
                            "arm": f"invalid_proposal_{step}",
                            "proxy": None,
                            "kept": False,
                            "overrides": {},
                            "error": str(first_exc),
                        }
                    ],
                )
            except Exception as second_exc:
                failed = {
                    "arm": f"proposal_failed_{len(tried) + 1}",
                    "subset": subset_id,
                    "family": family,
                    "action": "propose",
                    "parent": parent_arm,
                    "overrides": {},
                    "proxy": parent_proxy,
                    "parent_proxy": parent_proxy,
                    "delta": 0.0,
                    "min_delta": float(min_delta),
                    "features": parent_features,
                    "kept": False,
                    "rationale": f"proposal failed twice: {second_exc}",
                }
                _write_json(tune_root / f"{failed['arm']}_result.json", failed)
                history.append(failed)
                tried.append(failed)
                no_rise += 1
                print(
                    f"no_rise={no_rise} arm={failed['arm']} proxy={parent_proxy:.6f}",
                    flush=True,
                )
                continue
        name = str(proposal["name"]).strip()
        # Keep arm names unique within the episode.
        if (tune_root / f"{name}_result.json").is_file():
            name = f"{name}_{len(tried) + 1}"
        try:
            entry = run_try(
                root,
                subset_id=subset_id,
                family=family,
                tune_root=tune_root,
                name=name,
                overrides=proposal["overrides"],
                parent_arm=parent_arm,
                formula=formula,
                rationale=str(proposal.get("rationale") or ""),
                min_delta=min_delta,
                k_layout=k_layout,
                params_dir=resolved_params,
            )
        except Exception as run_exc:  # noqa: BLE001
            # Illegal overrides / stage crashes: count as a no-rise, keep searching.
            entry = {
                "arm": name,
                "subset": subset_id,
                "family": family,
                "action": "run_failed",
                "parent": parent_arm,
                "overrides": proposal.get("overrides") or {},
                "proxy": parent_proxy,
                "parent_proxy": parent_proxy,
                "delta": 0.0,
                "min_delta": float(min_delta),
                "features": parent_features,
                "kept": False,
                "reject_reason": "pipeline_error",
                "k_layout": k_layout,
                "rationale": (
                    f"{proposal.get('rationale') or ''}; "
                    f"pipeline error: {run_exc}"
                ).strip("; "),
            }
            _write_json(tune_root / f"{name}_result.json", entry)
        history.append(entry)
        tried.append(entry)
        if entry["kept"]:
            parent_arm = entry["arm"]
            parent_proxy = float(entry["proxy"])
            parent_features = dict(entry["features"])
            no_rise = 0
            print(
                f"rise arm={parent_arm} proxy={parent_proxy:.6f} "
                f"delta={float(entry.get('delta', 0.0)):.6f} no_rise=0",
                flush=True,
            )
        else:
            no_rise += 1
            reason = entry.get("reject_reason") or "no_proxy_rise"
            print(
                f"no_rise={no_rise} arm={entry['arm']} "
                f"proxy={float(entry['proxy']):.6f} parent={parent_proxy:.6f} "
                f"delta={float(entry.get('delta', 0.0)):.6f} reason={reason}",
                flush=True,
            )
    best = highest_kept(history)
    best_miou = None
    if eval_best:
        print(
            f"=== stage-6 eval subset={subset_id} arm={best['arm']} "
            f"proxy={float(best['proxy']):.6f} ===",
            flush=True,
        )
        scored = evaluate_best_arm(
            root,
            subset_id=subset_id,
            family=family,
            tune_root=tune_root,
            best_arm=str(best["arm"]),
        )
        best_miou = float(scored["mIoU"])
        print(
            f"stage6 arm={best['arm']} proxy={float(best['proxy']):.6f} "
            f"mIoU={best_miou:.6f}",
            flush=True,
        )
    ledger = write_ledger(
        tune_root,
        subset_id=subset_id,
        family=family,
        model=model,
        history=history,
        max_no_rise=max_no_rise if until_proxy is None else None,
        final_no_rise=no_rise if max_no_rise is not None and until_proxy is None else None,
        until_proxy=until_proxy,
        min_delta=min_delta,
        best_miou=best_miou,
    )
    return {
        "subset": subset_id,
        "family": family,
        "model": model,
        "tune_root": str(tune_root),
        "ledger": str(ledger),
        "baseline_proxy": float(baseline["proxy"]),
        "best_arm": best["arm"],
        "best_proxy": float(best["proxy"]),
        "best_miou": best_miou,
        "min_delta": float(min_delta),
        "until_proxy": None if until_proxy is None else float(until_proxy),
        "no_rise": no_rise,
        "n_evals": max(0, len(history) - 1),
        "history": history,
    }


def run_refinement_episode(
    root: Path,
    *,
    family: str,
    model: str = "opus",
    budget: int | None = 5,
    max_no_rise: int | None = None,
    until_proxy: float | None = None,
    min_delta: float = 0.0,
    subset_ids: list[str] | None = None,
    skip: list[str] | None = None,
    eval_best: bool = True,
    propose_fn=propose_try,
) -> dict:
    root = Path(root).resolve()
    load_env_file(root)
    formula = load_formula(root)
    selected = select_subsets(
        root,
        family=family,
        subset_ids=subset_ids,
        skip=skip,
        model=model,
    )
    if not selected:
        raise RuntimeError(f"no_subsets_selected:family={family}")
    results = []
    for row in selected:
        if until_proxy is not None:
            mode = f"until_proxy={float(until_proxy)}"
        elif max_no_rise is not None:
            mode = f"max_no_rise={max_no_rise}"
        else:
            mode = f"budget={budget}"
        print(
            f"=== refine {row['subset']} family={family} "
            f"baseline_mIoU={row['mIoU']:.3f} model={model} "
            f"min_delta={min_delta} {mode} ===",
            flush=True,
        )
        results.append(
            run_subset_episode(
                root,
                subset_id=row["subset"],
                family=family,
                model=model,
                budget=budget,
                max_no_rise=max_no_rise,
                until_proxy=until_proxy,
                min_delta=min_delta,
                formula=formula,
                propose_fn=propose_fn,
                eval_best=eval_best,
            )
        )
    return {
        "family": family,
        "model": model,
        "budget": budget,
        "max_no_rise": max_no_rise,
        "until_proxy": None if until_proxy is None else float(until_proxy),
        "min_delta": float(min_delta),
        "results": results,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Proxy refinement agent")
    parser.add_argument("--root", type=Path, default=None)
    parser.add_argument(
        "--family",
        required=True,
        choices=("staggered", "continuous", "complex"),
    )
    parser.add_argument("--subset", action="append", default=None)
    parser.add_argument(
        "--skip",
        action="append",
        default=None,
        help="Subset id to omit from the family queue (repeatable)",
    )
    parser.add_argument(
        "--model",
        default="opus",
        choices=("opus", "gpt", "gemini"),
    )
    parser.add_argument(
        "--budget",
        type=int,
        default=None,
        help="Fixed number of new tries (default 5 when --max-no-rise/--until-proxy omitted)",
    )
    parser.add_argument(
        "--max-no-rise",
        type=int,
        default=None,
        help="Stop after this many consecutive proxy no-rises; resumes existing tune dir",
    )
    parser.add_argument(
        "--until-proxy",
        type=float,
        default=None,
        help="Keep searching until highest proxy exceeds this value; ignores no-rise cap",
    )
    parser.add_argument(
        "--min-delta",
        type=float,
        default=0.001,
        help="Keep only when child_proxy > parent_proxy + min_delta (default 0.001)",
    )
    parser.add_argument(
        "--no-eval-best",
        action="store_true",
        help="Skip post-stop stage-6 mIoU on the highest-proxy arm",
    )
    args = parser.parse_args(argv)
    root = args.root or Path(__file__).resolve().parents[2]
    budget = args.budget
    max_no_rise = args.max_no_rise
    until_proxy = args.until_proxy
    if until_proxy is not None:
        budget = None
        max_no_rise = None
    elif max_no_rise is not None:
        budget = None
    elif budget is None:
        budget = 5
    summary = run_refinement_episode(
        root,
        family=args.family,
        model=args.model,
        budget=budget,
        max_no_rise=max_no_rise,
        until_proxy=until_proxy,
        min_delta=args.min_delta,
        subset_ids=args.subset,
        skip=args.skip,
        eval_best=not args.no_eval_best,
    )
    for row in summary["results"]:
        extra = ""
        if summary.get("until_proxy") is not None:
            extra = f" until_proxy={float(summary['until_proxy']):.6f}"
        elif summary.get("max_no_rise") is not None:
            extra = f" no_rise={row.get('no_rise')}"
        miou_bit = ""
        if row.get("best_miou") is not None:
            miou_bit = f" best_mIoU={float(row['best_miou']):.6f}"
        print(
            f"done subset={row['subset']} baseline_proxy={row['baseline_proxy']:.6f} "
            f"best={row['best_arm']} best_proxy={row['best_proxy']:.6f}"
            f"{miou_bit}{extra} ledger={row['ledger']}",
            flush=True,
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
