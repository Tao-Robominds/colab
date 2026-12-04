from __future__ import annotations

import argparse
import json
import re
import shutil
from pathlib import Path


FAMILY_SCAN = {
    "staggered": "1-1",
    "complex": "5-1",
    "continuous": "3-1",
}

ARM_NAME_RE = re.compile(r"arm=`([^`]+)`")
EXPERIENCE_ARM_RE = re.compile(r"^## (?!Pain:)(.+)$", re.M)


def family_experience_path(root: Path, family: str) -> Path:
    return Path(root) / "dikw" / "wisdom" / f"{family}_tune_experience.md"


def best_path(root: Path) -> Path:
    return Path(root) / "dikw" / "wisdom" / "best.md"


def tune_conflicts_path(root: Path) -> Path:
    """Historic ledger for tuning / pipeline / strategy disagreements."""
    return Path(root) / "tune_conflicts.md"


def architecture_audit_path(root: Path) -> Path:
    """Historic ledger for architecture bug fixes. Open findings must be fixed at once."""
    return Path(root) / "architecture_audit.md"


def load_result_arms(root: Path, scan: str) -> list[dict]:
    root = Path(root)
    tune = root / "data" / "development" / scan
    rows: list[dict] = []
    if not tune.is_dir():
        return rows
    for path in sorted(tune.glob("*/tune/*_result.json")):
        entry = json.loads(path.read_text())
        if "mIoU" not in entry:
            continue
        if not entry.get("arm"):
            entry["arm"] = path.name[: -len("_result.json")]
        entry["_path"] = str(path)
        rows.append(entry)
    rows.sort(key=lambda row: (-float(row["mIoU"]), str(row.get("arm") or "")))
    return rows


def parse_best_miou(root: Path, family: str) -> float | None:
    path = best_path(root)
    if not path.is_file():
        return None
    text = path.read_text()
    sections = re.split(r"^## ", text, flags=re.M)
    for section in sections[1:]:
        lines = section.strip().splitlines()
        if not lines:
            continue
        if lines[0].strip().lower() != family:
            continue
        for line in lines[1:]:
            if line.startswith("- best:"):
                return float(line.split(":", 1)[1].strip())
    return None


def kept_rises(root: Path, family: str) -> list[dict]:
    scan = FAMILY_SCAN[family]
    best = parse_best_miou(root, family)
    rows = load_result_arms(root, scan)
    rises = []
    for row in rows:
        if not row.get("kept"):
            continue
        miou = float(row["mIoU"])
        parent = row.get("parent_miou")
        if parent is None:
            parent = best
        if parent is None:
            continue
        if miou > float(parent) + 1e-12:
            rises.append(row)
    return rises


def family_kept_tip(root: Path, family: str) -> tuple[str, float] | None:
    """Highest kept arm tip for a family, or None."""
    scan = FAMILY_SCAN[family]
    tip: tuple[str, float] | None = None
    for row in load_result_arms(root, scan):
        if not row.get("kept"):
            continue
        if row.get("family") and str(row["family"]) != family:
            continue
        miou = float(row["mIoU"])
        arm = str(row.get("arm") or "")
        if not arm:
            continue
        if tip is None or miou > tip[1] + 1e-12:
            tip = (arm, miou)
    return tip


def best_lag_families(root: Path) -> list[dict]:
    """Families whose best is below a kept tip on disk."""
    lags: list[dict] = []
    for family in FAMILY_SCAN:
        best = parse_best_miou(root, family)
        tip = family_kept_tip(root, family)
        if tip is None:
            continue
        if best is None or tip[1] > float(best) + 1e-12:
            lags.append(
                {
                    "family": family,
                    "best": best,
                    "tip_arm": tip[0],
                    "tip_miou": tip[1],
                }
            )
    return lags


