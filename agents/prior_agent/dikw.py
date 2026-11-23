from __future__ import annotations

import json
from pathlib import Path


def append_section(path: Path, heading: str, body: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    block = f"## {heading}\n\n{body.rstrip()}\n"
    if path.is_file():
        existing = path.read_text().rstrip() + "\n\n"
        path.write_text(existing + block)
    else:
        title = path.stem.replace("_", " ")
        path.write_text(f"# {title}\n\n{block}")


def record_arm(
    dikw_root: Path,
    arm_name: str,
    action: dict,
    metrics: dict,
    spill: int,
    kept: bool,
) -> None:
    data_body = (
        f"Arm `{arm_name}` scored mean IoU {metrics['mIoU']:.3f}. "
        f"Spill was {spill}. Kept: {kept}. "
        + " ".join(f"{name} IoU was {value:.3f}." for name, value in metrics["classes"].items())
    )
    append_section(dikw_root / "data" / "1_1_tune.md", arm_name, data_body)

    held = action.get("overrides") or {}
    info_body = (
        f"Action was `{action.get('action')}`. "
        f"Predicted mean IoU was {action.get('predicted_miou')}. "
        f"Overrides were `{json.dumps(held, sort_keys=True)}`."
    )
    if action.get("source_arm"):
        info_body += f" Source arm was `{action['source_arm']}`."
    append_section(dikw_root / "information" / "1_1_tune.md", arm_name, info_body)
