"""GA proxy-refinement episodes on data/ga/<subset>."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from prior_agent.deployment_best import APPLY_ORDER, family_for_subset
from prior_agent.expert_anchor import family_config_dir, out_dir as anchor_out_dir
from refinement_agent.episode import run_subset_episode
from refinement_agent.propose import load_env_file
from refinement_agent.proxy import load_formula

from ga_agent.propose import propose_try


def ga_root(root: Path, subset_id: str) -> Path:
    return Path(root) / "data" / "ga" / subset_id


def anchor_arm(root: Path, subset_id: str) -> Path:
    path = anchor_out_dir(root, subset_id)
    if not path.is_dir():
        raise FileNotFoundError(f"anchor_arm_missing:{path}")
    return path


def ga_ledger_path(root: Path, subset_id: str) -> Path:
    return ga_root(root, subset_id) / "refinement.md"


def is_finished_subset(root: Path, subset_id: str) -> bool:
    path = ga_ledger_path(root, subset_id)
    if not path.is_file():
        return False
    text = path.read_text(encoding="utf-8", errors="replace")
    return "Stop:" in text and "consecutive proxy no-rises" in text


def select_subsets(
    root: Path,
    *,
    family: str | None = None,
    subset_ids: list[str] | None = None,
    skip: list[str] | None = None,
) -> list[dict]:
    """Default queue: every APPLY_ORDER subset (donors already absent)."""
    skipped = {sid.strip() for sid in (skip or []) if sid and sid.strip()}
    if subset_ids:
        candidates = [sid.strip() for sid in subset_ids if sid and sid.strip()]
    else:
        candidates = list(APPLY_ORDER)
    if family is not None:
        key = family.strip().lower()
        if key not in {"staggered", "continuous", "complex"}:
            raise ValueError(f"unknown_family:{family}")
        candidates = [sid for sid in candidates if family_for_subset(sid) == key]
    rows: list[dict] = []
    for sid in candidates:
        if sid in skipped:
            continue
        if is_finished_subset(root, sid):
            continue
        fam = family_for_subset(sid)
        rows.append({"subset": sid, "family": fam})
    return rows


def run_ga_subset(
    root: Path,
    *,
    subset_id: str,
    family: str | None = None,
    max_no_rise: int = 5,
    min_delta: float = 0.001,
    eval_best: bool = True,
    formula: dict | None = None,
) -> dict:
    root = Path(root).resolve()
    fam = family or family_for_subset(subset_id)
    if family_for_subset(subset_id) != fam:
        raise ValueError(f"subset_family_mismatch:{subset_id}:{fam}")
    load_env_file(root)
    formula = formula or load_formula(root)
    tune_root = ga_root(root, subset_id)
    return run_subset_episode(
        root,
        subset_id=subset_id,
        family=fam,
        model="ga",
        budget=None,
        max_no_rise=max_no_rise,
        min_delta=min_delta,
        formula=formula,
        propose_fn=propose_try,
        eval_best=eval_best,
        tune_root=tune_root,
        baseline_src=anchor_arm(root, subset_id),
        params_dir=family_config_dir(root, fam),
    )


def run_ga_episode(
    root: Path,
    *,
    family: str | None = None,
    subset_ids: list[str] | None = None,
    skip: list[str] | None = None,
    max_no_rise: int = 5,
    min_delta: float = 0.001,
    eval_best: bool = True,
) -> dict:
    root = Path(root).resolve()
    load_env_file(root)
    formula = load_formula(root)
    selected = select_subsets(
        root, family=family, subset_ids=subset_ids, skip=skip
    )
    if not selected:
        raise RuntimeError("no_subsets_selected")
    results = []
    for row in selected:
        print(
            f"=== ga {row['subset']} family={row['family']} "
            f"max_no_rise={max_no_rise} min_delta={min_delta} ===",
            flush=True,
        )
        results.append(
            run_ga_subset(
                root,
                subset_id=row["subset"],
                family=row["family"],
                max_no_rise=max_no_rise,
                min_delta=min_delta,
                eval_best=eval_best,
                formula=formula,
            )
        )
    return {
        "family": family,
        "max_no_rise": max_no_rise,
        "min_delta": float(min_delta),
        "results": results,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="GA proxy refinement agent")
    parser.add_argument("--root", type=Path, default=None)
    parser.add_argument(
        "--family",
        default=None,
        choices=("staggered", "continuous", "complex"),
        help="Limit queue to one family (default: all APPLY_ORDER)",
    )
    parser.add_argument("--subset", action="append", default=None)
    parser.add_argument("--skip", action="append", default=None)
    parser.add_argument("--max-no-rise", type=int, default=5)
    parser.add_argument("--min-delta", type=float, default=0.001)
    parser.add_argument(
        "--no-eval-best",
        action="store_true",
        help="Skip post-stop stage-6 mIoU on the highest-proxy arm",
    )
    args = parser.parse_args(argv)
    root = args.root or Path(__file__).resolve().parents[2]
    summary = run_ga_episode(
        root,
        family=args.family,
        subset_ids=args.subset,
        skip=args.skip,
        max_no_rise=args.max_no_rise,
        min_delta=args.min_delta,
        eval_best=not args.no_eval_best,
    )
    for row in summary["results"]:
        miou_bit = ""
        if row.get("best_miou") is not None:
            miou_bit = f" best_mIoU={float(row['best_miou']):.6f}"
        print(
            f"done subset={row['subset']} baseline_proxy={row['baseline_proxy']:.6f} "
            f"best={row['best_arm']} best_proxy={row['best_proxy']:.6f}"
            f"{miou_bit} n_evals={row.get('n_evals')} no_rise={row.get('no_rise')} "
            f"ledger={row['ledger']}",
            flush=True,
        )
    print(json.dumps({"n_subsets": len(summary["results"])}, indent=2), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
