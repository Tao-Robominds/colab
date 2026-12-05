"""End a proxy refinement campaign: wisdom, prune, conflicts, architecture."""
from __future__ import annotations

import argparse
import json
import re
import shutil
from pathlib import Path

from prior_agent.close_plan import (
    architecture_audit_path,
    merge_conflicts,
    repair_architecture_findings,
    scan_architecture_audit as scan_prior_architecture,
    scan_tune_conflicts as scan_prior_tune_conflicts,
    tune_conflicts_path,
    write_architecture_audit,
    write_tune_conflicts,
)
from prior_agent.runner import parse_performance

FAMILIES = ("staggered", "continuous", "complex")
ARM_NAME_RE = re.compile(r"arm=`([^`]+)`")


def proxy_best_path(root: Path) -> Path:
    return Path(root) / "dikw" / "wisdom" / "proxy_best.md"


def proxy_experience_path(root: Path, family: str) -> Path:
    return Path(root) / "dikw" / "wisdom" / f"proxy_{family}_tune_experience.md"


def refinement_root(root: Path, model: str = "opus") -> Path:
    return Path(root) / "data" / "refinement" / model


def _conflict(
    conflict_id: str,
    inconsistency: str,
    trying_to_do: list[str],
    stops_making_sense: list[str],
    *,
    status: str = "open",
) -> dict:
    return {
        "id": conflict_id,
        "status": status,
        "inconsistency": inconsistency.strip(),
        "trying_to_do": [line.strip() for line in trying_to_do if line.strip()],
        "stops_making_sense": [
            line.strip() for line in stops_making_sense if line.strip()
        ],
    }


def load_subset_results(tune_root: Path) -> list[dict]:
    rows: list[dict] = []
    for path in sorted(tune_root.glob("*_result.json")):
        entry = json.loads(path.read_text())
        if not entry.get("arm"):
            entry["arm"] = path.name[: -len("_result.json")]
        entry["_path"] = str(path)
        rows.append(entry)
    return rows


def list_refined_subsets(root: Path, *, family: str | None = None) -> list[dict]:
    """Return subset dirs under data/refinement/opus, optionally filtered by family."""
    base = refinement_root(root)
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


def _format_overrides(overrides: dict) -> str:
    flat: list[str] = []
    for _fname, keys in sorted((overrides or {}).items()):
        if not isinstance(keys, dict):
            continue
        for key, value in sorted(keys.items()):
            flat.append(f"{key}={value}")
    return "; ".join(flat) if flat else "(none)"


def subset_gain_pain(results: list[dict]) -> tuple[list[dict], list[dict], dict | None]:
    """Return (gains, pains, tip) for one subset. Tip is highest kept by proxy."""
    kept = [r for r in results if r.get("kept") is not False and "proxy" in r]
    tip = max(kept, key=lambda r: float(r["proxy"])) if kept else None
    gains: list[dict] = []
    pains: list[dict] = []
    for row in results:
        arm = str(row.get("arm") or "")
        if arm == "baseline":
            continue
        if "proxy" not in row:
            continue
        proxy = float(row["proxy"])
        parent = row.get("parent_proxy")
        parent_proxy = None if parent is None else float(parent)
        if row.get("kept") is not False and parent_proxy is not None:
            if proxy > parent_proxy + 1e-12:
                gains.append(row)
        elif row.get("kept") is False:
            pains.append(row)
    gains.sort(key=lambda r: float(r["proxy"]))
    return gains, pains, tip


