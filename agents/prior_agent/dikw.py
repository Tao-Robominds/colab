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
        f"# {tunnel_id} GT tune measurements",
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


def rebuild_tune_shelves(
    root: Path,
    tunnel_id: str = "1-1",
) -> dict[str, Path]:
    root = Path(root)
    dikw = root / "dikw"
    development = root / "data" / "development" / tunnel_id
    rows = _load_tune_arms(development)
    stem = f"{tunnel_id.replace('-', '_')}_gt_tune.md"
    written = {
        "data": dikw / "data" / stem,
    }
    written["data"].parent.mkdir(parents=True, exist_ok=True)
    written["data"].write_text(_data_page(tunnel_id, rows))
    return written
