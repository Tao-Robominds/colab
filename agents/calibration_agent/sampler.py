from __future__ import annotations

import copy
from typing import Any

import numpy as np
from sklearn.gaussian_process import GaussianProcessRegressor
from sklearn.gaussian_process.kernels import ConstantKernel, RBF, WhiteKernel

SUPPORT_RULES: dict[str, dict[str, Any]] = {
    "mask_r_low": {
        "file": "parameters_denoising.json",
        "mode": "delta",
        "delta": {"staggered": 0.15, "complex": 0.15, "continuous": 0.10},
    },
    "mask_r_high": {
        "file": "parameters_denoising.json",
        "mode": "delta",
        "delta": {"staggered": 0.15, "complex": 0.15, "continuous": 0.10},
    },
    "mask_theta_low": {
        "file": "parameters_denoising.json",
        "mode": "delta",
        "delta": 1.0,
    },
    "mask_theta_high": {
        "file": "parameters_denoising.json",
        "mode": "delta",
        "delta": 1.0,
    },
    "angle": {
        "file": "parameters_sam.json",
        "mode": "delta",
        "delta": 2.0,
    },
    "dark_lining_below": {
        "file": "parameters_sam.json",
        "mode": "delta",
        "delta": 300.0,
    },
    "proud_radius_m": {
        "file": "parameters_sam.json",
        "mode": "delta",
        "delta": 0.05,
    },
    "proud_residual_mm": {
        "file": "parameters_sam.json",
        "mode": "delta",
        "delta": 4.0,
    },
    "template_scale": {
        "file": "parameters_sam.json",
        "mode": "delta",
        "delta": 0.08,
    },
    "K_height": {
        "file": "parameters_sam.json",
        "mode": "delta",
        "delta": 120.0,
    },
    "crop_taper_mm": {
        "file": "parameters_sam.json",
        "mode": "delta",
        "delta": 400.0,
    },
    "grad_threshold": {
        "file": "parameters_denoising.json",
        "mode": "absolute",
        "low": 0.05,
        "high": 0.8,
    },
    "ransac_threshold": {
        "file": "parameters_unfolding.json",
        "mode": "absolute",
        "low": 0.5,
        "high": 2.0,
    },
}


def _delta_for(rule: dict[str, Any], family: str) -> float:
    delta = rule["delta"]
    if isinstance(delta, dict):
        return float(delta[family])
    return float(delta)


def _anchor_value(anchor: dict, file_name: str, key: str) -> float | None:
    data = anchor.get(file_name)
    if not isinstance(data, dict):
        return None
    value = data.get(key)
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    return float(value)


def support_for_anchor(family: str, anchor: dict) -> list[dict[str, Any]]:
    support: list[dict[str, Any]] = []
    for name, rule in SUPPORT_RULES.items():
        value = _anchor_value(anchor, rule["file"], name)
        if value is None:
            continue
        if rule["mode"] == "absolute":
            low = float(rule["low"])
            high = float(rule["high"])
        else:
            half = _delta_for(rule, family)
            low = value - half
            high = value + half
        if high <= low:
            raise ValueError(f"empty_support:{name}")
        support.append(
            {
                "name": name,
                "file": rule["file"],
                "low": float(low),
                "high": float(high),
                "anchor": value,
            }
        )
    return support


def map_unit_to_theta(unit: np.ndarray, support: list[dict[str, Any]]) -> dict[str, float]:
    unit = np.asarray(unit, dtype=float)
    if unit.ndim != 1 or len(unit) != len(support):
        raise ValueError("unit_shape_mismatch")
    theta: dict[str, float] = {}
    for u, spec in zip(unit, support):
        theta[spec["name"]] = float(spec["low"] + float(u) * (spec["high"] - spec["low"]))
    return theta


def scale_to_unit(theta: dict[str, float], support: list[dict[str, Any]]) -> np.ndarray:
    out = np.zeros(len(support), dtype=float)
    for i, spec in enumerate(support):
        span = spec["high"] - spec["low"]
        if span <= 0:
            out[i] = 0.5
        else:
            out[i] = (float(theta[spec["name"]]) - spec["low"]) / span
    return out