def save_experience_if_rise(root: Path, family: str) -> Path | None:
    rises = kept_rises(root, family)
    if not rises:
        return None
    path = family_experience_path(root, family)
    path.parent.mkdir(parents=True, exist_ok=True)
    existing = path.read_text() if path.is_file() else ""
    changed = False
    blocks: list[str] = []
    for row in rises:
        arm = str(row.get("arm") or "")
        if arm and f"## {arm}" in existing:
            continue
        overrides = json.dumps(row.get("overrides") or {}, sort_keys=True)
        classes = json.dumps(row.get("classes") or {}, sort_keys=True)
        blocks.extend(
            [
                f"## {arm}",
                "",
                f"Mean IoU: **{float(row['mIoU']):.3f}**.",
                f"Class IoUs: {classes}.",
                f"Intervention: overrides `{overrides}`.",
                f"Rationale: {(row.get('rationale') or 'kept rise').strip()}",
                "Applicability: Development ground truth on this scan.",
                "Falsifier: Mean IoU does not rise above the parent.",
                "",
            ]
        )
        changed = True
    if not changed:
        return path
    if existing and not existing.endswith("\n"):
        existing += "\n"
    if not existing:
        existing = (
            f"# {family.capitalize()} tune experience\n\n"
            f"Status: distilled experience for family {family}. "
            f"Scan `data/scans/{FAMILY_SCAN[family]}.txt`.\n\n"
        )
    path.write_text(existing + "\n".join(blocks))
    return path


def write_best(root: Path, *, dry_run: bool = False) -> dict:
    """Rewrite gain and pain into best.md via prior_agent.development_best."""
    from prior_agent import development_best as sb

    return sb.record(Path(root).resolve(), dry_run=dry_run)


def cited_arm_names(root: Path, family: str) -> set[str]:
    """Arms named by experience, gain, pain, or the best arm path."""
    root = Path(root)
    names: set[str] = {"baseline"}
    experience = family_experience_path(root, family)
    if experience.is_file():
        for match in EXPERIENCE_ARM_RE.finditer(experience.read_text()):
            title = match.group(1).strip()
            if title:
                names.add(title.split("/")[-1])
    ledger = best_path(root)
    if ledger.is_file():
        text = ledger.read_text()
        sections = re.split(r"^## ", text, flags=re.M)
        body = ""
        for section in sections[1:]:
            if section.splitlines()[0].strip().lower() == family:
                body = section
                break
        for match in ARM_NAME_RE.finditer(body):
            names.add(match.group(1).split("/")[-1])
        arm_line = re.search(r"^- arm:\s*`([^`]+)`", body, re.M)
        if arm_line:
            names.add(arm_line.group(1).split("/")[-1])
    return names


def delete_search_leftovers(
    root: Path, family: str, *, dry_run: bool = False
) -> list[str]:
    """Delete stage trees not named by experience, gain, or pain.

    Keeps *_result.json so the name stays already-tried. Keeps baseline and
    every arm cited by experience, gain, pain, or the best arm path.
    """
    root = Path(root).resolve()
    family = family.strip().lower()
    if family not in FAMILY_SCAN:
        raise ValueError(f"unknown_family:{family}")
    scan = FAMILY_SCAN[family]
    keep = cited_arm_names(root, family)
    deleted: list[str] = []
    tune_roots = sorted((root / "data" / "development" / scan).glob("*/tune"))
    for tune_root in tune_roots:
        if not tune_root.is_dir():
            continue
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
        "stops_making_sense": [line.strip() for line in stops_making_sense if line.strip()],
    }


