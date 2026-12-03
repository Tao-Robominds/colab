from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Callable

from prior_agent.runner import model_slug


ChatFn = Callable[[list[dict[str, str]]], str]

PROSE_KEYS = (
    "mechanism",
    "observable_signature",
    "intervention",
    "applicability",
    "predicted_response",
    "falsifier",
)

PROSE_LABELS = {
    "mechanism": "Mechanism",
    "observable_signature": "Observable signature",
    "intervention": "Intervention",
    "applicability": "Applicability",
    "predicted_response": "Predicted response",
    "falsifier": "Falsifier",
}

EXPERIENCE_ALIASES = {
    "gpt-5.6-sol": "gpt",
    "gemini-3.5-flash": "gemini",
}


def experience_stem(model_id: str) -> str:
    text = (model_id or "model").strip()
    if text in EXPERIENCE_ALIASES:
        return EXPERIENCE_ALIASES[text]
    slug = model_slug(text)
    if slug in EXPERIENCE_ALIASES:
        return EXPERIENCE_ALIASES[slug]
    return slug


def experience_dir(root: Path) -> Path:
    return Path(root) / "dikw/wisdom/experience"


def experience_path(root: Path, model_id: str) -> Path:
    return experience_dir(root) / f"staggered_tune_experience_{experience_stem(model_id)}.md"


def experience_archive_path(root: Path, name: str) -> Path:
    return experience_dir(root) / f"staggered_tune_experience_{name}.md"


def distilled_experience_path(root: Path) -> Path:
    return Path(root) / "dikw/wisdom/staggered_tune_experience.md"


def load_all_experience_pages(root: Path) -> str:
    path = distilled_experience_path(root)
    if not path.is_file():
        return ""
    return path.read_text().strip()


def _evidence_block(diff: dict) -> str:
    first = diff.get("first_changed_stage")
    lines = [f"First changed stage: {first}."]
    stages = diff.get("stages") or {}
    if first is not None:
        stage = stages.get(str(first)) or {}
        files = stage.get("files") or {}
        for name, report in files.items():
            if report.get("match"):
                continue
            lines.append(f"File `{name}` differs from the parent.")
            if "changed_rows" in report:
                lines.append(f"Changed rows: {report['changed_rows']}.")
            if "label_transitions" in report:
                top = ", ".join(
                    f"{key} {count}" for key, count in list(report["label_transitions"].items())[:8]
                )
                lines.append(f"Label transitions: {top}.")
            if "changed_pred_rings" in report:
                rings = ", ".join(
                    f"ring {ring}={count}" for ring, count in report["changed_pred_rings"].items()
                )
                lines.append(f"Changed rings: {rings}.")
            for key in ("changed_r", "changed_theta", "changed_intensity"):
                if key in report and report[key].get("count"):
                    summary = report[key]
                    lines.append(
                        f"{key[8:]} on changed points: p50={summary.get('p50')}, "
                        f"p10={summary.get('p10')}, p90={summary.get('p90')}."
                    )
            if "parent_rows" in report and "child_rows" in report and not report.get("aligned"):
                lines.append(
                    f"Unaligned clouds: parent {report['parent_rows']} rows, "
                    f"child {report['child_rows']} rows."
                )
    return " ".join(lines)


def measured_section(entry: dict, diff: dict) -> str:
    name = entry["name"]
    config = entry.get("overrides") or {}
    parent = entry.get("source_arm")
    quality = entry.get("quality") or {}
    lines = [
        f"### {name}",
        "",
        f"Measurements: {_evidence_block(diff)}",
        "",
        f"Configuration: overrides `{json.dumps(config, sort_keys=True)}`."
        + (f" Source arm `{parent}`." if parent else " No source arm."),
        "",
    ]
    if quality:
        lines.append(
            "Quality measurement: "
            + json.dumps(quality, sort_keys=True)
            + "."
        )
        lines.append("")
    return "\n".join(lines)


def _extract_numbers(text: str) -> set[str]:
    return set(re.findall(r"-?\d+(?:\.\d+)?", text))


def _record_numbers(diff: dict, entry: dict) -> set[str]:
    blob = json.dumps({"diff": diff, "entry": entry}, sort_keys=True)
    return _extract_numbers(blob)


def _parse_prose_fields(text: str) -> dict[str, str]:
    fields = {}
    current = None
    chunks: list[str] = []
    aliases = {
        "mechanism": "mechanism",
        "observable signature": "observable_signature",
        "intervention": "intervention",
        "applicability": "applicability",
        "predicted response": "predicted_response",
        "falsifier": "falsifier",
    }
    for line in text.splitlines():
        stripped = line.strip()
        lower = stripped.lower()
        matched = None
        for label, key in aliases.items():
            if lower.startswith(label + ":"):
                matched = key
                break
        if matched:
            if current is not None:
                fields[current] = " ".join(chunks).strip()
            current = matched
            chunks = [stripped.split(":", 1)[1].strip()]
        elif current is not None and stripped:
            chunks.append(stripped)
    if current is not None:
        fields[current] = " ".join(chunks).strip()
    return fields