def apply_unit_vector(
    anchor: dict,
    support: list[dict[str, Any]],
    unit: np.ndarray,
) -> tuple[dict, dict[str, float]]:
    theta = map_unit_to_theta(unit, support)
    pack = copy.deepcopy(anchor)
    for spec in support:
        pack[spec["file"]][spec["name"]] = theta[spec["name"]]
    return pack, theta


def is_valid_theta(theta: dict[str, float]) -> bool:
    low = theta.get("mask_r_low")
    high = theta.get("mask_r_high")
    if low is not None and high is not None and float(low) >= float(high):
        return False
    t_low = theta.get("mask_theta_low")
    t_high = theta.get("mask_theta_high")
    if t_low is not None and t_high is not None and float(t_low) >= float(t_high):
        return False
    return True


def discovered_bounds(
    vectors: list[dict[str, float]],
    support: list[dict[str, Any]],
) -> dict[str, dict[str, float]]:
    if not vectors:
        raise ValueError("empty_vectors")
    bounds: dict[str, dict[str, float]] = {}
    for spec in support:
        name = spec["name"]
        values = [float(row[name]) for row in vectors]
        bounds[name] = {"low": float(min(values)), "high": float(max(values))}
    return bounds


def scale_to_bounds_unit(
    theta: dict[str, float],
    support: list[dict[str, Any]],
    bounds: dict[str, dict[str, float]],
) -> np.ndarray:
    out = np.zeros(len(support), dtype=float)
    for i, spec in enumerate(support):
        name = spec["name"]
        low = bounds[name]["low"]
        high = bounds[name]["high"]
        span = high - low
        if span <= 0:
            out[i] = 0.5
        else:
            out[i] = (float(theta[name]) - low) / span
    return out


def map_bounds_unit_to_theta(
    unit: np.ndarray,
    support: list[dict[str, Any]],
    bounds: dict[str, dict[str, float]],
) -> dict[str, float]:
    unit = np.asarray(unit, dtype=float)
    theta: dict[str, float] = {}
    for u, spec in zip(unit, support):
        name = spec["name"]
        low = bounds[name]["low"]
        high = bounds[name]["high"]
        theta[name] = float(low + float(u) * (high - low))
    return theta


def fit_gp(X: np.ndarray, y: np.ndarray) -> GaussianProcessRegressor:
    kernel = ConstantKernel(1.0, (1e-3, 1e3)) * RBF(
        length_scale=1.0,
        length_scale_bounds=(1e-2, 1e2),
    ) + WhiteKernel(noise_level=1e-5, noise_level_bounds=(1e-8, 1e-1))
    gp = GaussianProcessRegressor(
        kernel=kernel,
        normalize_y=True,
        n_restarts_optimizer=2,
        random_state=0,
    )
    gp.fit(X, y)
    return gp


def max_uncertainty_candidate(
    completed: list[dict[str, float]],
    y: np.ndarray,
    support: list[dict[str, Any]],
    bounds: dict[str, dict[str, float]],
    *,
    n_candidates: int = 2048,
    min_chebyshev: float = 0.02,
    rng: np.random.Generator | None = None,
) -> dict[str, float]:
    if rng is None:
        rng = np.random.default_rng(0)
    X = np.array([scale_to_bounds_unit(row, support, bounds) for row in completed])
    gp = fit_gp(X, np.asarray(y, dtype=float))
    for _ in range(8):
        candidates = rng.random((n_candidates, len(support)))
        pool = []
        for cand in candidates:
            dists = np.max(np.abs(X - cand), axis=1)
            if not np.all(dists >= min_chebyshev):
                continue
            theta = map_bounds_unit_to_theta(cand, support, bounds)
            if is_valid_theta(theta):
                pool.append(cand)
        if pool:
            pool_arr = np.asarray(pool, dtype=float)
            _, std = gp.predict(pool_arr, return_std=True)
            best = pool_arr[int(np.argmax(std))]
            return map_bounds_unit_to_theta(best, support, bounds)
    raise ValueError("no_distant_candidates")