def scan_tune_conflicts(root: Path) -> list[dict]:
    """Tuning / pipeline / strategy disagreements. Historic ledger."""
    root = Path(root)
    conflicts: list[dict] = []
    instructions = root / "INSTRUCTIONS.md"
    if instructions.is_file():
        text = instructions.read_text()
        if "Flat or falling scores are pain" in text:
            conflicts.append(
                _conflict(
                    "instructions_flat_as_pain",
                    "`INSTRUCTIONS.md` treats every flat or falling score as pain.",
                    ["Record a bad score so the next try avoids it."],
                    [
                        "Pain is a tuning decision not to repeat.",
                        "A flat score is not always that decision.",
                    ],
                )
            )
    continuous = root / "dikw/wisdom/continuous_tune_experience.md"
    if continuous.is_file():
        text = continuous.read_text()
        if "Next candidates" in text or "one `K_height` step" in text:
            conflicts.append(
                _conflict(
                    "continuous_fixed_next_knob",
                    "`dikw/wisdom/continuous_tune_experience.md` names a fixed next-knob trail.",
                    ["Point the next try at one open knob."],
                    [
                        "Experience must not lock a fixed trail.",
                        "The next knob must follow the residual error on the parent cloud.",
                    ],
                )
            )
    ledger = root / "dikw/wisdom/best.md"
    if ledger.is_file():
        text = ledger.read_text()
        if "widen only" in text or "tighten outer denoise" in text:
            conflicts.append(
                _conflict(
                    "best_radical_as_trim",
                    "`dikw/wisdom/best.md` describes the radical denoise edits as ordinary trims.",
                    ["Record the denoise change that was tried."],
                    [
                        "Those edits are do-not-repeat pain.",
                        "They are not ordinary edge trims.",
                    ],
                )
            )
    dual_use_paths = [
        root / "sam4tun/continuous/5_sam.py",
        root / "sam4tun/staggered/5_sam.py",
        root / "sam4tun/complex/5_sam.py",
    ]
    if any(
        path.is_file() and "mask_r_low" in path.read_text() and "_depth_vmin" in path.read_text()
        for path in dual_use_paths
    ):
        conflicts.append(
            _conflict(
                "mask_r_depth_scale",
                "`mask_r_low` / `mask_r_high` filter points in denoise and set the SAM depth-image scale.",
                [
                    "After denoise, kept radii sit in the mask band.",
                    "The same band maps that radius range onto the full colormap.",
                    "SAM then sees the kept lining with maximum contrast.",
                ],
                [
                    "One edit changes the point cloud and the SAM image.",
                    "A score move cannot show which effect caused it.",
                    "A tight high edge saturates high-radius lining.",
                    "A low edge that is too wide flattens contrast.",
                    "A radius pack from another family can saturate the image.",
                ],
            )
        )
    return conflicts


