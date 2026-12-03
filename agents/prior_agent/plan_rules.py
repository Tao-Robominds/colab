"""Shared improvement-plan stop rules.

1. Push mean IoU to the family target.
2. Every strict rise becomes the new parent.
3. A rise resets the 10-try no-rise budget.
4. Stop only at the target or 10 consecutive no-rise tries from the current parent.
5. close_plan runs only at that stop.
"""
from __future__ import annotations

MAX_NO_RISE = 10

FAMILY_TARGET = {
    "staggered": 0.95,
    "complex": 0.90,
    "continuous": 0.90,
    "sample": 0.95,
}

FAMILY_FOR_TUNNEL = {
    "1-1": "staggered",
    "2-1": "staggered",
    "3-1": "continuous",
    "5-1": "complex",
    "sample": "sample",
}

# SAM keys continuous/5_sam.py does not apply.
CONTINUOUS_UNSUPPORTED_SAM = frozenset(
    {
        "dark_lining_below",
        "ring_label_shifts",
        "ring_theta_split",
        "proud_residual_mm",
        "proud_radius_m",
    }
)


def family_for_tunnel(tunnel_id: str) -> str:
    key = (tunnel_id or "").strip()
    if key not in FAMILY_FOR_TUNNEL:
        raise ValueError(f"unknown_tunnel:{tunnel_id}")
    return FAMILY_FOR_TUNNEL[key]


def target_for_family(family: str) -> float:
    key = (family or "").strip().lower()
    if key not in FAMILY_TARGET:
        raise ValueError(f"unknown_family:{family}")
    return float(FAMILY_TARGET[key])


def plan_stopped(best_miou: float, no_rise: int, *, target: float) -> bool:
    return float(best_miou) >= float(target) or int(no_rise) >= MAX_NO_RISE


def apply_try_result(
    *,
    parent_arm: str,
    parent_miou: float,
    no_rise: int,
    child_arm: str,
    child_miou: float,
) -> tuple[str, float, int]:
    if float(child_miou) > float(parent_miou):
        return child_arm, float(child_miou), 0
    return parent_arm, float(parent_miou), int(no_rise) + 1
