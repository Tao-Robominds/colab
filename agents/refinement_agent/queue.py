"""Select deployment subsets for refinement by family and stored mIoU."""
from __future__ import annotations

from pathlib import Path

from prior_agent.deployment_best import APPLY_ORDER, family_for_subset
from prior_agent.runner import parse_performance


def deployment_miou(root: Path, subset_id: str) -> float:
    path = Path(root) / "data" / "deployment" / subset_id / "evaluation" / "performance.md"
    if not path.is_file():
        raise FileNotFoundError(f"deployment_performance_missing:{path}")
    return float(parse_performance(path)["mIoU"])


def select_subsets(
    root: Path,
    *,
    family: str,
    subset_ids: list[str] | None = None,
    miou_below: float = 0.8,
    skip: list[str] | None = None,
) -> list[dict]:
    """Return deployment subsets for one family whose stored mIoU is below the cutoff."""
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
        miou = deployment_miou(root, sid)
        if float(miou) < float(miou_below):
            rows.append({"subset": sid, "family": key, "mIoU": float(miou)})
    return rows
