"""Select deployment subsets for refinement by family."""
from __future__ import annotations

from pathlib import Path

from prior_agent.deployment_best import APPLY_ORDER, family_for_subset
from prior_agent.runner import parse_performance


def deployment_miou(root: Path, subset_id: str) -> float:
    path = Path(root) / "data" / "deployment" / subset_id / "evaluation" / "performance.md"
    if not path.is_file():
        raise FileNotFoundError(f"deployment_performance_missing:{path}")
    return float(parse_performance(path)["mIoU"])


def refinement_ledger_path(root: Path, model: str, subset_id: str) -> Path:
    return Path(root) / "data" / "refinement" / model / subset_id / "refinement.md"


def is_finished_subset(root: Path, model: str, subset_id: str) -> bool:
    path = refinement_ledger_path(root, model, subset_id)
    if not path.is_file():
        return False
    text = path.read_text(encoding="utf-8", errors="replace")
    return "Stop:" in text and "consecutive proxy no-rises" in text


def select_subsets(
    root: Path,
    *,
    family: str,
    subset_ids: list[str] | None = None,
    skip: list[str] | None = None,
    model: str | None = None,
) -> list[dict]:
    """Return deployment subsets for one family (minus skip / finished)."""
    key = (family or "").strip().lower()
    if key not in {"staggered", "continuous", "complex"}:
        raise ValueError(f"unknown_family:{family}")
    skipped = {sid.strip() for sid in (skip or []) if sid and sid.strip()}
    if subset_ids is None:
        candidates = [sid for sid in APPLY_ORDER if family_for_subset(sid) == key]
    else:
        candidates = []
        for sid in subset_ids:
            sid = sid.strip()
            if family_for_subset(sid) != key:
                raise ValueError(f"subset_family_mismatch:{sid}:{key}")
            candidates.append(sid)
    rows = []
    for sid in candidates:
        if sid in skipped:
            continue
        if model and is_finished_subset(root, model, sid):
            continue
        miou = deployment_miou(root, sid)
        rows.append({"subset": sid, "family": key, "mIoU": float(miou)})
    return rows