def scan_architecture_audit(root: Path) -> list[dict]:
    """Currently open architecture bugs. Fixed ones stay in the historic ledger as solved."""
    root = Path(root)
    findings: list[dict] = []
    instructions = root / "INSTRUCTIONS.md"
    if instructions.is_file():
        text = instructions.read_text()
        if "before the next try" in text and "write_best" in text:
            findings.append(
                _conflict(
                    "instructions_clean_before_try",
                    "`INSTRUCTIONS.md` schedules write_best before the next try.",
                    ["Record gain and pain so the next try starts clean."],
                    [
                        "write_best runs only at plan end through close_plan.",
                        "A before-try rewrite can drop evidence the plan still needs.",
                    ],
                )
            )
        if "write gain and pain" in text and "write_best" not in text:
            findings.append(
                _conflict(
                    "instructions_gain_pain_owner",
                    "`INSTRUCTIONS.md` says close_plan writes gain and pain without naming write_best.",
                    ["Record gain and pain when a plan ends."],
                    ["close_plan.write_best owns the gain/pain write into best.md."],
                )
            )
    baseline = root / ".cursor/rules/private/baseline.mdc"
    if baseline.is_file():
        text = baseline.read_text()
        if "before the next try" in text:
            findings.append(
                _conflict(
                    "baseline_clean_before_try",
                    "`.cursor/rules/private/baseline.mdc` schedules a close step before the next try.",
                    ["Run close actions only at plan end."],
                    ["close_plan runs only at plan end."],
                )
            )
    best_mod = root / "agents" / "prior_agent" / "development_best.py"
    if best_mod.is_file():
        text = best_mod.read_text()
        if "highest_kept_tip" not in text:
            findings.append(
                _conflict(
                    "continuous_best_skips_kept_tip",
                    "prior_agent.development_best does not discover the highest kept tip for continuous.",
                    ["Write best from the labelled seed arm."],
                    [
                        "A kept rise above the seed must become the best.",
                        "close_plan must promote that tip when write_best misses it.",
                    ],
                )
            )
    lags = best_lag_families(root)
    if lags:
        parts: list[str] = []
        for row in lags:
            best_val = (
                "none"
                if row["best"] is None
                else f"{float(row['best']):.3f}"
            )
            parts.append(
                f"{row['family']} best={best_val} "
                f"tip={row['tip_miou']:.3f} arm={row['tip_arm']}"
            )
        findings.append(
            _conflict(
                "best_lags_kept_tip",
                f"`best.md` lags a kept tip on disk ({'; '.join(parts)}).",
                ["Record the parent score after a plan ends."],
                [
                    "The highest kept mean IoU on disk is the best.",
                    "A stale best opens the next plan on the wrong parent.",
                ],
            )
        )
    gt_push = root / "agents/prior_agent/gt_push.py"
    if gt_push.is_file():
        text = gt_push.read_text()
        if 'Family `complex`.' in text and "family_for_tunnel" not in text:
            findings.append(
                _conflict(
                    "rebuild_shelves_complex_hardcoded",
                    "`rebuild_gt_shelves` hardcodes Family `complex` for every tunnel.",
                    ["Write one shelf format for GT arms."],
                    [
                        "3-1 is continuous and 6-class.",
                        "Shelf headers and refs must follow the family.",
                    ],
                )
            )
        has_six_map = "CLASS_NAMES_6" in text and "class_names_for_labels" in text
        diagnose_locked_to_seven = (
            "def diagnose_arm" in text
            and "CLASS_NAMES_7.get(c" in text
            and "class_names_for_family" not in text
        )
        if diagnose_locked_to_seven or not has_six_map:
            findings.append(
                _conflict(
                    "diagnose_arm_class6",
                    "`diagnose_arm` is locked to the 7-class map.",
                    ["Name each class id for a 7-segment complex schema."],
                    [
                        "Scan 3-1 uses a 6-class schema.",
                        "On scan 3-1, class 6 is B2.",
                    ],
                )
            )
    plan_rules = root / "agents/prior_agent/plan_rules.py"
    if not plan_rules.is_file():
        findings.append(
            _conflict(
                "missing_plan_rules",
                "`plan_rules.py` is missing.",
                ["Share stop rules across gt_push families."],
                ["Without shared rules, plan end and budget reset drift."],
            )
        )
    else:
        text = plan_rules.read_text()
        if "MAX_NO_RISE" not in text or "apply_try_result" not in text:
            findings.append(
                _conflict(
                    "plan_rules_incomplete",
                    "`plan_rules.py` is incomplete.",
                    ["Define MAX_NO_RISE and apply_try_result in one place."],
                    ["Stop contracts must not diverge by entry point."],
                )
            )
    runner = root / "agents/prior_agent/runner.py"
    if runner.is_file():
        text = runner.read_text()
        if "CONTINUOUS_UNSUPPORTED_SAM" not in text:
            findings.append(
                _conflict(
                    "continuous_sam_ungated",
                    "`filter_overrides` does not reject continuous-unsupported SAM keys.",
                    ["Allow only knobs the continuous SAM stage applies."],
                    [
                        "continuous/5_sam.py does not apply proud, dark, or ring split keys.",
                    ],
                )
            )
    return findings


_SECTION_RE = re.compile(r"^##\s+(\S+)\s*$", re.M)
_STATUS_RE = re.compile(r"^- status:\s*(open|solved)\s*$", re.M)
_INCONSISTENCY_RE = re.compile(r"^- inconsistency:\s*(.+)\s*$", re.M)


def _parse_bullet_block(text: str, heading: str) -> list[str]:
    pattern = re.compile(
        rf"^###\s+{re.escape(heading)}\s*$([\s\S]*?)(?=^###\s+|^##\s+|\Z)",
        re.M,
    )
    match = pattern.search(text)
    if not match:
        return []
    bullets = []
    for line in match.group(1).splitlines():
        line = line.strip()
        if line.startswith("- "):
            bullets.append(line[2:].strip())
    return bullets