def _fallback_prose(entry: dict, diff: dict) -> dict[str, str]:
    return {
        "mechanism": entry.get("rationale") or "Recorded arm.",
        "observable_signature": _evidence_block(diff),
        "intervention": f"overrides `{json.dumps(entry.get('overrides') or {}, sort_keys=True)}`.",
        "applicability": "Kept arm on this scan.",
        "predicted_response": entry.get("rationale") or "",
        "falsifier": entry.get("stop_note") or "Signature stays after the intervention.",
    }


def prose_from_model(
    chat: ChatFn,
    measured: str,
    diff: dict,
    entry: dict,
    experience_text: str = "",
) -> dict[str, str]:
    prior = experience_text.strip()
    prior_block = f"Loaded experience pages:\n{prior}\n\n" if prior else ""
    prompt = (
        "Write Mechanism, Observable signature, Intervention, Applicability, "
        "Predicted response, and Falsifier for this kept arm.\n"
        "Match the loaded experience pages' sections. "
        "Use only numbers that appear in the measured record, including mean IoU "
        "and class IoUs when present.\n"
        "Reply with exactly six plain labeled lines, each starting with one of:\n"
        "Mechanism: / Observable signature: / Intervention: / Applicability: / "
        "Predicted response: / Falsifier:\n\n"
        f"{prior_block}"
        f"{measured}\n"
        f"Diff JSON:\n{json.dumps(diff, indent=2)}\n"
    )
    allowed = _record_numbers(diff, entry)
    for _ in range(3):
        raw = chat([{"role": "user", "content": prompt}])
        fields = _parse_prose_fields(raw)
        if set(fields) >= set(PROSE_KEYS):
            body = " ".join(fields.values())
            cited = _extract_numbers(body)
            if cited <= allowed:
                return fields
            prompt = (
                "Your previous reply cited a number that is not in the record. "
                "Rewrite with the six labeled lines only, using numbers from the record.\n\n"
                f"{prior_block}"
                f"{measured}\nDiff JSON:\n{json.dumps(diff, indent=2)}\n"
            )
        else:
            prompt = (
                "Your previous reply was missing labeled lines. "
                "Rewrite with exactly these six labels, each on its own line: "
                "Mechanism, Observable signature, Intervention, Applicability, "
                "Predicted response, Falsifier.\n\n"
                f"{prior_block}"
                f"{measured}\nDiff JSON:\n{json.dumps(diff, indent=2)}\n"
            )
    return _fallback_prose(entry, diff)


def render_experience_page(
    root: Path,
    model_id: str,
    tunnel_id: str,
    history: list[dict],
    chat: ChatFn | None = None,
) -> Path:
    tune_root = root / "data/development" / tunnel_id / model_slug(model_id) / "tune"
    experience_text = load_all_experience_pages(root)
    sections = [
        f"# Staggered tune experience ({model_id})",
        "",
        f"Model: `{model_id}`.",
        f"Scan: `data/scans/{tunnel_id}.txt`.",
        f"Arms: `data/development/{tunnel_id}/{model_slug(model_id)}/tune`.",
        "",
        "Other model experience pages were not modified.",
        "",
    ]
    for entry in history:
        if entry.get("action") == "stop":
            continue
        if "mIoU" not in entry:
            continue
        if not entry.get("kept"):
            continue
        diff_path = tune_root / f"{entry['name']}_diff.json"
        if diff_path.is_file():
            diff = json.loads(diff_path.read_text())
        else:
            diff = {
                "first_changed_stage": None,
                "stages": {},
                "parent": entry.get("source_arm"),
                "child": entry["name"],
            }
        measured = measured_section(entry, diff)
        if chat is None:
            prose = _fallback_prose(entry, diff)
        else:
            prose = prose_from_model(
                chat, measured, diff, entry, experience_text=experience_text
            )
        sections.append(f"## {entry['name']}")
        sections.append("")
        quality = entry.get("quality")
        if quality:
            sections.append(f"Quality measurement: {json.dumps(quality, sort_keys=True)}.")
            sections.append("")
        for key in PROSE_KEYS:
            sections.append(f"{PROSE_LABELS[key]}: {prose.get(key, '')}")
            sections.append("")
    out = experience_path(root, model_id)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(sections).rstrip() + "\n")
    return out