def write_proxy_best(root: Path, subsets: list[dict]) -> Path:
    """Rewrite proxy_best.md from current refinement results."""
    by_family: dict[str, list[dict]] = {fam: [] for fam in FAMILIES}
    for row in subsets:
        fam = row.get("family")
        if fam in by_family:
            by_family[fam].append(row)

    lines = [
        "# Proxy best",
        "",
        "Open this file before a proxy refinement run. One section per family.",
        "Scores are compact proxy, not ground-truth mIoU.",
        "The best is the parent. A best never falls.",
        "",
    ]
    for family in FAMILIES:
        rows = by_family[family]
        lines.append(f"## {family}")
        lines.append("")
        if not rows:
            lines.extend(["- none yet", ""])
            continue
        for row in rows:
            subset = row["subset"]
            results = row["results"]
            gains, pains, tip = subset_gain_pain(results)
            baseline = next(
                (r for r in results if str(r.get("arm")) == "baseline"), None
            )
            floor = None if baseline is None else float(baseline["proxy"])
            best_proxy = None if tip is None else float(tip["proxy"])
            best_arm = None if tip is None else str(tip.get("arm"))
            miou = (
                None
                if tip is None
                else stage6_miou(row["tune_root"], str(tip.get("arm")))
            )
            lines.append(f"### subset `{subset}`")
            lines.append("")
            if floor is not None:
                lines.append(f"- floor_proxy: {floor:.3f}")
            if best_proxy is not None:
                lines.append(f"- best_proxy: {best_proxy:.3f}")
            if best_arm:
                lines.append(f"- arm: `{best_arm}`")
            if miou is not None:
                lines.append(f"- stage6_mIoU: {miou:.3f}")
            lines.append("")
            lines.append("### Gain")
            lines.append("")
            if not gains:
                lines.append("- none yet")
            else:
                for g in gains:
                    parent = float(g.get("parent_proxy") or 0.0)
                    child = float(g["proxy"])
                    ov = _format_overrides(g.get("overrides") or {})
                    rationale = (g.get("rationale") or "kept rise").strip()
                    rationale = " ".join(rationale.split())
                    lines.append(
                        f"- {parent:.3f} -> {child:.3f} | {ov} | {rationale} | "
                        f"arm=`{g.get('arm')}`"
                    )
            lines.append("")
            lines.append("### Pain")
            lines.append("")
            if not pains:
                lines.append("- none yet")
            else:
                for p in pains:
                    parent = p.get("parent_proxy")
                    parent_s = "n/a" if parent is None else f"{float(parent):.3f}"
                    child = float(p["proxy"])
                    reason = p.get("reject_reason") or "no_proxy_rise"
                    rationale = (p.get("rationale") or reason).strip()
                    rationale = " ".join(rationale.split())
                    lines.append(
                        f"- {parent_s} -> {child:.3f} | {reason} | {rationale} | "
                        f"arm=`{p.get('arm')}`"
                    )
            lines.append("")
        lines.append("")
    path = proxy_best_path(root)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines).rstrip() + "\n")
    return path


def write_proxy_experience(root: Path, family: str, subsets: list[dict]) -> Path:
    """Rewrite proxy_<family>_tune_experience.md from kept rises and pains."""
    path = proxy_experience_path(root, family)
    path.parent.mkdir(parents=True, exist_ok=True)
    lines = [
        f"# Proxy {family} tune experience",
        "",
        f"Status: distilled proxy refinement experience for family {family}.",
        "Scores are compact proxy, not ground-truth mIoU.",
        "`proxy_best.md` updates at refinement `close_plan`.",
        "",
    ]
    for row in subsets:
        if row.get("family") != family:
            continue
        gains, pains, _tip = subset_gain_pain(row["results"])
        for g in gains:
            arm = str(g.get("arm") or "")
            ov = json.dumps(g.get("overrides") or {}, sort_keys=True)
            lines.extend(
                [
                    f"## {arm}",
                    "",
                    f"Subset: `{row['subset']}`.",
                    f"Mean proxy: **{float(g['proxy']):.3f}**.",
                    f"Intervention: overrides `{ov}`.",
                    f"Rationale: {(g.get('rationale') or 'kept rise').strip()}",
                    "Applicability: Proxy refinement without ground truth on this subset.",
                    "Falsifier: Compact proxy does not rise above the parent by min_delta.",
                    "",
                ]
            )
        for p in pains:
            arm = str(p.get("arm") or "")
            ov = json.dumps(p.get("overrides") or {}, sort_keys=True)
            reason = p.get("reject_reason") or "no_proxy_rise"
            lines.extend(
                [
                    f"## Pain: {arm}",
                    "",
                    f"Subset: `{row['subset']}`.",
                    f"Mechanism: Unkept proxy try ({reason}).",
                    f"Intervention: overrides `{ov}`.",
                    f"Rationale: {(p.get('rationale') or reason).strip()}",
                    "Applicability: Proxy refinement without ground truth on this subset.",
                    "Falsifier: Replaying this override set as the next parent.",
                    "",
                ]
            )
    path.write_text("\n".join(lines).rstrip() + "\n")
    return path