def _load_status_ledger(path: Path) -> list[dict]:
    if not path.is_file():
        return []
    text = path.read_text()
    matches = list(_SECTION_RE.finditer(text))
    rows: list[dict] = []
    for index, match in enumerate(matches):
        start = match.start()
        end = matches[index + 1].start() if index + 1 < len(matches) else len(text)
        block = text[start:end]
        conflict_id = match.group(1).strip()
        status_match = _STATUS_RE.search(block)
        inconsistency_match = _INCONSISTENCY_RE.search(block)
        rows.append(
            {
                "id": conflict_id,
                "status": status_match.group(1) if status_match else "open",
                "inconsistency": (
                    inconsistency_match.group(1).strip() if inconsistency_match else ""
                ),
                "trying_to_do": _parse_bullet_block(block, "What it is trying to do"),
                "stops_making_sense": _parse_bullet_block(
                    block, "Where it stops making sense"
                ),
            }
        )
    return rows


def load_tune_conflicts(root: Path) -> list[dict]:
    path = tune_conflicts_path(root)
    legacy = Path(root) / "conflicts.md"
    if not path.is_file() and legacy.is_file():
        path = legacy
    return _load_status_ledger(path)


def load_architecture_audit(root: Path) -> list[dict]:
    return _load_status_ledger(architecture_audit_path(root))


def merge_conflicts(existing: list[dict], detected: list[dict]) -> list[dict]:
    detected_by_id = {row["id"]: row for row in detected}
    merged: list[dict] = []
    seen: set[str] = set()
    for row in existing:
        conflict_id = row["id"]
        seen.add(conflict_id)
        if conflict_id in detected_by_id:
            fresh = dict(detected_by_id[conflict_id])
            fresh["status"] = "open"
            merged.append(fresh)
        else:
            kept = dict(row)
            if kept.get("status") != "solved":
                kept["status"] = "solved"
            merged.append(kept)
    for row in detected:
        if row["id"] in seen:
            continue
        fresh = dict(row)
        fresh["status"] = "open"
        merged.append(fresh)
    return merged


def render_tune_conflicts(conflicts: list[dict]) -> str:
    lines = [
        "# Tune conflicts",
        "",
        "Tuning, pipeline, and strategy disagreements.",
        "Read this file by hand. `close_plan` does not fix these.",
        "Historic entries stay. Set status to `solved` when the disagreement is gone.",
        "",
    ]
    for row in conflicts:
        lines.extend(
            [
                f"## {row['id']}",
                "",
                f"- status: {row.get('status') or 'open'}",
                f"- inconsistency: {row.get('inconsistency') or ''}",
                "",
                "### What it is trying to do",
                "",
            ]
        )
        trying = row.get("trying_to_do") or []
        if trying:
            lines.extend(f"- {item}" for item in trying)
        else:
            lines.append("- (none)")
        lines.extend(["", "### Where it stops making sense", ""])
        stops = row.get("stops_making_sense") or []
        if stops:
            lines.extend(f"- {item}" for item in stops)
        else:
            lines.append("- (none)")
        lines.append("")
    return "\n".join(lines)


def render_architecture_audit(findings: list[dict]) -> str:
    lines = [
        "# Architecture audit",
        "",
        "Architecture contract bugs and fixes.",
        "Historic entries stay. Set status to `solved` when the bug is fixed.",
        "`close_plan` auto-repairs findings that have a repair, then re-scans.",
        "Remaining open findings must be fixed at once, then re-run `close_plan`.",
        "",
    ]
    for row in findings:
        lines.extend(
            [
                f"## {row['id']}",
                "",
                f"- status: {row.get('status') or 'open'}",
                f"- inconsistency: {row.get('inconsistency') or ''}",
                "",
                "### What it is trying to do",
                "",
            ]
        )
        trying = row.get("trying_to_do") or []
        if trying:
            lines.extend(f"- {item}" for item in trying)
        else:
            lines.append("- (none)")
        lines.extend(["", "### Where it stops making sense", ""])
        stops = row.get("stops_making_sense") or []
        if stops:
            lines.extend(f"- {item}" for item in stops)
        else:
            lines.append("- (none)")
        lines.append("")
    return "\n".join(lines)


