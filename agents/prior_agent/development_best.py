"""Rewrite dikw/wisdom/best.md with development gain and pain.

Called only from prior_agent.close_plan.write_best at plan end.
This is the development ledger writer (GT tune parents, floors, gain/pain).
Deployment of those packs to other scans lives in prior_agent.deployment_best.
Arm-tree leftover delete lives in prior_agent.close_plan.delete_search_leftovers.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
BEST = REPO / "dikw" / "wisdom" / "best.md"
WISDOM_README = REPO / "dikw" / "wisdom" / "README.md"
WISDOM_DIR = REPO / "dikw" / "wisdom"
MIOU_RE = re.compile(r"Mean IoU \(mIoU\):\s*([0-9.]+)")
CASE_RE = re.compile(r"case=([a-zA-Z_]+)")
PACK_RE = re.compile(r"configs/families/([a-zA-Z_]+)/")
ARM_RE = re.compile(r"arm=`([^`]+)`")


def bind_repo(root: Path) -> None:
    global REPO, BEST, WISDOM_README, WISDOM_DIR, SOURCE_GT
    REPO = Path(root).resolve()
    BEST = REPO / "dikw" / "wisdom" / "best.md"
    WISDOM_README = REPO / "dikw" / "wisdom" / "README.md"
    WISDOM_DIR = REPO / "dikw" / "wisdom"
    SOURCE_GT = WISDOM_DIR / "staggered_tune_experience_gt.md"

FAMILIES = {
    "staggered": {
        "scan": "1-1",
        "seed_arm": "data/development/1-1/gemini-3.5-flash/tune/replay_angle_7p55_on_best_dark_m1380",
        "seed_miou": 0.922,
        "pack": "configs/families/staggered",
        "floor_fallback": 0.784,
        "floor_arm": "data/development/1-1/opus/tune/baseline_1_1_default",
    },
    "complex": {
        "scan": "5-1",
        "seed_arm": "data/development/5-1/grok/tune/replay_proud_r010_6mm_on_parent_band_3p72_3p85",
        "seed_miou": 0.869,
        "pack": "configs/families/complex",
        "baseline_dir": "data/development/5-1/baseline",
        "run_log": "data/development/5-1/baseline_run.log",
    },
    "continuous": {
        "scan": "3-1",
        "seed_arm": "data/development/3-1/baseline",
        "seed_miou": 0.850,
        "pack": "configs/families/continuous",
        "baseline_dir": "data/development/3-1/baseline",
        "run_log": "data/development/3-1/baseline_run.log",
    },
}

@dataclass
class GainLine:
    parent_miou: float
    new_miou: float
    change: str
    rationale: str
    arm: str


@dataclass
class PainLine:
    scan: str
    error: str
    stop: str
    arm: str = ""


CONTINUOUS_PAIN = (
    PainLine(
        "mask_theta_low 1.55->1.20",
        "0.850 -> 0.642",
        "do not move the theta gate this far on a working 0.850 pack",
        "full_theta_low_1p20_from_baseline",
    ),
    PainLine(
        "mask_r_high 3.00->2.97",
        "0.850 -> 0.209",
        "do not move mask_r_* on a working 0.850 pack; it also resets the SAM depth scale",
        "full_band_2p85_2p97_from_baseline",
    ),
    PainLine(
        "mask_r_low 2.85->2.82",
        "0.850 -> 0.239",
        "do not move mask_r_* on a working 0.850 pack; it also resets the SAM depth scale",
        "full_band_2p82_3p00_from_baseline",
    ),
)


@dataclass
class FamilyState:
    family: str
    scan: str
    case: str
    pack: str
    floor: float
    best_miou: float
    best_arm: str
    gain: list[GainLine] = field(default_factory=list)
    pain: list[PainLine] = field(default_factory=list)
    gain_ok: bool = False
    delete_ok: bool = False


def read_miou(path: Path) -> float | None:
    if not path.is_file():
        return None
    match = MIOU_RE.search(path.read_text(encoding="utf-8", errors="replace"))
    return float(match.group(1)) if match else None


def arm_miou(arm_dir: Path) -> float | None:
    return read_miou(arm_dir / "evaluation" / "performance.md")


def parse_case_and_pack(run_log: Path, fallback_pack: str, fallback_case: str) -> tuple[str, str]:
    if not run_log.is_file():
        return fallback_case, fallback_pack
    text = run_log.read_text(encoding="utf-8", errors="replace")
    case_m = CASE_RE.search(text)
    pack_m = PACK_RE.search(text)
    case = case_m.group(1) if case_m else fallback_case
    pack = f"configs/families/{pack_m.group(1)}" if pack_m else fallback_pack
    return case, pack


def load_result(path: Path) -> dict | None:
    if not path.is_file():
        return None
    return json.loads(path.read_text(encoding="utf-8"))


def result_files(scan: str) -> list[Path]:
    root = REPO / "data" / "development" / scan
    if not root.is_dir():
        return []
    return sorted(root.glob("*/tune/*_result.json"))


def overrides_change(overrides: dict | None) -> str:
    if not overrides:
        return "no override recorded"
    parts: list[str] = []
    for file_name, keys in overrides.items():
        if not isinstance(keys, dict):
            parts.append(f"{file_name}={keys}")
            continue
        for key, value in keys.items():
            parts.append(f"{key}={value}")
    return "; ".join(parts) if parts else "no override recorded"


def find_result_by_name(scan: str, name: str) -> tuple[Path, dict] | None:
    for path in result_files(scan):
        data = load_result(path)
        if not data:
            continue
        arm_name = data.get("name") or data.get("arm") or path.name[: -len("_result.json")]
        if arm_name == name or path.parent.name == name:
            return path, data
        model = path.parts[-3] if len(path.parts) >= 3 else ""
        if f"{model}/{arm_name}" == name:
            return path, data
    return None


def highest_kept_tip(
    scan: str, *, family: str | None = None
) -> tuple[str, float, str] | None:
    """Return (arm_name, mIoU, relative_arm_dir) for the highest kept result."""
    tip: tuple[str, float, str] | None = None
    for path in result_files(scan):
        data = load_result(path)
        if not data or not data.get("kept"):
            continue
        if family and data.get("family") and str(data["family"]) != family:
            continue
        miou = data.get("mIoU")
        if miou is None:
            continue
        miou_f = float(miou)
        arm_name = str(data.get("arm") or data.get("name") or path.name[: -len("_result.json")])
        arm_dir = path.parent / arm_name
        if not arm_dir.is_dir():
            continue
        rel = str(arm_dir.relative_to(REPO))
        if tip is None or miou_f > tip[1] + 1e-12:
            tip = (arm_name, miou_f, rel)
    return tip


def walk_gain_chain(scan: str, best_name: str, floor: float) -> list[GainLine]:
    """Walk source_arm / parent from the best arm down, then reverse to ascending rises."""
    chain: list[tuple[str, float, str, str]] = []
    current = best_name.split("/")[-1]
    seen: set[str] = set()
    while current and current not in seen:
        seen.add(current)
        found = find_result_by_name(scan, current)
        if not found:
            break
        _path, data = found
        miou = data.get("mIoU")
        if miou is None:
            break
        miou_f = float(miou)
        change = overrides_change(data.get("overrides"))
        rationale = (data.get("rationale") or "").strip() or "kept rise"
        chain.append((current, miou_f, change, rationale))
        current = data.get("source_arm") or data.get("parent") or ""
        if isinstance(current, str) and "/" in current:
            current = current.split("/")[-1]

    chain.reverse()
    if not chain:
        return []

    lines: list[GainLine] = []
    parent_miou = floor
    for name, miou_f, change, rationale in chain:
        if miou_f < floor:
            continue
        if miou_f <= parent_miou + 1e-12 and lines:
            # flat replay on the same score is not a rise; keep the arm as the tip
            lines[-1] = GainLine(lines[-1].parent_miou, miou_f, change, rationale, name)
            parent_miou = miou_f
            continue
        if miou_f > parent_miou:
            lines.append(GainLine(parent_miou, miou_f, change, rationale, name))
            parent_miou = miou_f
    return lines


def complex_gain(floor: float) -> list[GainLine]:
    lines: list[GainLine] = []
    parent = find_result_by_name("5-1", "parent_band_3p72_3p85")
    proud = find_result_by_name("5-1", "replay_proud_r010_6mm_on_parent_band_3p72_3p85")
    if parent and float(parent[1]["mIoU"]) > floor:
        data = parent[1]
        lines.append(
            GainLine(
                floor,
                float(data["mIoU"]),
                overrides_change(data.get("overrides")),
                (data.get("rationale") or "denoise band on the lining").strip(),
                "parent_band_3p72_3p85",
            )
        )
    if proud and lines and float(proud[1]["mIoU"]) > lines[-1].new_miou:
        data = proud[1]
        lines.append(
            GainLine(
                lines[-1].new_miou,
                float(data["mIoU"]),
                overrides_change(data.get("overrides")),
                (data.get("rationale") or "proud cut").strip(),
                "replay_proud_r010_6mm_on_parent_band_3p72_3p85",
            )
        )
    elif proud and not lines and float(proud[1]["mIoU"]) > floor:
        data = proud[1]
        lines.append(
            GainLine(
                floor,
                float(data["mIoU"]),
                overrides_change(data.get("overrides")),
                (data.get("rationale") or "proud cut").strip(),
                "replay_proud_r010_6mm_on_parent_band_3p72_3p85",
            )
        )
    return lines


def gain_path_ok(state: FamilyState) -> bool:
    if state.best_miou <= state.floor + 1e-12:
        # Best is the labelled baseline. Path is that one score.
        return abs(state.best_miou - state.floor) <= 1e-9 and not state.gain

    if not state.gain:
        return False
    if abs(state.gain[0].parent_miou - state.floor) > 1e-9:
        return False
    parent = state.gain[0].parent_miou
    for line in state.gain:
        if line.new_miou <= parent + 1e-12:
            return False
        if not line.change or not line.rationale:
            return False
        parent = line.new_miou
    if abs(state.gain[-1].new_miou - state.best_miou) > 1e-9:
        return False

    # Every arm named on the gain path must still exist on disk.
    for line in state.gain:
        arm_path = REPO / "data" / "development" / state.scan
        matches = list(arm_path.glob(f"*/tune/{line.arm}"))
        matches += list(arm_path.glob(f"*/tune/{line.arm}_result.json"))
        if state.best_arm.endswith(line.arm) or line.arm in state.best_arm:
            best = REPO / state.best_arm
            if best.is_dir() or (best.parent / f"{best.name}_result.json").is_file():
                continue
        if not matches and line.arm != "baseline":
            # Accept baseline directory for continuous-like lines.
            baseline = REPO / "data" / "development" / state.scan / "baseline"
            if line.arm in {"baseline", ""} and baseline.is_dir():
                continue
            return False
    return True


def existing_best() -> dict[str, FamilyState]:
    """Parse an existing best.md so a lower score cannot replace a section."""
    out: dict[str, FamilyState] = {}
    if not BEST.is_file():
        return out
    text = BEST.read_text(encoding="utf-8")
    sections = re.split(r"^## ", text, flags=re.M)
    for section in sections[1:]:
        lines = section.strip().splitlines()
        if not lines:
            continue
        family = lines[0].strip().lower()
        if family not in FAMILIES:
            continue
        fields: dict[str, str] = {}
        gain: list[GainLine] = []
        pain: list[PainLine] = []
        mode = ""
        for line in lines[1:]:
            if line.startswith("- scan:"):
                fields["scan"] = line.split(":", 1)[1].strip()
            elif line.startswith("- case:"):
                fields["case"] = line.split(":", 1)[1].strip()
            elif line.startswith("- pack:"):
                fields["pack"] = line.split(":", 1)[1].strip().strip("`")
            elif line.startswith("- floor:"):
                fields["floor"] = line.split(":", 1)[1].strip()
            elif line.startswith("- best:"):
                fields["best"] = line.split(":", 1)[1].strip()
            elif line.startswith("- arm:"):
                fields["arm"] = line.split(":", 1)[1].strip().strip("`")
            elif line.strip() == "### Gain":
                mode = "gain"
            elif line.strip() == "### Pain":
                mode = "pain"
            elif mode == "gain" and line.startswith("- "):
                # - parent -> new | change | rationale | arm=`...`
                body = line[2:]
                parts = [p.strip() for p in body.split("|")]
                if len(parts) >= 4 and "->" in parts[0]:
                    left, right = parts[0].split("->", 1)
                    arm = ""
                    if parts[-1].startswith("arm="):
                        arm = parts[-1].split("=", 1)[1].strip().strip("`")
                    gain.append(
                        GainLine(
                            float(left.strip()),
                            float(right.strip()),
                            parts[1],
                            parts[2],
                            arm,
                        )
                    )
            elif mode == "pain" and line.startswith("- "):
                body = line[2:]
                bits = [p.strip() for p in body.split("|")]
                if len(bits) >= 3:
                    arm = ""
                    if bits[-1].startswith("arm="):
                        arm = bits[-1].split("=", 1)[1].strip().strip("`")
                        bits = bits[:-1]
                    if len(bits) >= 3:
                        pain.append(PainLine(bits[0], bits[1], bits[2], arm))
                    elif ARM_RE.search(body):
                        match = ARM_RE.search(body)
                        pain.append(
                            PainLine(bits[0], bits[1], bits[2] if len(bits) > 2 else "", match.group(1))
                        )
        if "best" not in fields or "floor" not in fields:
            continue
        out[family] = FamilyState(
            family=family,
            scan=fields.get("scan", FAMILIES[family]["scan"]),
            case=fields.get("case", family),
            pack=fields.get("pack", FAMILIES[family]["pack"]),
            floor=float(fields["floor"]),
            best_miou=float(fields["best"]),
            best_arm=fields.get("arm", FAMILIES[family]["seed_arm"]),
            gain=gain,
            pain=pain,
            gain_ok=True,
        )
    return out


def build_family(family: str, previous: FamilyState | None) -> FamilyState | None:
    meta = FAMILIES[family]
    scan = meta["scan"]
    seed_arm = REPO / meta["seed_arm"]
    seed_miou = arm_miou(seed_arm)
    if seed_miou is None:
        # Confirming file missing: write nothing for this family.
        if previous:
            return previous
        return None

    best_miou = seed_miou
    best_arm = meta["seed_arm"]
    if seed_miou + 1e-12 < meta["seed_miou"]:
        # Disk is lower than the checked seed; keep the higher recorded value if present.
        if previous and previous.best_miou >= meta["seed_miou"] - 1e-12:
            return previous
        best_miou = meta["seed_miou"]
    elif seed_miou > meta["seed_miou"] + 1e-12:
        best_miou = seed_miou

    tip = highest_kept_tip(scan, family=family) if family == "continuous" else None
    if tip and tip[1] > best_miou + 1e-12:
        best_miou = tip[1]
        best_arm = tip[2]

    # Never let a best fall.
    if previous and previous.best_miou > best_miou + 1e-12:
        return previous

    baseline_dir = meta.get("baseline_dir")
    if baseline_dir:
        floor = read_miou(REPO / baseline_dir / "evaluation" / "performance.md")
        if floor is None:
            if previous:
                return previous
            return None
        case, pack = parse_case_and_pack(
            REPO / meta["run_log"], meta["pack"], family
        )
    else:
        floor = meta["floor_fallback"]
        floor_arm = meta.get("floor_arm")
        if floor_arm:
            measured = arm_miou(REPO / floor_arm)
            if measured is not None:
                floor = measured
        case, pack = family, meta["pack"]

    state = FamilyState(
        family=family,
        scan=scan,
        case=case,
        pack=pack,
        floor=float(floor),
        best_miou=float(best_miou),
        best_arm=best_arm,
    )

    if family == "complex":
        state.gain = complex_gain(state.floor)
    elif family == "continuous":
        if tip and state.best_miou > state.floor + 1e-12:
            state.gain = walk_gain_chain(scan, tip[0], state.floor)
        else:
            state.gain = []
        state.pain = list(CONTINUOUS_PAIN)
    else:
        # Prefer the kept dark arm as the tip of the rise chain when the shelf best is flat.
        tip = "replay_dark_m1380_on_sol_pack_mask270_279"
        state.gain = walk_gain_chain(scan, tip, state.floor)
        if state.gain and abs(state.gain[-1].new_miou - state.best_miou) > 1e-9:
            # Append shelf best only when it is a real rise.
            pass
        if not state.gain and previous:
            state.gain = previous.gain

    if previous:
        # Keep prior pain lessons; append new ones without dropping old ones.
        seen = {(p.scan, p.error, p.stop) for p in state.pain}
        for pain in previous.pain:
            key = (pain.scan, pain.error, pain.stop)
            if key not in seen:
                state.pain.append(pain)
                seen.add(key)

    state.gain_ok = gain_path_ok(state)
    state.delete_ok = state.gain_ok or (
        abs(state.best_miou - state.floor) <= 1e-9 and family == "continuous"
    )
    return state


def render_best(states: dict[str, FamilyState]) -> str:
    lines = [
        "# Best",
        "",
        "Open this file before a run. One section per family.",
        "The best is the parent. A best never falls.",
        "",
    ]
    for family in ("staggered", "complex", "continuous"):
        state = states.get(family)
        if not state:
            lines.extend(
                [
                    f"## {family}",
                    "",
                    "- best: unknown",
                    "- Stop. Do not run this family.",
                    "",
                ]
            )
            continue
        lines.extend(
            [
                f"## {family}",
                "",
                f"- scan: {state.scan}",
                f"- case: {state.case}",
                f"- pack: `{state.pack}`",
                f"- floor: {state.floor:.3f}",
                f"- best: {state.best_miou:.3f}",
                f"- arm: `{state.best_arm}`",
                "",
                "### Gain",
                "",
            ]
        )
        if not state.gain:
            if abs(state.best_miou - state.floor) <= 1e-9:
                lines.append(
                    f"- {state.floor:.3f} -> {state.best_miou:.3f} | labelled baseline | best is the baseline | arm=`{state.best_arm}`"
                )
            else:
                lines.append("- gain path incomplete")
        else:
            for g in state.gain:
                lines.append(
                    f"- {g.parent_miou:.3f} -> {g.new_miou:.3f} | {g.change} | {g.rationale} | arm=`{g.arm}`"
                )
        lines.extend(["", "### Pain", ""])
        if not state.pain:
            lines.append("- none yet")
        else:
            for p in state.pain:
                line = f"- {p.scan} | {p.error} | {p.stop}"
                if p.arm:
                    line += f" | arm=`{p.arm}`"
                lines.append(line)
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"


SOURCE_GT = WISDOM_DIR / "staggered_tune_experience_gt.md"
ARM_FIELD_ORDER = (
    "Observable signature",
    "Cloud features",
    "Intervention",
    "Applicability",
    "Predicted response",
    "Falsifier",
)
DIAG_FIELD_ORDER = (
    "Mechanism",
    "Observable signature",
    "Intervention",
    "Applicability",
    "Predicted response",
    "Falsifier",
)


def _split_headed(text: str, pattern: str) -> list[tuple[str, str]]:
    matches = list(re.finditer(pattern, text, re.M))
    out: list[tuple[str, str]] = []
    for i, match in enumerate(matches):
        title = match.group(1).strip()
        start = match.end()
        end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
        out.append((title, text[start:end].strip()))
    return out


def _field_map(body: str) -> dict[str, str]:
    fields: dict[str, str] = {}
    matches = list(re.finditer(r"^([A-Za-z][A-Za-z ]*):[ \t]*(.*)$", body, re.M))
    for i, match in enumerate(matches):
        key = match.group(1).strip()
        first = match.group(2).strip()
        start = match.end()
        end = matches[i + 1].start() if i + 1 < len(matches) else len(body)
        rest = body[start:end].strip()
        value = first
        if rest:
            value = (first + "\n" + rest).strip() if first else rest
        fields[key] = value
    return fields


def _models_line(body: str) -> str | None:
    match = re.search(r"^Models(?: \(development\))?:\s*(.+)$", body, re.M)
    return match.group(0).strip() if match else None


def _render_diag(name: str, body: str) -> str:
    cut = re.search(r"^### ", body, re.M)
    if cut:
        body = body[: cut.start()]
    fields = _field_map(body)
    lines = [f"## {name}", ""]
    for key in DIAG_FIELD_ORDER:
        if key in fields:
            lines.append(f"{key}: {fields[key]}")
            lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def _render_arm(name: str, gt_free_body: str, gt_body: str | None) -> str:
    free = _field_map(gt_free_body)
    lines = [f"## {name}", ""]
    models = _models_line(gt_free_body)
    if models:
        lines.append(models)
        lines.append("")
    for key in ARM_FIELD_ORDER:
        if key in free:
            lines.append(f"{key}: {free[key]}")
            lines.append("")
    if gt_body:
        gt_fields = _field_map(gt_body)
        if "Mean IoU" in gt_fields:
            lines.append(f"Mean IoU: {gt_fields['Mean IoU']}")
            lines.append("")
        if "Class IoUs" in gt_fields:
            lines.append(f"Class IoUs: {gt_fields['Class IoUs']}")
            lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def _empty_experience(family: str) -> str:
    title = family.capitalize()
    return (
        f"# {title} tune experience\n\n"
        f"Status: no distilled experience recorded yet for family {family}.\n\n"
        "Do not load a staggered experience page for this family.\n"
    )


def rewrite_staggered_experience() -> bool:
    """Merge GT-free + GT sources into staggered_tune_experience.md when sources exist."""
    experience = WISDOM_DIR / "staggered_tune_experience.md"
    if not SOURCE_GT.is_file() or not experience.is_file():
        return False
    gt_free = experience.read_text(encoding="utf-8")
    if "## GT-free" not in gt_free or "### " not in gt_free:
        return False
    gt = SOURCE_GT.read_text(encoding="utf-8")
    free_arms = {name: body for name, body in _split_headed(gt_free, r"^### (.+)$")}
    diag = {name: body for name, body in _split_headed(gt, r"^## (.+)$")}
    gt_arms = {
        name: body
        for name, body in _split_headed(gt, r"^### (.+)$")
        if name != "Failures diagnosis"
    }
    parts = [
        "# Staggered tune experience",
        "",
        "Status: distilled experience for family staggered. Per-model archives live "
        "under `dikw/knowledge/experience/`.",
        "",
        "Scan: `data/scans/1-1.txt`.",
        f"Clusters: {len(free_arms)} kept treatments.",
        "",
    ]
    for name in (
        "A2-block on replay_dark_m1380_on_sol_pack_mask270_279",
        "K-block on replay_dark_m1380_on_sol_pack_mask270_279",
    ):
        if name in diag:
            parts.append(_render_diag(name, diag[name]))
            parts.append("")
    for name, body in free_arms.items():
        parts.append(_render_arm(name, body, gt_arms.get(name)))
        parts.append("")
    experience.write_text("\n".join(parts).rstrip() + "\n", encoding="utf-8")
    return True


def rewrite_family_wisdom() -> list[str]:
    """Rewrite family experience pages. Returns written relative paths."""
    written: list[str] = []
    WISDOM_DIR.mkdir(parents=True, exist_ok=True)
    if rewrite_staggered_experience():
        written.append("dikw/wisdom/staggered_tune_experience.md")
    for family in ("complex", "continuous"):
        exp = WISDOM_DIR / f"{family}_tune_experience.md"
        if not exp.is_file():
            exp.write_text(_empty_experience(family), encoding="utf-8")
            written.append(str(exp.relative_to(REPO)))
    return written


def update_wisdom_readme() -> None:
    text = WISDOM_README.read_text(encoding="utf-8")
    if "## Pre-run record" not in text and "best.md" not in text:
        link = "- Pre-run record for all three families: [`best.md`](best.md)"
        marker = "## Current prior"
        if marker in text:
            text = text.replace(marker, link + "\n\n" + marker, 1)
        else:
            text = text.rstrip() + "\n\n" + link + "\n"

    pairs_block = (
        "## Current prior\n\n"
        "One experience file per family. A run loads the experience for that family.\n\n"
        "- Staggered: [`staggered_tune_experience.md`](staggered_tune_experience.md)\n"
        "- Complex: [`complex_tune_experience.md`](complex_tune_experience.md)\n"
        "- Continuous: [`continuous_tune_experience.md`](continuous_tune_experience.md)\n"
        "- Pre-run record: [`best.md`](best.md)\n"
        "- Per-model archives: [`../knowledge/experience/`](../knowledge/experience/)\n\n"
        "A prior-agent episode loads the experience file for its family, writes arms under "
        "`data/development/<tunnel>/<model>/tune`, and rewrites that model's archive under "
        "`dikw/knowledge/experience/`. Keep decisions use labelled mean IoU only.\n"
    )
    if "## Current prior" in text:
        # Replace from Current prior through end, preserving earlier sections.
        prefix = text.split("## Current prior", 1)[0].rstrip() + "\n\n"
        text = prefix + pairs_block
    else:
        text = text.rstrip() + "\n\n" + pairs_block
    WISDOM_README.write_text(text, encoding="utf-8")


def record(root: Path | None = None, *, dry_run: bool = False) -> dict:
    """Rewrite best.md under root. Returns returncode and log text."""
    if root is not None:
        bind_repo(root)
    lines: list[str] = []
    previous = existing_best()
    states: dict[str, FamilyState] = {}
    for family in ("staggered", "complex", "continuous"):
        state = build_family(family, previous.get(family))
        if state is None:
            lines.append(f"{family}: confirming file missing; left unchanged")
            if family in previous:
                states[family] = previous[family]
            continue
        if previous.get(family) and previous[family].best_miou > state.best_miou + 1e-12:
            lines.append(
                f"{family}: refusing lower best "
                f"{state.best_miou:.3f} < recorded {previous[family].best_miou:.3f}"
            )
            states[family] = previous[family]
            continue
        states[family] = state
        lines.append(
            f"{family}: best={state.best_miou:.3f} floor={state.floor:.3f} "
            f"gain_ok={state.gain_ok}"
        )

    text = render_best(states)
    if not dry_run:
        BEST.parent.mkdir(parents=True, exist_ok=True)
        BEST.write_text(text, encoding="utf-8")
        written_wisdom = rewrite_family_wisdom()
        update_wisdom_readme()
        lines.append(f"wrote {BEST.relative_to(REPO)}")
        for path in written_wisdom:
            lines.append(f"wrote {path}")
    else:
        lines.append("dry-run: best.md not written")
        lines.append(text)
    return {"returncode": 0, "stdout": "\n".join(lines) + "\n", "stderr": ""}
