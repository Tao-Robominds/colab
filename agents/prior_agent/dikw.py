from __future__ import annotations

import json
from pathlib import Path


CLASS_ORDER = (
    "Background",
    "K-block",
    "B1-block",
    "A1-block",
    "A2-block",
    "A3-block",
    "B2-block",
)


def _load_tune_arms(development_case: Path) -> list[dict]:
    rows: list[dict] = []
    if not development_case.is_dir():
        return rows
    for model_dir in sorted(p for p in development_case.iterdir() if p.is_dir()):
        tune_root = model_dir / "tune"
        if not tune_root.is_dir():
            continue
        for path in sorted(tune_root.glob("*_result.json")):
            entry = json.loads(path.read_text())
            name = entry.get("name") or path.name[: -len("_result.json")]
            miou = entry.get("mIoU")
            if miou is None:
                continue
            classes = entry.get("classes") or {}
            rows.append(
                {
                    "model": model_dir.name,
                    "name": name,
                    "mIoU": float(miou),
                    "spill": entry.get("spill"),
                    "kept": entry.get("kept"),
                    "action": entry.get("action"),
                    "parent": entry.get("source_arm") or entry.get("source_stack"),
                    "overrides": entry.get("overrides") or {},
                    "classes": {key: float(classes[key]) for key in CLASS_ORDER if key in classes},
                }
            )
    rows.sort(key=lambda row: (-row["mIoU"], row["model"], row["name"]))
    return rows


def _fmt(value: float | None, digits: int = 3) -> str:
    if value is None:
        return ""
    return f"{value:.{digits}f}"


def _data_page(tunnel_id: str, rows: list[dict]) -> str:
    if not rows:
        return (
            f"# {tunnel_id} tune measurements\n\n"
            f"Scan `data/scans/{tunnel_id}.txt`. No scored arms.\n"
        )
    best = rows[0]
    lines = [
        f"# {tunnel_id} tune measurements",
        "",
        f"Best mean IoU so far: **{_fmt(best['mIoU'])}** on `{best['model']}/{best['name']}`.",
        "",
        f"Scan `data/scans/{tunnel_id}.txt`. Family `staggered`.",
        "Each row is one scored arm from `data/development/"
        f"{tunnel_id}/<model>/tune/*_result.json`.",
        "",
        "| model | arm | mIoU | "
        + " | ".join(CLASS_ORDER)
        + " | spill | kept |",
        "| --- | --- | --- | "
        + " | ".join(["---"] * len(CLASS_ORDER))
        + " | --- | --- |",
    ]
    for row in rows:
        class_cells = " | ".join(_fmt(row["classes"].get(key)) for key in CLASS_ORDER)
        spill = "" if row["spill"] is None else str(row["spill"])
        kept = "" if row["kept"] is None else str(row["kept"])
        lines.append(
            f"| {row['model']} | `{row['name']}` | {_fmt(row['mIoU'])} | "
            f"{class_cells} | {spill} | {kept} |"
        )
    lines.append("")
    return "\n".join(lines)


def _information_page(tunnel_id: str, rows: list[dict]) -> str:
    lines = [
        f"# What the {tunnel_id} tune held fixed",
        "",
        f"Measurements: [`dikw/data/{tunnel_id.replace('-', '_')}_tune.md`]"
        f"(../data/{tunnel_id.replace('-', '_')}_tune.md).",
        "",
        "A `full_run` clones a parameter pack and runs stages 1–6. "
        "A `replay` copies an existing parent arm in the same model tune directory "
        "and does not rerun earlier stages than the overridden keys require.",
        "",
        "| model | arm | action | parent | overrides |",
        "| --- | --- | --- | --- | --- |",
    ]
    for row in rows:
        parent = row["parent"] or ""
        if parent:
            parent = f"`{parent}`"
        overrides = json.dumps(row["overrides"], sort_keys=True)
        action = f"`{row['action']}`" if row["action"] else ""
        lines.append(
            f"| {row['model']} | `{row['name']}` | {action} | {parent} | `{overrides}` |"
        )
    lines.append("")
    return "\n".join(lines)


def _knowledge_page(tunnel_id: str, rows: list[dict], experience_links: list[str]) -> str:
    data_name = f"{tunnel_id.replace('-', '_')}_tune.md"
    if not rows:
        body = (
            f"# {tunnel_id} tune claims\n\n"
            "Status: proposed. No scored arms yet.\n"
        )
        return body
    best = rows[0]
    links = "\n".join(f"- {link}" for link in experience_links) or "- _(none)_"
    return "\n".join(
        [
            f"# {tunnel_id} tune claims",
            "",
            "Status: proposed. The measurements support these relations on "
            f"`data/scans/{tunnel_id}.txt`, family `staggered`. "
            "They are not accepted beyond that scan. They are not accepted wisdom.",
            "",
            f"Scores: [`dikw/data/{data_name}`](../../data/{data_name}). "
            f"Arm controls: [`dikw/information/{data_name}`](../../information/{data_name}).",
            "",
            f"Best observed mean IoU on this scan is **{_fmt(best['mIoU'])}** on "
            f"`{best['model']}/{best['name']}`.",
            "",
            "Experience pages for this scan:",
            links,
            "",
            "The quality proxy fit under `dikw/wisdom/` is a development fit on this scan. "
            "It is not an accepted formula.",
            "",
        ]
    )


def rebuild_tune_shelves(
    root: Path,
    tunnel_id: str = "1-1",
) -> dict[str, Path]:
    root = Path(root)
    dikw = root / "dikw"
    development = root / "data" / "development" / tunnel_id
    rows = _load_tune_arms(development)
    stem = f"{tunnel_id.replace('-', '_')}_tune.md"
    experience_links = []
    wisdom = dikw / "wisdom"
    if wisdom.is_dir():
        for path in sorted(wisdom.glob("staggered_tune_experience_*.md")):
            experience_links.append(f"[`dikw/wisdom/{path.name}`](../../wisdom/{path.name})")
    written = {
        "data": dikw / "data" / stem,
        "information": dikw / "information" / stem,
        "knowledge": dikw / "knowledge" / "claims" / stem,
    }
    written["data"].parent.mkdir(parents=True, exist_ok=True)
    written["information"].parent.mkdir(parents=True, exist_ok=True)
    written["knowledge"].parent.mkdir(parents=True, exist_ok=True)
    written["data"].write_text(_data_page(tunnel_id, rows))
    written["information"].write_text(_information_page(tunnel_id, rows))
    written["knowledge"].write_text(_knowledge_page(tunnel_id, rows, experience_links))
    return written
