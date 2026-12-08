"""Genetic-algorithm next-override proposer (no LLM)."""
from __future__ import annotations

import hashlib
import math
import random
import re
from pathlib import Path
from typing import Any

from prior_agent.runner import ALLOWED_FILES, filter_overrides

from ga_agent.experience import (
    extract_key_bias,
    read_ga_experience,
    read_ga_traps_section,
)

# Shared gene locus: (param_file, key, lo, hi, step, kind)
# kind: "float" | "int". Family-specific mask/angle bounds are applied below.
_BASE_GENE_LOCI: tuple[tuple[str, str, float, float, float, str], ...] = (
    ("parameters_sam.json", "dark_lining_below", -2000.0, -1000.0, 20.0, "float"),
    ("parameters_sam.json", "proud_residual_mm", 4.0, 48.0, 2.0, "float"),
    ("parameters_sam.json", "proud_radius_m", 0.05, 0.25, 0.01, "float"),
    ("parameters_sam.json", "template_scale", 0.95, 1.08, 0.01, "float"),
    ("parameters_sam.json", "K_height", 700.0, 1200.0, 20.0, "float"),
    ("parameters_sam.json", "AB_height", 700.0, 1200.0, 20.0, "float"),
    ("parameters_sam.json", "crop_taper_mm", 0.0, 1200.0, 50.0, "float"),
    ("parameters_denoising.json", "smoothing_window_size", 1.0, 9.0, 2.0, "int"),
    ("parameters_denoising.json", "grad_threshold", 0.01, 0.20, 0.01, "float"),
    ("parameters_enhancing.json", "depth_threshold_high", 0.005, 0.040, 0.001, "float"),
    ("parameters_enhancing.json", "depth_threshold_low", 0.001, 0.020, 0.001, "float"),
    ("parameters_enhancing.json", "window_size", 3.0, 15.0, 2.0, "int"),
    (
        "parameters_enhancing.json",
        "upsampling_stage3_target_distance",
        0.005,
        0.030,
        0.001,
        "float",
    ),
    ("parameters_detecting.json", "binary_threshold", 10.0, 80.0, 5.0, "int"),
    ("parameters_detecting.json", "hough_threshold_oblique", 20.0, 120.0, 5.0, "int"),
    ("parameters_detecting.json", "minLineLength_oblique", 20.0, 200.0, 10.0, "int"),
    ("parameters_detecting.json", "maxLineGap_oblique", 5.0, 80.0, 5.0, "int"),
    ("parameters_detecting.json", "K_height", 700.0, 1200.0, 20.0, "float"),
    ("parameters_detecting.json", "AB_height", 700.0, 1200.0, 20.0, "float"),
)

_FAMILY_MASK_ANGLE = {
    "staggered": {
        "mask_r_low": (2.50, 2.80),
        "mask_r_high": (2.70, 3.00),
        "angle": (7.0, 8.5),
    },
    "continuous": {
        "mask_r_low": (2.70, 2.95),
        "mask_r_high": (2.90, 3.20),
        "angle": (5.5, 7.0),
    },
    "complex": {
        "mask_r_low": (3.50, 3.85),
        "mask_r_high": (3.70, 4.10),
        "angle": (8.5, 11.0),
    },
}


def gene_loci(family: str) -> tuple[tuple[str, str, float, float, float, str], ...]:
    bounds = _FAMILY_MASK_ANGLE.get(family) or _FAMILY_MASK_ANGLE["staggered"]
    mlow = bounds["mask_r_low"]
    mhigh = bounds["mask_r_high"]
    angle = bounds["angle"]
    extra = (
        ("parameters_denoising.json", "mask_r_low", mlow[0], mlow[1], 0.01, "float"),
        ("parameters_denoising.json", "mask_r_high", mhigh[0], mhigh[1], 0.01, "float"),
        ("parameters_sam.json", "angle", angle[0], angle[1], 0.01, "float"),
    )
    return _BASE_GENE_LOCI + extra


# Back-compat for tests that import GENE_LOCI (staggered bounds).
GENE_LOCI = gene_loci("staggered")


def _locus_index(
    family: str,
) -> dict[tuple[str, str], tuple[float, float, float, str]]:
    return {
        (fname, key): (lo, hi, step, kind)
        for fname, key, lo, hi, step, kind in gene_loci(family)
    }


def _rng_for_call(
    family: str,
    subset_id: str,
    parent_proxy: float,
    tried: list[dict],
) -> random.Random:
    payload = f"{family}|{subset_id}|{parent_proxy:.8f}|{len(tried)}"
    for row in tried[-8:]:
        payload += f"|{row.get('arm')}|{row.get('proxy')}"
    seed = int(hashlib.sha256(payload.encode("utf-8")).hexdigest()[:16], 16)
    return random.Random(seed)


