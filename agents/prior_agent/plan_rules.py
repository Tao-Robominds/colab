"""Shared improvement-plan stop rules.

1. Push mean IoU to the family target.
2. Every strict rise becomes the new parent.
3. A rise resets the family no-rise budget.
4. Stop only at the target or that many consecutive no-rise tries from the current parent.
5. close_plan runs only at that stop.
"""
from __future__ import annotations

# Default / staggered budget. Prefer max_no_rise_for_family(family).
MAX_NO_RISE = 10

FAMILY_MAX_NO_RISE = {
    "staggered": 10,
    "complex": 40,
    "continuous": 40,
    "sample": 10,
}

FAMILY_TARGET = {
    "staggered": 0.95,
    "complex": 0.90,
    "continuous": 0.90,
    "sample": 0.95,
}

FAMILY_FOR_TUNNEL = {
    "1-1": "staggered",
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


def max_no_rise_for_family(family: str) -> int:
    key = (family or "").strip().lower()
    if key not in FAMILY_MAX_NO_RISE:
        raise ValueError(f"unknown_family:{family}")
    return int(FAMILY_MAX_NO_RISE[key])


def plan_stopped(
    best_miou: float,
    no_rise: int,
    *,
    target: float,
    max_no_rise: int | None = None,
    family: str | None = None,
) -> bool:
    if max_no_rise is None:
        if family is not None:
            max_no_rise = max_no_rise_for_family(family)
        else:
            max_no_rise = MAX_NO_RISE
    return float(best_miou) >= float(target) or int(no_rise) >= int(max_no_rise)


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
