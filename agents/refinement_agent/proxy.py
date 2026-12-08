"""Frozen compact proxy score for refinement (no ground truth)."""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

from calibration_agent.metrics import (
    block_boundary_pixels,
    depth_edge_pixels,
    pq_retention,
    rasterize_segments,
    sc_edge_support,
    sc_line_boundary_distance,
)

COMPACT_METRICS = ("pq_ret", "sc_fill", "sc_edge")
DEFAULT_FORMULA_REL = Path("data/calibration/proxy_selection.json")
PROXY_FORMULAS_REL = Path("data/proxy/formulas.json")


def load_formula(root: Path, path: Path | None = None) -> dict:
    formula_path = Path(path) if path is not None else Path(root) / DEFAULT_FORMULA_REL
    if not formula_path.is_file():
        raise FileNotFoundError(f"proxy_formula_missing:{formula_path}")
    data = json.loads(formula_path.read_text(encoding="utf-8"))
    fit = data.get("formula_fit") or {}
    intercept = fit.get("intercept")
    coefficients = fit.get("coefficients") or {}
    if intercept is None or not coefficients:
        raise RuntimeError(f"proxy_formula_incomplete:{formula_path}")
    return {
        "path": str(formula_path),
        "name": str(fit.get("paper_name") or "SC+PQ regulation"),
        "metrics": list(fit.get("metrics") or COMPACT_METRICS),
        "terms": list(fit.get("terms") or coefficients.keys()),
        "intercept": float(intercept),
        "coefficients": {str(k): float(v) for k, v in coefficients.items()},
        "equation": str(fit.get("equation") or ""),
        "objective": (
            "raise the SC+PQ regulation proxy score "
            "(SC base + pq_ret retention correction)."
        ),
    }


def load_named_formula(
    root: Path,
    name: str,
    *,
    path: Path | None = None,
) -> dict:
    """Load one named formula from data/proxy/formulas.json."""
    formula_path = Path(path) if path is not None else Path(root) / PROXY_FORMULAS_REL
    if not formula_path.is_file():
        raise FileNotFoundError(f"proxy_formulas_missing:{formula_path}")
    data = json.loads(formula_path.read_text(encoding="utf-8"))
    entry = data.get(name)
    if not isinstance(entry, dict):
        raise KeyError(f"proxy_formula_unknown:{name}")
    intercept = entry.get("intercept")
    coefficients = entry.get("coefficients") or {}
    if intercept is None or not coefficients:
        raise RuntimeError(f"proxy_formula_incomplete:{formula_path}:{name}")
    return {
        "path": str(formula_path),
        "name": str(name),
        "metrics": list(entry.get("metrics") or coefficients.keys()),
        "terms": list(entry.get("terms") or coefficients.keys()),
        "intercept": float(intercept),
        "coefficients": {str(k): float(v) for k, v in coefficients.items()},
        "equation": str(entry.get("equation") or ""),
        "objective": str(entry.get("objective") or f"raise the {name} proxy score."),
    }


def formula_needs_sc_dist(formula: dict) -> bool:
    terms = list(formula.get("terms") or [])
    terms.extend(str(k) for k in (formula.get("coefficients") or {}))
    return any("sc_dist" in str(term) for term in terms)


def predict_proxy(features: dict[str, float], formula: dict) -> float:
    """Apply the frozen OLS equation and clip to [0, 1]."""
    y = float(formula["intercept"])
    coefs = formula["coefficients"]
    for term, coef in coefs.items():
        if "*" in term:
            left, right = term.split("*", 1)
            value = float(features[left]) * float(features[right])
        else:
            value = float(features[term])
        y += float(coef) * value
    return float(np.clip(y, 0.0, 1.0))


def depth_threshold_high_from_pack(pack: dict) -> float:
    enhance = pack.get("parameters_enhancing.json") or {}
    return float(enhance.get("depth_threshold_high", 0.015))


def load_pack(params_dir: Path) -> dict:
    pack: dict = {}
    for path in Path(params_dir).glob("parameters_*.json"):
        pack[path.name] = json.loads(path.read_text(encoding="utf-8"))
    return pack


def compact_features(
    arm_dir: Path,
    *,
    depth_threshold_high: float = 0.015,
    include_sc_dist: bool = False,
) -> dict[str, float]:
    """Extract compact metrics without GT. Optionally add sc_dist for 3 SC."""
    arm_dir = Path(arm_dir)
    label_path = arm_dir / "label_map.npy"
    if not label_path.is_file():
        raise FileNotFoundError(f"label_map_missing:{label_path}")
    depth_path = arm_dir / "depth_map.npy"
    if not depth_path.is_file():
        raise FileNotFoundError(f"depth_map_missing:{depth_path}")
    denoised = pd.read_csv(arm_dir / "denoised.csv")
    only = pd.read_csv(arm_dir / "only_label.csv")
    denoise_pred = (
        denoised["pred"].to_numpy()
        if "pred" in denoised.columns
        else np.zeros(len(denoised), dtype=int)
    )
    pred = only["pred_labels"].to_numpy(dtype=int)
    label_map = np.load(label_path)
    depth = np.load(depth_path)
    target_shape = (int(label_map.shape[0]), int(label_map.shape[1]))
    fitted = np.zeros(target_shape, dtype=depth.dtype)
    h = min(target_shape[0], depth.shape[0])
    w = min(target_shape[1], depth.shape[1])
    fitted[:h, :w] = depth[:h, :w]
    boundary = block_boundary_pixels(label_map)
    edges = depth_edge_pixels(fitted, threshold=float(depth_threshold_high))
    features = {
        "pq_ret": float(pq_retention(denoise_pred)),
        "sc_fill": float(np.mean(pred > 0)),
        "sc_edge": float(sc_edge_support(boundary, edges, radius=25)),
    }
    if include_sc_dist:
        joints_path = arm_dir / "detection_joints.json"
        if not joints_path.is_file():
            raise FileNotFoundError(f"detection_joints_missing:{joints_path}")
        joints_meta = json.loads(joints_path.read_text(encoding="utf-8"))
        segments = joints_meta.get("segments") or []
        joints = rasterize_segments(segments, shape=target_shape)
        features["sc_dist"] = float(
            sc_line_boundary_distance(joints, boundary, cap=200.0)
        )
    return features


def score_arm(
    arm_dir: Path,
    formula: dict,
    *,
    depth_threshold_high: float = 0.015,
) -> dict:
    features = compact_features(
        arm_dir,
        depth_threshold_high=depth_threshold_high,
        include_sc_dist=formula_needs_sc_dist(formula),
    )
    proxy = predict_proxy(features, formula)
    return {"proxy": proxy, "features": features}