def _pack_value(parent_params: dict, fname: str, key: str) -> Any | None:
    patch = parent_params.get(fname) or {}
    if not isinstance(patch, dict):
        return None
    return patch.get(key)


def _coerce(value: float, *, kind: str, step: float, lo: float, hi: float) -> float | int:
    if kind == "int":
        snapped = round(value / step) * step if step else round(value)
        return int(max(lo, min(hi, snapped)))
    if step > 0:
        value = round(value / step) * step
    value = max(lo, min(hi, value))
    decimals = max(0, min(6, -int(math.floor(math.log10(step))) if step < 1 else 0))
    return round(float(value), decimals)


def _genome_from_overrides(
    overrides: dict, *, family: str
) -> dict[tuple[str, str], float | int]:
    index = _locus_index(family)
    genome: dict[tuple[str, str], float | int] = {}
    for fname, patch in (overrides or {}).items():
        if not isinstance(patch, dict):
            continue
        for key, value in patch.items():
            locus = index.get((fname, key))
            if locus is None:
                continue
            lo, hi, step, kind = locus
            try:
                genome[(fname, key)] = _coerce(
                    float(value), kind=kind, step=step, lo=lo, hi=hi
                )
            except (TypeError, ValueError):
                continue
    return genome


def _eligible_loci(
    bias: dict[str, float], family: str
) -> list[tuple[str, str, float, float, float, str]]:
    loci = gene_loci(family)
    rows = []
    for fname, key, lo, hi, step, kind in loci:
        if key not in ALLOWED_FILES.get(fname, set()):
            continue
        weight = float(bias.get(key, 1.0))
        if weight <= 0:
            continue
        rows.append((fname, key, lo, hi, step, kind, weight))
    if not rows:
        return list(loci)
    expanded: list[tuple[str, str, float, float, float, str]] = []
    for fname, key, lo, hi, step, kind, weight in rows:
        copies = max(1, int(round(weight * 2)))
        expanded.extend([(fname, key, lo, hi, step, kind)] * copies)
    return expanded


def _read_or_mid(
    parent_params: dict,
    fname: str,
    key: str,
    lo: float,
    hi: float,
    step: float,
    kind: str,
) -> float | int:
    raw = _pack_value(parent_params, fname, key)
    if raw is None:
        return _coerce((lo + hi) / 2.0, kind=kind, step=step, lo=lo, hi=hi)
    try:
        # Keep the live parent value when present; do not snap-rewrite the pack.
        if kind == "int":
            return int(raw)
        return float(raw)
    except (TypeError, ValueError):
        return _coerce((lo + hi) / 2.0, kind=kind, step=step, lo=lo, hi=hi)


def _mutate_keys(
    parent_params: dict,
    loci: list[tuple[str, str, float, float, float, str]],
    rng: random.Random,
    *,
    n_genes: int = 1,
    base_overrides: dict[tuple[str, str], float | int] | None = None,
) -> dict[tuple[str, str], float | int]:
    """Return only the changed gene map (not a full pack)."""
    child = dict(base_overrides or {})
    if not loci:
        return child
    picks = [loci[rng.randrange(len(loci))] for _ in range(max(1, n_genes))]
    for fname, key, lo, hi, step, kind in picks:
        current = child.get((fname, key))
        if current is None:
            current = _read_or_mid(parent_params, fname, key, lo, hi, step, kind)
        direction = -1.0 if rng.random() < 0.5 else 1.0
        span = max(step, (hi - lo) * 0.05)
        delta = direction * span * rng.choice([1.0, 1.0, 2.0, 3.0])
        child[(fname, key)] = _coerce(
            float(current) + delta, kind=kind, step=step, lo=lo, hi=hi
        )
    return child


def _crossover_overrides(
    a: dict[tuple[str, str], float | int],
    b: dict[tuple[str, str], float | int],
    rng: random.Random,
) -> dict[tuple[str, str], float | int]:
    keys = sorted(set(a) | set(b))
    if not keys:
        return {}
    # Keep the offspring sparse: at most 3 genes from the union.
    rng.shuffle(keys)
    keys = keys[: max(1, min(3, len(keys)))]
    child: dict[tuple[str, str], float | int] = {}
    for key in keys:
        if key in a and key in b:
            child[key] = a[key] if rng.random() < 0.5 else b[key]
        elif key in a:
            child[key] = a[key]
        else:
            child[key] = b[key]
    return child


def _tournament(
    population: list[tuple[dict[tuple[str, str], float | int], float]],
    rng: random.Random,
    *,
    k: int = 3,
) -> dict[tuple[str, str], float | int]:
    if not population:
        return {}
    sample = [
        population[rng.randrange(len(population))] for _ in range(min(k, len(population)))
    ]
    winner = max(sample, key=lambda row: row[1])
    return dict(winner[0])


