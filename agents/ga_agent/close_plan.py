"""End a GA proxy campaign: distill, prune, conflicts, architecture.

Mirrors refinement_agent.close_plan, but:
- trees live under data/ga/
- audit + traps live under dikw/wisdom/ga/
- stage-6 is judged against the expert anchor (data/anchor), not grok deployment
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
from pathlib import Path

from prior_agent.close_plan import (
    repair_architecture_findings,
    scan_architecture_audit as scan_prior_architecture,
    scan_tune_conflicts as scan_prior_tune_conflicts,
    write_architecture_audit,
    write_tune_conflicts,
)
from prior_agent.runner import parse_performance
from refinement_agent.close_plan import (
    cited_kept_arms,
    consolidate_rules,
    subset_gain_pain,
    _append_best_gain,
    _append_family_experience_rule,
    _conflict,
    _format_overrides,
)

from ga_agent.experience import (
    FAMILIES,
    ga_audit_dir,
    ga_best_path,
    ga_experience_path,
    ga_traps_path,
)


def ga_data_root(root: Path) -> Path:
    return Path(root) / "data" / "ga"


def load_subset_results(tune_root: Path) -> list[dict]:
    rows: list[dict] = []
    for path in sorted(Path(tune_root).glob("*_result.json")):
        entry = json.loads(path.read_text(encoding="utf-8"))
        if not entry.get("arm"):
            entry["arm"] = path.name[: -len("_result.json")]
        entry["_path"] = str(path)
        rows.append(entry)
    return rows


def list_ga_subsets(root: Path, *, family: str | None = None) -> list[dict]:
    base = ga_data_root(root)
    if not base.is_dir():
        return []
    rows: list[dict] = []
    for subset_dir in sorted(p for p in base.iterdir() if p.is_dir()):
        if not re.fullmatch(r"\d+-\d+", subset_dir.name):
            continue
        results = load_subset_results(subset_dir)
        if not results:
            continue
        fam = None
        for entry in results:
            if entry.get("family"):
                fam = str(entry["family"]).strip().lower()
                break
        if family is not None and fam != family:
            continue
        rows.append(
            {
                "subset": subset_dir.name,
                "family": fam,
                "tune_root": subset_dir,
                "results": results,
            }
        )
    return rows


def stage6_miou(tune_root: Path, arm: str) -> float | None:
    perf = Path(tune_root) / arm / "evaluation" / "performance.md"
    if not perf.is_file():
        return None
    try:
        return float(parse_performance(perf)["mIoU"])
    except Exception:
        return None


def anchor_miou(root: Path, subset: str) -> float | None:
    perf = (
        Path(root) / "data" / "anchor" / subset / "evaluation" / "performance.md"
    )
    if not perf.is_file():
        return None
    try:
        return float(parse_performance(perf)["mIoU"])
    except Exception:
        return None


def relocate_legacy_ga_files(root: Path) -> list[str]:
    """Move root-level ga_*.md into dikw/wisdom/ga/ once."""
    wisdom = Path(root) / "dikw" / "wisdom"
    dest_dir = ga_audit_dir(root)
    dest_dir.mkdir(parents=True, exist_ok=True)
    moved: list[str] = []
    names = ["ga_best.md", "traps.md"] + [
        f"ga_{fam}_tune_experience.md" for fam in FAMILIES
    ]
    for name in names:
        src = wisdom / name
        if not src.is_file():
            continue
        dest = dest_dir / name
        if dest.resolve() == src.resolve():
            continue
        if dest.exists():
            dest.unlink()
        shutil.move(str(src), str(dest))
        moved.append(name)
    return moved


def classify_subset(root: Path, row: dict) -> dict:
    """Dream against expert-anchor mIoU: trap vs confirmed gain vs neither."""
    gains, pains, tip = subset_gain_pain(row["results"])
    baseline = next(
        (r for r in row["results"] if str(r.get("arm")) == "baseline"), None
    )
    tip_miou = (
        None if tip is None else stage6_miou(row["tune_root"], str(tip.get("arm")))
    )
    floor_miou = anchor_miou(root, row["subset"])
    rules = consolidate_rules(row["results"])
    proxy_rose = (
        tip is not None
        and baseline is not None
        and float(tip["proxy"]) > float(baseline["proxy"]) + 1e-12
    )
    miou_rose = (
        tip_miou is not None
        and floor_miou is not None
        and tip_miou > floor_miou + 1e-12
    )
    is_trap = bool(
        proxy_rose
        and tip_miou is not None
        and floor_miou is not None
        and tip_miou <= floor_miou + 1e-12
    )
    return {
        "subset": row["subset"],
        "family": row.get("family"),
        "gains": gains,
        "pains": pains,
        "tip": tip,
        "baseline": baseline,
        "tip_miou": tip_miou,
        "anchor_miou": floor_miou,
        "rules": rules,
        "proxy_rose": proxy_rose,
        "miou_rose": miou_rose,
        "is_trap": is_trap,
    }


def write_ga_best(root: Path, subsets: list[dict]) -> Path:
    """Distilled GA audit under dikw/wisdom/ga/. No rationales."""
    by_family: dict[str, list[dict]] = {fam: [] for fam in FAMILIES}
    for row in subsets:
        fam = row.get("family")
        if fam in by_family:
            by_family[fam].append(row)

    lines = [
        "# GA best (audit)",
        "",
        "Audit of compact-proxy GA search. Not loaded by propose.",
        "Scores are compact proxy, not ground-truth mIoU.",
        "Loaded advice lives in `traps.md` and GT `best.md` / `*_tune_experience.md`.",
        "Floor mIoU is the expert anchor (`data/anchor`), not grok deployment.",
        "",
    ]
    for family in FAMILIES:
        lines.append(f"## {family}")
        lines.append("")
        rows = by_family[family]
        if not rows:
            lines.extend(["- none yet", ""])
            continue
        for row in rows:
            info = classify_subset(root, row)
            tip = info["tip"]
            baseline = info["baseline"]
            lines.append(f"### subset `{row['subset']}`")
            lines.append("")
            if baseline is not None:
                lines.append(f"- floor_proxy: {float(baseline['proxy']):.3f}")
            if tip is not None:
                lines.append(f"- best_proxy: {float(tip['proxy']):.3f}")
                lines.append(f"- arm: `{tip.get('arm')}`")
            if info["tip_miou"] is not None:
                lines.append(f"- stage6_mIoU: {info['tip_miou']:.3f}")
            if info["anchor_miou"] is not None:
                lines.append(f"- anchor_mIoU: {info['anchor_miou']:.3f}")
            if info["is_trap"]:
                lines.append(
                    "- verdict: trap (proxy rose, mIoU did not beat expert anchor)"
                )
            elif info["miou_rose"]:
                lines.append("- verdict: mIoU rise")
            else:
                lines.append("- verdict: no confirmed mIoU rise")
            lines.append("")
            if info["rules"]:
                lines.append("Rules:")
                lines.append("")
                for rule in info["rules"]:
                    lines.append(f"- {rule}")
                lines.append("")
        lines.append("")
    path = ga_best_path(root)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8")
    return path


def write_ga_experience(root: Path, family: str, subsets: list[dict]) -> Path:
    """Distilled GA family audit under dikw/wisdom/ga/. No rationales."""
    path = ga_experience_path(root, family)
    path.parent.mkdir(parents=True, exist_ok=True)
    lines = [
        f"# GA {family} tune experience (audit)",
        "",
        f"Status: distilled GA proxy audit for family {family}. Not loaded by propose.",
        "Scores are compact proxy, not ground-truth mIoU.",
        "Floor mIoU is the expert anchor.",
        "",
    ]
    for row in subsets:
        if row.get("family") != family:
            continue
        info = classify_subset(root, row)
        lines.append(f"## subset `{row['subset']}`")
        lines.append("")
        tip = info["tip"]
        if tip is not None:
            lines.append(
                f"- tip arm=`{tip.get('arm')}` proxy={float(tip['proxy']):.3f}"
            )
        if info["tip_miou"] is not None and info["anchor_miou"] is not None:
            lines.append(
                f"- stage6_mIoU={info['tip_miou']:.3f} "
                f"anchor_mIoU={info['anchor_miou']:.3f}"
            )
        if info["is_trap"]:
            lines.append("- trap: proxy rose without mIoU rise over anchor")
        elif info["miou_rose"]:
            lines.append("- confirmed: stage-6 mIoU beat expert anchor")
        for rule in info["rules"]:
            lines.append(f"- rule: {rule}")
        lines.append("")
    path.write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8")
    return path


def write_traps(root: Path, subsets: list[dict]) -> Path:
    """Short trap note per family: proxy rose and stage-6 did not beat expert anchor."""
    by_family: dict[str, list[str]] = {fam: [] for fam in FAMILIES}
    for row in subsets:
        fam = row.get("family")
        if fam not in by_family:
            continue
        info = classify_subset(root, row)
        if not info["is_trap"]:
            continue
        tip = info["tip"]
        rule = info["rules"][0] if info["rules"] else _format_overrides(
            (tip or {}).get("overrides") or {}
        )
        knob = rule.split(";")[0].strip().rstrip(".") if rule else "(unknown)"
        floor = info["anchor_miou"]
        tip_m = info["tip_miou"]
        by_family[fam].append(
            f"- `{row['subset']}` {knob}; proxy rose, mIoU did not beat expert anchor "
            f"({floor:.3f} -> {tip_m:.3f})"
        )

    lines = [
        "# GA traps",
        "",
        "Proxy rises whose stage-6 mIoU did not beat the expert anchor.",
        "Loaded by GA propose as warnings. No rationales.",
        "",
    ]
    for family in FAMILIES:
        lines.append(f"## {family}")
        lines.append("")
        entries = by_family[family]
        if not entries:
            lines.append("- none yet")
        else:
            lines.extend(entries)
        lines.append("")
    path = ga_traps_path(root)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8")
    return path


def append_miou_confirmed(root: Path, subsets: list[dict]) -> list[str]:
    """Append short mIoU rules only where stage-6 beat the expert anchor."""
    written: list[str] = []
    for row in subsets:
        fam = row.get("family")
        if fam not in FAMILIES:
            continue
        info = classify_subset(root, row)
        if not info["miou_rose"] or info["tip"] is None:
            continue
        tip = info["tip"]
        arm = str(tip.get("arm") or "")
        overrides = tip.get("overrides") or {}
        _append_family_experience_rule(
            root,
            fam,
            arm=arm,
            subset=row["subset"],
            miou=float(info["tip_miou"]),
            overrides=overrides,
        )
        _append_best_gain(
            root,
            fam,
            arm=arm,
            subset=row["subset"],
            miou=float(info["tip_miou"]),
            dep_miou=float(info["anchor_miou"]),
            overrides=overrides,
        )
        written.append(f"{row['subset']}:{arm}")
    return written


def delete_no_progress(
    root: Path, subsets: list[dict], *, dry_run: bool = False
) -> list[str]:
    """Delete unkept stage trees under data/ga. Keep *_result.json and kept arms."""
    deleted: list[str] = []
    root = Path(root).resolve()
    for row in subsets:
        tune_root = Path(row["tune_root"])
        keep = cited_kept_arms(row["results"])
        for result in sorted(tune_root.glob("*_result.json")):
            arm = result.name[: -len("_result.json")]
            if arm in keep:
                continue
            for path in (
                tune_root / arm,
                tune_root / "params" / arm,
                tune_root / f"{arm}_stages.log",
            ):
                if not path.exists():
                    continue
                rel = str(path.relative_to(root))
                if dry_run:
                    deleted.append(rel)
                    continue
                if path.is_dir():
                    shutil.rmtree(path)
                else:
                    path.unlink()
                deleted.append(rel)
    return deleted


def scan_ga_tune_conflicts(root: Path, subsets: list[dict]) -> list[dict]:
    conflicts = list(scan_prior_tune_conflicts(root))
    worse: list[str] = []
    for row in subsets:
        info = classify_subset(root, row)
        if not info["is_trap"] or info["tip"] is None or info["baseline"] is None:
            continue
        tip = info["tip"]
        baseline = info["baseline"]
        worse.append(
            f"{row['subset']} proxy {float(baseline['proxy']):.3f}->{float(tip['proxy']):.3f} "
            f"mIoU {info['anchor_miou']:.3f}->{info['tip_miou']:.3f}"
        )
    if worse:
        conflicts.append(
            _conflict(
                "ga_proxy_rise_not_miou_rise",
                "A kept compact-proxy rise on a GA subset does not raise ground-truth mIoU over the expert anchor.",
                [
                    "Raise the compact proxy without labels, then score the tip with stage 6.",
                    "Treat only stage-6 mIoU above the expert anchor as a confirmed gain.",
                    "Record the chain as a trap in dikw/wisdom/ga/traps.md.",
                ],
                [
                    "Proxy and mIoU can move in opposite directions.",
                    *worse,
                ],
            )
        )
    return conflicts


def scan_ga_architecture(
    root: Path, *, best_before: str | None, subsets: list[dict]
) -> list[dict]:
    findings: list[dict] = []
    if (Path(root) / "agents" / "prior_agent").is_dir():
        findings.extend(scan_prior_architecture(root))
    wisdom = Path(root) / "dikw" / "wisdom"
    root_ga = [p.name for p in wisdom.glob("ga_*.md") if p.is_file()]
    root_traps = wisdom / "traps.md"
    if root_traps.is_file() and "GA traps" in root_traps.read_text(
        encoding="utf-8", errors="replace"
    ):
        root_ga.append("traps.md")
    if root_ga:
        findings.append(
            _conflict(
                "ga_wisdom_at_root",
                "GA audit files still sit at dikw/wisdom/ root.",
                [
                    "Move ga_*.md / GA traps.md under dikw/wisdom/ga/.",
                    "GA propose loads dikw/wisdom/ga/traps.md, not root ledgers.",
                ],
                root_ga,
            )
        )
    ga_best = ga_best_path(root)
    if ga_best.is_file():
        text = ga_best.read_text(encoding="utf-8")
        if "Mean IoU:" in text and "stage6_mIoU" not in text:
            findings.append(
                _conflict(
                    "ga_best_labelled_as_miou",
                    "`ga_best.md` labels proxy scores as Mean IoU.",
                    ["Record compact proxy as proxy."],
                    ["Ground-truth mIoU belongs only in stage6_mIoU lines or GT best.md."],
                )
            )
    for row in subsets:
        keep = cited_kept_arms(row["results"])
        tune_root = Path(row["tune_root"])
        for arm in sorted(keep):
            result = tune_root / f"{arm}_result.json"
            if not result.is_file():
                findings.append(
                    _conflict(
                        "ga_prune_deleted_kept_result",
                        f"Kept arm `{arm}` lost its `*_result.json` on subset {row['subset']}.",
                        ["Keep every kept and baseline result json."],
                        ["Prune deletes stage trees for unkept arms only."],
                    )
                )
    return findings


def close_plan(
    root: Path,
    family: str | None = None,
    *,
    dry_run: bool = False,
) -> dict:
    """End GA proxy refinement (sleep / dream).

    1. Relocate legacy ga ledgers under dikw/wisdom/ga/.
    2. Consolidate ladders; write distilled audit + traps.md.
    3. Append short mIoU rules only where stage-6 beat the expert anchor.
    4. Delete unkept stage trees (keep *_result.json).
    5. Merge tune_conflicts.md and architecture audit.
    """
    root = Path(root).resolve()
    fam = None if family is None else family.strip().lower()
    if fam is not None and fam not in FAMILIES:
        raise ValueError(f"unknown_family:{family}")

    best_path = root / "dikw" / "wisdom" / "best.md"
    best_before = best_path.read_text(encoding="utf-8") if best_path.is_file() else None

    all_subsets = list_ga_subsets(root)
    target = (
        all_subsets
        if fam is None
        else [row for row in all_subsets if row.get("family") == fam]
    )

    experience_paths: list[str] = []
    ga_best = None
    traps = None
    leftovers: list[str] = []
    relocated: list[str] = []
    miou_appended: list[str] = []
    if not dry_run:
        relocated = relocate_legacy_ga_files(root)
        ga_best = write_ga_best(root, all_subsets)
        families_to_write = FAMILIES if fam is None else (fam,)
        for name in families_to_write:
            path = write_ga_experience(root, name, all_subsets)
            experience_paths.append(str(path))
        traps = write_traps(root, all_subsets)
        miou_appended = append_miou_confirmed(root, target if fam else all_subsets)
        leftovers = delete_no_progress(
            root, target if fam else all_subsets, dry_run=False
        )
        all_subsets = list_ga_subsets(root)
    else:
        leftovers = delete_no_progress(
            root, target if fam else all_subsets, dry_run=True
        )

    tune = scan_ga_tune_conflicts(root, all_subsets)
    architecture_open = scan_ga_architecture(
        root, best_before=best_before, subsets=all_subsets
    )
    architecture_repaired: list[str] = []
    tune_file = None if dry_run else write_tune_conflicts(root, tune)
    architecture_file = None
    if not dry_run:
        architecture_file = write_architecture_audit(root, architecture_open)
        if architecture_open:
            architecture_repaired = repair_architecture_findings(root, architecture_open)
            architecture_open = scan_ga_architecture(
                root, best_before=best_before, subsets=all_subsets
            )
            architecture_file = write_architecture_audit(root, architecture_open)

    return {
        "family": fam,
        "ga_best": str(ga_best) if ga_best else None,
        "traps": str(traps) if traps else None,
        "experience": experience_paths,
        "relocated": relocated,
        "miou_appended": miou_appended,
        "leftovers": leftovers,
        "tune_conflicts": tune,
        "tune_conflicts_path": str(tune_file) if tune_file else None,
        "architecture_audit": architecture_open,
        "architecture_audit_path": str(architecture_file) if architecture_file else None,
        "architecture_repaired": architecture_repaired,
        "architecture_ok": not architecture_open,
        "best_md_changed": (
            best_before is not None
            and best_path.is_file()
            and best_path.read_text(encoding="utf-8") != best_before
        ),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="ga_agent.close_plan")
    parser.add_argument("--root", type=Path, default=Path.cwd())
    parser.add_argument(
        "--family",
        default=None,
        choices=sorted(FAMILIES),
        help="Limit prune/experience rewrite to one family (default: all)",
    )
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)
    summary = close_plan(args.root, family=args.family, dry_run=args.dry_run)
    print(json.dumps(summary, indent=2), flush=True)
    if not summary.get("architecture_ok", True):
        print(
            "ARCHITECTURE_AUDIT_OPEN: auto-repair exhausted; "
            "fix every remaining open finding now, then re-run close_plan.",
            flush=True,
        )
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