def cited_kept_arms(results: list[dict]) -> set[str]:
    names = {"baseline"}
    for row in results:
        if row.get("kept") is False:
            continue
        arm = str(row.get("arm") or "").strip()
        if arm:
            names.add(arm)
    return names


def delete_no_progress(
    root: Path, subsets: list[dict], *, dry_run: bool = False
) -> list[str]:
    """Delete unkept stage trees. Keep *_result.json and kept/baseline arms."""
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


def scan_refinement_tune_conflicts(root: Path, subsets: list[dict]) -> list[dict]:
    """Prior tune conflicts plus proxy-vs-mIoU disagreement when observed."""
    conflicts = list(scan_prior_tune_conflicts(root))
    worse: list[str] = []
    for row in subsets:
        gains, _pains, tip = subset_gain_pain(row["results"])
        if tip is None or not gains:
            continue
        baseline = next(
            (r for r in row["results"] if str(r.get("arm")) == "baseline"), None
        )
        miou = stage6_miou(row["tune_root"], str(tip.get("arm")))
        if miou is None or baseline is None:
            continue
        # Deployment mIoU lives on the deployment tree; baseline proxy tip comparison
        # uses stage-6 of the tip vs stored deployment when present.
        dep = (
            Path(root)
            / "data"
            / "deployment"
            / row["subset"]
            / "evaluation"
            / "performance.md"
        )
        if not dep.is_file():
            continue
        try:
            dep_miou = float(parse_performance(dep)["mIoU"])
        except Exception:
            continue
        if float(tip["proxy"]) > float(baseline["proxy"]) + 1e-12 and miou <= dep_miou + 1e-12:
            worse.append(
                f"{row['subset']} proxy {float(baseline['proxy']):.3f}->{float(tip['proxy']):.3f} "
                f"mIoU {dep_miou:.3f}->{miou:.3f}"
            )
    if worse:
        conflicts.append(
            _conflict(
                "proxy_rise_not_miou_rise",
                "A kept compact-proxy rise on a deployment subset does not raise ground-truth mIoU.",
                [
                    "Raise the compact proxy without labels, then score the tip with stage 6.",
                    "Replace deployment only when stage-6 mIoU is strictly higher.",
                ],
                [
                    "Proxy and mIoU can move in opposite directions.",
                    "Continuous 3-2 / 3-4 / 3-5 / 3-8 kept proxy ladders that did not beat deployment mIoU.",
                    *worse,
                ],
            )
        )
    return conflicts


def scan_refinement_architecture(
    root: Path, *, best_before: str | None, subsets: list[dict]
) -> list[dict]:
    """Refinement close contracts, plus prior audit when this is a full repo tree."""
    findings: list[dict] = []
    if (Path(root) / "agents" / "prior_agent").is_dir():
        findings.extend(scan_prior_architecture(root))
    best = Path(root) / "dikw" / "wisdom" / "best.md"
    if best_before is not None and best.is_file() and best.read_text() != best_before:
        findings.append(
            _conflict(
                "refinement_close_rewrote_best_md",
                "Refinement `close_plan` changed `dikw/wisdom/best.md`.",
                ["Write proxy gain and pain into `proxy_best.md` only."],
                [
                    "Ground-truth `best.md` belongs to the prior-agent close plan.",
                    "Proxy refinement must not rewrite GT best.",
                ],
            )
        )
    proxy_best = proxy_best_path(root)
    if proxy_best.is_file():
        text = proxy_best.read_text()
        if "Mean IoU:" in text and "stage6_mIoU" not in text:
            findings.append(
                _conflict(
                    "proxy_best_labelled_as_miou",
                    "`proxy_best.md` labels proxy scores as Mean IoU.",
                    ["Record compact proxy as proxy."],
                    ["Ground-truth mIoU belongs only in stage6_mIoU lines or GT best.md."],
                )
            )
    for row in subsets:
        keep = cited_kept_arms(row["results"])
        tune_root = Path(row["tune_root"])
        for arm in sorted(keep):
            stage = tune_root / arm
            # baseline and kept tips should retain a stage tree when one existed pre-close.
            # Only flag when result says kept and params exist but stage dir is gone after prune
            # of a different arm — check kept arms that still have result and had marker expectation.
            result = tune_root / f"{arm}_result.json"
            if not result.is_file():
                findings.append(
                    _conflict(
                        "refinement_prune_deleted_kept_result",
                        f"Kept arm `{arm}` lost its `*_result.json` on subset {row['subset']}.",
                        ["Keep every kept and baseline result json."],
                        ["Prune deletes stage trees for unkept arms only."],
                    )
                )
            # If there is still an unkept result, its stage tree must be gone after a real close.
    return findings