def _repair_mask_band(
    overrides: dict[tuple[str, str], float | int],
    parent_params: dict,
    *,
    family: str,
) -> None:
    index = _locus_index(family)
    low_key = ("parameters_denoising.json", "mask_r_low")
    high_key = ("parameters_denoising.json", "mask_r_high")
    if low_key not in overrides and high_key not in overrides:
        return
    lo_locus = index[low_key]
    hi_locus = index[high_key]
    low = overrides.get(low_key)
    high = overrides.get(high_key)
    if low is None:
        raw = _pack_value(parent_params, *low_key)
        low = float(raw) if raw is not None else lo_locus[0]
    if high is None:
        raw = _pack_value(parent_params, *high_key)
        high = float(raw) if raw is not None else hi_locus[1]
    if float(low) >= float(high):
        mid = (float(low) + float(high)) / 2.0
        overrides[low_key] = _coerce(
            mid - 0.02, kind="float", step=0.01, lo=lo_locus[0], hi=lo_locus[1]
        )
        overrides[high_key] = _coerce(
            mid + 0.02, kind="float", step=0.01, lo=hi_locus[0], hi=hi_locus[1]
        )


def _name_for_overrides(overrides: dict, tried: list[dict]) -> str:
    flat = []
    for fname, patch in sorted((overrides or {}).items()):
        if not isinstance(patch, dict):
            continue
        for key, value in sorted(patch.items()):
            flat.append(f"{key}={value}")
    stem = "_".join(flat) if flat else "ga_empty"
    stem = re.sub(r"[^A-Za-z0-9_.-]+", "_", stem)
    stem = stem[:80].strip("_") or "ga_mut"
    name = f"ga_{stem}"
    used = {str(row.get("arm") or "") for row in tried}
    if name not in used:
        return name
    n = 2
    while f"{name}_{n}" in used:
        n += 1
    return f"{name}_{n}"


def propose_try(
    root: Path,
    *,
    family: str,
    subset_id: str,
    model: str,
    parent_params: dict,
    parent_proxy: float,
    parent_features: dict[str, float],
    tried: list[dict],
) -> dict:
    """Propose one sparse offspring override set via selection / crossover / mutation."""
    del model
    del parent_features
    traps_section = read_ga_traps_section(root, family)
    experience_text = read_ga_experience(root, family)
    bias = extract_key_bias(traps_section, experience_text)
    loci = _eligible_loci(bias, family)
    rng = _rng_for_call(family, subset_id, parent_proxy, tried)

    # Population genomes are sparse override maps only (never full packs).
    population: list[tuple[dict[tuple[str, str], float | int], float]] = [
        ({}, float(parent_proxy))
    ]
    for row in tried:
        if row.get("proxy") is None:
            continue
        genome = _genome_from_overrides(row.get("overrides") or {}, family=family)
        if not genome:
            continue
        population.append((genome, float(row["proxy"])))

    if len(population) >= 2 and rng.random() < 0.65:
        a = _tournament(population, rng)
        b = _tournament(population, rng)
        child = _crossover_overrides(a, b, rng)
    else:
        child = {}

    n_genes = 1 if rng.random() < 0.75 else 2
    child = _mutate_keys(
        parent_params, loci, rng, n_genes=n_genes, base_overrides=child
    )
    _repair_mask_band(child, parent_params, family=family)

    # Drop no-ops that match the live parent pack.
    sparse: dict[tuple[str, str], float | int] = {}
    for (fname, key), value in child.items():
        raw = _pack_value(parent_params, fname, key)
        if raw is not None:
            try:
                if abs(float(raw) - float(value)) < 1e-12:
                    continue
            except (TypeError, ValueError):
                pass
        sparse[(fname, key)] = value

    if not sparse:
        sparse = _mutate_keys(parent_params, loci, rng, n_genes=1)
        _repair_mask_band(sparse, parent_params, family=family)

    overrides: dict[str, dict] = {}
    for (fname, key), value in sparse.items():
        overrides.setdefault(fname, {})[key] = value

    cleaned = filter_overrides(overrides, family=family)
    if not cleaned:
        fname, key, lo, hi, step, kind = next(
            row for row in gene_loci(family) if row[1] == "proud_residual_mm"
        )
        raw = _pack_value(parent_params, fname, key)
        base = float(raw) if raw is not None else (lo + hi) / 2.0
        value = _coerce(base + step, kind=kind, step=step, lo=lo, hi=hi)
        cleaned = filter_overrides({fname: {key: value}}, family=family)

    name = _name_for_overrides(cleaned, tried)
    rationale = (
        "GA offspring from selection/crossover/mutation on compact-proxy fitness; "
        f"biased keys={sorted(bias)[:8] or 'uniform'}; genes={list(cleaned)}."
    )
    return {
        "name": name,
        "overrides": cleaned,
        "rationale": rationale,
    }