def write_tune_conflicts(root: Path, conflicts: list[dict]) -> Path | None:
    """Merge tune conflicts. Never delete historic entries."""
    path = tune_conflicts_path(root)
    legacy = Path(root) / "conflicts.md"
    existing = load_tune_conflicts(root)
    merged = merge_conflicts(existing, conflicts)
    if not merged:
        return path if path.is_file() else None
    path.write_text(render_tune_conflicts(merged))
    if legacy.is_file() and legacy.resolve() != path.resolve():
        legacy.unlink()
    return path


def write_architecture_audit(root: Path, findings: list[dict]) -> Path | None:
    """Merge architecture findings. Never delete historic entries.

    Open findings are repaired automatically when a repair exists.
    Remaining open findings must be fixed at once. Solved entries stay as the fix record.
    """
    path = architecture_audit_path(root)
    existing = load_architecture_audit(root)
    merged = merge_conflicts(existing, findings)
    if not merged:
        return path if path.is_file() else None
    path.write_text(render_architecture_audit(merged))
    return path


def _replace_family_best_section(
    text: str,
    family: str,
    *,
    tip_miou: float,
    tip_arm: str,
    floor: float | None,
    rationale: str,
    change: str,
) -> str:
    """Promote best / arm / gain tip inside one family section."""
    pattern = re.compile(
        rf"(^##\s+{re.escape(family)}\s*$)([\s\S]*?)(?=^##\s+|\Z)",
        re.M,
    )
    match = pattern.search(text)
    if not match:
        return text
    header, body = match.group(1), match.group(2)
    body = re.sub(
        r"^- best:\s*.*$",
        f"- best: {tip_miou:.3f}",
        body,
        count=1,
        flags=re.M,
    )
    arm_rel = f"data/development/{FAMILY_SCAN[family]}/grok/tune/{tip_arm}"
    if re.search(r"^- arm:\s*", body, flags=re.M):
        body = re.sub(
            r"^- arm:\s*.*$",
            f"- arm: `{arm_rel}`",
            body,
            count=1,
            flags=re.M,
        )
    else:
        body = body.rstrip() + f"\n- arm: `{arm_rel}`\n"

    parent = floor if floor is not None else tip_miou
    gain_line = (
        f"- {parent:.3f} -> {tip_miou:.3f} | {change} | {rationale} | arm=`{tip_arm}`"
    )
    if "### Gain" in body:
        gain_block = re.compile(
            r"(### Gain\s*\n)([\s\S]*?)(?=\n### |\Z)",
        )
        gmatch = gain_block.search(body)
        if gmatch:
            body = (
                body[: gmatch.start()]
                + gmatch.group(1)
                + "\n"
                + gain_line
                + "\n"
                + body[gmatch.end() :]
            )
    else:
        body = body.rstrip() + f"\n\n### Gain\n\n{gain_line}\n"
    return text[: match.start()] + header + body + text[match.end() :]


def promote_best_from_kept(root: Path) -> list[str]:
    """Safety-net promote: rewrite lagging best sections from kept tips."""
    root = Path(root)
    lags = best_lag_families(root)
    if not lags:
        return []
    path = best_path(root)
    if not path.is_file():
        return []
    text = path.read_text()
    updated: list[str] = []
    for row in lags:
        family = str(row["family"])
        tip_arm = str(row["tip_arm"])
        tip_miou = float(row["tip_miou"])
        scan = FAMILY_SCAN[family]
        tip_row = next(
            (
                item
                for item in load_result_arms(root, scan)
                if item.get("arm") == tip_arm and item.get("kept")
            ),
            None,
        )
        floor = None
        section = re.search(
            rf"^##\s+{re.escape(family)}\s*$([\s\S]*?)(?=^##\s+|\Z)",
            text,
            flags=re.M,
        )
        if section:
            floor_match = re.search(r"^- floor:\s*([0-9.]+)\s*$", section.group(1), re.M)
            if floor_match:
                floor = float(floor_match.group(1))
        parent = tip_row.get("parent_miou") if tip_row else None
        if parent is None:
            parent = floor if floor is not None else tip_miou
        overrides = (tip_row or {}).get("overrides") or {}
        change_parts: list[str] = []
        for file_name, keys in overrides.items():
            if not isinstance(keys, dict):
                change_parts.append(f"{file_name}={keys}")
                continue
            for key, value in keys.items():
                change_parts.append(f"{key}={value}")
        change = "; ".join(change_parts) if change_parts else "kept rise"
        rationale = str((tip_row or {}).get("rationale") or "kept rise").strip()
        text = _replace_family_best_section(
            text,
            family,
            tip_miou=tip_miou,
            tip_arm=tip_arm,
            floor=float(parent) if parent is not None else floor,
            rationale=rationale,
            change=change,
        )
        updated.append(family)
    path.write_text(text)
    return updated