def close_plan(
    root: Path,
    family: str | None = None,
    *,
    dry_run: bool = False,
    model: str = "opus",
) -> dict:
    """End proxy refinement.

    1. Write proxy experience and proxy_best gain/pain.
    2. Delete unkept stage trees (keep *_result.json).
    3. Merge tune_conflicts.md.
    4. Architecture audit: detect → auto-repair when possible → re-detect → record.
    """
    root = Path(root).resolve()
    fam = None if family is None else family.strip().lower()
    if fam is not None and fam not in FAMILIES:
        raise ValueError(f"unknown_family:{family}")

    best_path = root / "dikw" / "wisdom" / "best.md"
    best_before = best_path.read_text() if best_path.is_file() else None

    # Load all subsets for wisdom (family filter only limits prune/experience rewrite scope
    # when provided — wisdom files still rewrite that family's sections from disk).
    all_subsets = list_refined_subsets(root)
    # Ensure tune_root uses the requested model path
    for row in all_subsets:
        row["tune_root"] = refinement_root(root, model) / row["subset"]
        row["results"] = load_subset_results(row["tune_root"])

    target = (
        all_subsets
        if fam is None
        else [row for row in all_subsets if row.get("family") == fam]
    )
    if fam is not None and not target:
        # Still allow closing an empty family (writes empty section).
        pass

    experience_paths: list[str] = []
    proxy_best = None
    leftovers: list[str] = []
    if not dry_run:
        proxy_best = write_proxy_best(root, all_subsets)
        families_to_write = FAMILIES if fam is None else (fam,)
        for name in families_to_write:
            path = write_proxy_experience(root, name, all_subsets)
            experience_paths.append(str(path))
        leftovers = delete_no_progress(root, target if fam else all_subsets, dry_run=False)
        # Reload after prune for architecture checks.
        all_subsets = list_refined_subsets(root)
        for row in all_subsets:
            row["tune_root"] = refinement_root(root, model) / row["subset"]
            row["results"] = load_subset_results(row["tune_root"])
    else:
        leftovers = delete_no_progress(
            root, target if fam else all_subsets, dry_run=True
        )

    tune = scan_refinement_tune_conflicts(root, all_subsets)
    architecture_open = scan_refinement_architecture(
        root, best_before=best_before, subsets=all_subsets
    )
    architecture_repaired: list[str] = []
    tune_file = None if dry_run else write_tune_conflicts(root, tune)
    architecture_file = None
    if not dry_run:
        architecture_file = write_architecture_audit(root, architecture_open)
        if architecture_open:
            architecture_repaired = repair_architecture_findings(root, architecture_open)
            architecture_open = scan_refinement_architecture(
                root, best_before=best_before, subsets=all_subsets
            )
            architecture_file = write_architecture_audit(root, architecture_open)

    return {
        "family": fam,
        "model": model,
        "proxy_best": str(proxy_best) if proxy_best else None,
        "experience": experience_paths,
        "leftovers": leftovers,
        "tune_conflicts": tune,
        "tune_conflicts_path": str(tune_file) if tune_file else None,
        "architecture_audit": architecture_open,
        "architecture_audit_path": str(architecture_file) if architecture_file else None,
        "architecture_repaired": architecture_repaired,
        "architecture_ok": not architecture_open,
        "best_md_unchanged": (
            best_before is None
            or not best_path.is_file()
            or best_path.read_text() == best_before
        ),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="refinement_agent.close_plan")
    parser.add_argument("--root", type=Path, default=Path.cwd())
    parser.add_argument(
        "--family",
        default=None,
        choices=sorted(FAMILIES),
        help="Limit prune/experience rewrite to one family (default: all)",
    )
    parser.add_argument("--model", default="opus")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)
    summary = close_plan(
        args.root, family=args.family, dry_run=args.dry_run, model=args.model
    )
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
