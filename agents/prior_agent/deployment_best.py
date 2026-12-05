from __future__ import annotations

import argparse
import json
import shutil
from pathlib import Path

from prior_agent.runner import parse_performance, run_full_pipeline

DONORS = {
    "1-1": {"family": "staggered", "mIoU": 0.922},
    "3-1": {"family": "continuous", "mIoU": 0.902},
    "5-1": {"family": "complex", "mIoU": 0.869},
}

PACK_REL = {
    "staggered": (
        "data/development/1-1/gemini-3.5-flash/tune/params/"
        "replay_angle_7p55_on_best_dark_m1380"
    ),
    "continuous": (
        "data/development/3-1/grok/tune/params/"
        "replay_proud_r010_6mm_on_replay_proud_r010_4mm_on_"
        "replay_crop_taper_800_on_replay_k_height_860_on_"
        "replay_k_height_840_on_replay_template_scale_1p02_on_best"
    ),
    "complex": (
        "data/development/5-1/grok/tune/params/"
        "replay_proud_r010_6mm_on_parent_band_3p72_3p85"
    ),
}

APPLY_ORDER = (
    "3-7",
    "3-2",
    "3-3",
    "3-4",
    "3-5",
    "3-6",
    "3-8",
    "3-9",
    "3-10",
    "1-2",
    "1-3",
    "1-4",
    "1-5",
    "2-1",
    "2-2",
    "2-3",
    "2-4",
    "2-5",
    "4-1",
    "4-2",
    "4-3",
    "4-4",
    "4-5",
    "5-2",
    "5-3",
    "5-4",
    "5-5",
)


def family_for_subset(subset_id: str) -> str:
    key = (subset_id or "").strip()
    if key.startswith("1-") or key.startswith("2-"):
        return "staggered"
    if key.startswith("3-"):
        return "continuous"
    if key.startswith("4-") or key.startswith("5-"):
        return "complex"
    raise ValueError(f"unknown_subset:{subset_id}")


def pack_dir(root: Path, family: str) -> Path:
    if family not in PACK_REL:
        raise ValueError(f"unknown_family:{family}")
    path = Path(root) / PACK_REL[family]
    if not path.is_dir():
        raise FileNotFoundError(f"pack_missing:{path}")
    return path


def out_dir(root: Path, subset_id: str) -> Path:
    return Path(root) / "data" / "deployment" / subset_id


def performance_path(root: Path, subset_id: str) -> Path:
    return out_dir(root, subset_id) / "evaluation" / "performance.md"


def is_done(root: Path, subset_id: str) -> bool:
    path = performance_path(root, subset_id)
    if not path.is_file():
        return False
    return "Mean IoU (mIoU):" in path.read_text(encoding="utf-8", errors="replace")


def scan_path(root: Path, subset_id: str) -> Path:
    path = Path(root) / "data" / "deployment" / "subsets" / f"{subset_id}.txt"
    if not path.is_file():
        raise FileNotFoundError(f"scan_missing:{path}")
    return path


def scoreboard_path(root: Path) -> Path:
    return Path(root) / "data" / "deployment" / "deployment_best.md"


def apply_targets(subset_ids: list[str] | None = None) -> list[str]:
    if subset_ids is None:
        return list(APPLY_ORDER)
    out = []
    for subset_id in subset_ids:
        key = subset_id.strip()
        if key in DONORS:
            raise ValueError(f"donor_excluded:{key}")
        if key not in APPLY_ORDER:
            raise ValueError(f"unknown_apply_target:{key}")
        out.append(key)
    return out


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
        }
    if dest.exists():
        shutil.rmtree(dest)
    params = pack_dir(root, family)
    scan = scan_path(root, subset_id)
    run_dir = run_full_pipeline(
        root,
        root / "data" / "deployment",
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
    }


def _fmt(value: float | None, digits: int = 3) -> str:
    if value is None:
        return ""
    return f"{float(value):.{digits}f}"


def _class_cols(families: set[str]) -> list[str]:
    cols = [
        "K-block",
        "B1-block",
        "A1-block",
        "A2-block",
        "A3-block",
    ]
    if "complex" in families:
        cols.append("A4-block")
    cols.extend(["B2-block", "Background"])
    return cols


def collect_rows(root: Path, results: list[dict]) -> list[dict]:
    """Build scoreboard rows. Current results override stored deployment scores."""
    rows: list[dict] = []
    for subset_id, info in DONORS.items():
        row = {
            "subset": subset_id,
            "family": info["family"],
            "status": "donor",
            "mIoU": info["mIoU"],
            "classes": {},
        }
        path = performance_path(root, subset_id)
        if path.is_file() and "Mean IoU (mIoU):" in path.read_text(
            encoding="utf-8", errors="replace"
        ):
            metrics = parse_performance(path)
            row["mIoU"] = metrics["mIoU"]
            row["classes"] = metrics.get("classes") or {}
        rows.append(row)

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
    rows.extend(by_subset.values())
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
    families = {str(row["family"]) for row in rows}
    cols = _class_cols(families)
    header = "| subset | family | status | mIoU | " + " | ".join(cols) + " |"
    sep = (
        "| --- | --- | --- | ---: | "
        + " | ".join(["---:"] * len(cols))
        + " |"
    )
    lines = [
        "# Deployment best packs",
        "",
        "One full pipeline per deployment subset using that family's development best pack.",
        "Donors are the three GT-tuned scans; their scores come from dikw/wisdom/best.md.",
        "",
        header,
        sep,
    ]
    for row in rows:
        classes = row.get("classes") or {}
        parts = [
            f"| `{row['subset']}` | {row['family']} | {row['status']} | "
            f"{_fmt(row.get('mIoU'))} |"
        ]
        for name in cols:
            parts.append(f" {_fmt(classes.get(name))} |")
        lines.append("".join(parts))
    lines.append("")
    path = scoreboard_path(root)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines))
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
                    "pack": str(pack_dir(root, family_for_subset(subset_id))),
                }
            )
            continue
        print(f"APPLY {subset_id} family={family_for_subset(subset_id)}", flush=True)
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
    parser = argparse.ArgumentParser(prog="prior_agent.deployment_best")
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