def repair_architecture_findings(root: Path, findings: list[dict]) -> list[str]:
    """Apply automatic repairs. Returns repaired finding ids."""
    root = Path(root)
    repaired: list[str] = []
    ids = {row["id"] for row in findings}
    if "best_lags_kept_tip" in ids:
        # Prefer write_best (full gain/pain). Fall back to a direct promote.
        write_best(root, dry_run=False)
        if best_lag_families(root):
            promote_best_from_kept(root)
        if not best_lag_families(root):
            repaired.append("best_lags_kept_tip")
    return repaired


def close_plan(
    root: Path,
    family: str,
    *,
    dry_run: bool = False,
) -> dict:
    """End an improvement plan.

    1. Save kept experience if there is a rise.
    2. write_best: rewrite gain and pain into best.md.
    3. delete_search_leftovers: remove stage trees not named by experience, gain, or pain.
    4. Merge tune_conflicts.md (historic).
    5. Architecture audit: detect → auto-repair when possible → re-detect → record.
       Remaining open findings must be fixed at once.
    """
    root = Path(root).resolve()
    family = family.strip().lower()
    if family not in FAMILY_SCAN:
        raise ValueError(f"unknown_family:{family}")
    experience = None if dry_run else save_experience_if_rise(root, family)
    best = write_best(root, dry_run=dry_run)
    leftovers = [] if dry_run else delete_search_leftovers(root, family, dry_run=False)
    if dry_run:
        leftovers = delete_search_leftovers(root, family, dry_run=True)
    tune = scan_tune_conflicts(root)
    architecture_open = scan_architecture_audit(root)
    architecture_repaired: list[str] = []
    tune_file = None if dry_run else write_tune_conflicts(root, tune)
    architecture_file = None
    if not dry_run:
        # Record currently open findings, repair what we can, then re-scan.
        architecture_file = write_architecture_audit(root, architecture_open)
        if architecture_open:
            architecture_repaired = repair_architecture_findings(root, architecture_open)
            architecture_open = scan_architecture_audit(root)
            architecture_file = write_architecture_audit(root, architecture_open)
    return {
        "family": family,
        "scan": FAMILY_SCAN[family],
        "experience": str(experience) if experience else None,
        "kept_rises": [row.get("arm") for row in kept_rises(root, family)],
        "best": best,
        "leftovers": leftovers,
        "tune_conflicts": tune,
        "tune_conflicts_path": str(tune_file) if tune_file else None,
        "architecture_audit": architecture_open,
        "architecture_audit_path": str(architecture_file) if architecture_file else None,
        "architecture_repaired": architecture_repaired,
        "architecture_ok": not architecture_open,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="prior_agent.close_plan")
    parser.add_argument("--root", type=Path, default=Path.cwd())
    parser.add_argument("--family", required=True, choices=sorted(FAMILY_SCAN))
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)
    summary = close_plan(args.root, args.family, dry_run=args.dry_run)
    print(json.dumps(summary, indent=2), flush=True)
    if not summary.get("architecture_ok", True):
        print(
            "ARCHITECTURE_AUDIT_OPEN: auto-repair exhausted; "
            "fix every remaining open finding now, then re-run close_plan.",
            flush=True,
        )
        return 2
    return (
        0
        if summary["best"]["returncode"] == 0
        else summary["best"]["returncode"]
    )


if __name__ == "__main__":
    raise SystemExit(main())
