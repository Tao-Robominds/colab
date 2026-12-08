"""Apply expert family configs to every non-donor deployment subset under data/anchor."""
from __future__ import annotations

import argparse
import json
import shutil
from pathlib import Path

from prior_agent.deployment_best import (
    APPLY_ORDER,
    DONORS,
    apply_targets,
    family_for_subset,
    scan_path,
)
from prior_agent.runner import parse_performance, run_full_pipeline


def family_config_dir(root: Path, family: str) -> Path:
    path = Path(root) / "configs" / "families" / family
    if not path.is_dir():
        raise FileNotFoundError(f"family_config_missing:{path}")
    return path


def out_dir(root: Path, subset_id: str) -> Path:
    return Path(root) / "data" / "anchor" / subset_id


def performance_path(root: Path, subset_id: str) -> Path:
    return out_dir(root, subset_id) / "evaluation" / "performance.md"


def is_done(root: Path, subset_id: str) -> bool:
    path = performance_path(root, subset_id)
    if not path.is_file():
        return False
    return "Mean IoU (mIoU):" in path.read_text(encoding="utf-8", errors="replace")


def scoreboard_path(root: Path) -> Path:
    return Path(root) / "data" / "anchor" / "anchor.md"


def apply_one(root: Path, subset_id: str, *, force: bool = False) -> dict:
    root = Path(root).resolve()
    if subset_id in DONORS:
        raise ValueError(f"donor_excluded:{subset_id}")
    family = family_for_subset(subset_id)
    dest = out_dir(root, subset_id)
    if is_done(root, subset_id) and not force:
        metrics = parse_performance(performance_path(root, subset_id))
        return {
            "subset": subset_id,
            "family": family,
            "status": "skipped",
            "mIoU": metrics["mIoU"],
            "classes": metrics.get("classes") or {},
            "out": str(dest),
            "pack": str(family_config_dir(root, family)),
        }
    if dest.exists():
        shutil.rmtree(dest)
    params = family_config_dir(root, family)
    scan = scan_path(root, subset_id)
    # Parent of arm dir is data/anchor; arm name is the subset id.
    run_dir = run_full_pipeline(
        root,
        root / "data" / "anchor",
        subset_id,
        params,
        scan,
        subset_id,
        family=family,
    )
    metrics = parse_performance(run_dir / "evaluation" / "performance.md")
    return {
        "subset": subset_id,
        "family": family,
        "status": "ran",
        "mIoU": metrics["mIoU"],
        "classes": metrics.get("classes") or {},
        "out": str(run_dir),
        "pack": str(params),
    }


def _fmt(value: float | None, digits: int = 3) -> str:
    if value is None:
        return ""
    return f"{float(value):.{digits}f}"


def collect_rows(root: Path, results: list[dict]) -> list[dict]:
    by_subset: dict[str, dict] = {}
    for subset_id in APPLY_ORDER:
        if not is_done(root, subset_id):
            continue
        metrics = parse_performance(performance_path(root, subset_id))
        by_subset[subset_id] = {
            "subset": subset_id,
            "family": family_for_subset(subset_id),
            "status": "stored",
            "mIoU": metrics["mIoU"],
            "classes": metrics.get("classes") or {},
        }
    for entry in results:
        by_subset[str(entry["subset"])] = {
            "subset": entry["subset"],
            "family": entry["family"],
            "status": entry["status"],
            "mIoU": entry["mIoU"],
            "classes": entry.get("classes") or {},
        }
    rows = list(by_subset.values())
    rows.sort(
        key=lambda row: (
            int(str(row["subset"]).split("-")[0]),
            int(str(row["subset"]).split("-")[1]),
        )
    )
    return rows


def write_scoreboard(root: Path, results: list[dict]) -> Path:
    root = Path(root).resolve()
    rows = collect_rows(root, results)
    lines = [
        "# Expert anchor",
        "",
        "Full pipeline per deployment subset using `configs/families/<family>/`.",
        "These trees live under `data/anchor/` and do not replace `data/deployment/`.",
        "",
        "| subset | family | status | mIoU |",
        "| --- | --- | --- | ---: |",
    ]
    for row in rows:
        lines.append(
            f"| `{row['subset']}` | {row['family']} | {row['status']} | "
            f"{_fmt(row.get('mIoU'))} |"
        )
    scored = [r for r in rows if r.get("mIoU") is not None]
    if scored:
        mean = sum(float(r["mIoU"]) for r in scored) / len(scored)
        lines.extend(
            ["", f"Mean mIoU over {len(scored)} subsets: **{_fmt(mean)}**.", ""]
        )
    else:
        lines.append("")
    path = scoreboard_path(root)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines), encoding="utf-8")
    return path


def run_apply(
    root: Path,
    *,
    subset_ids: list[str] | None = None,
    force: bool = False,
    dry_run: bool = False,
) -> dict:
    root = Path(root).resolve()
    targets = apply_targets(subset_ids)
    results = []
    for subset_id in targets:
        if dry_run:
            results.append(
                {
                    "subset": subset_id,
                    "family": family_for_subset(subset_id),
                    "status": "planned",
                    "mIoU": None,
                    "classes": {},
                    "out": str(out_dir(root, subset_id)),
                    "pack": str(family_config_dir(root, family_for_subset(subset_id))),
                }
            )
            continue
        print(
            f"ANCHOR {subset_id} family={family_for_subset(subset_id)} "
            f"pack=configs/families/{family_for_subset(subset_id)}",
            flush=True,
        )
        entry = apply_one(root, subset_id, force=force)
        print(
            f"RESULT {subset_id} status={entry['status']} mIoU={entry['mIoU']:.3f}",
            flush=True,
        )
        results.append(entry)
        write_scoreboard(root, results)
    board = write_scoreboard(root, results)
    return {
        "targets": targets,
        "results": results,
        "scoreboard": str(board),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="prior_agent.expert_anchor")
    parser.add_argument(
        "--root",
        type=Path,
        default=Path(__file__).resolve().parents[2],
    )
    parser.add_argument(
        "--subset",
        action="append",
        dest="subsets",
        default=None,
        help="Apply one subset. Repeat for several. Default: all non-donors.",
    )
    parser.add_argument("--force", action="store_true")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)
    summary = run_apply(
        args.root,
        subset_ids=args.subsets,
        force=args.force,
        dry_run=args.dry_run,
    )
    print(json.dumps(summary, indent=2), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
