from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.ndimage import binary_dilation, distance_transform_edt

METRIC_NAMES = (
    "pq_fit",
    "pq_orient",
    "pq_ret",
    "pq_nan",
    "pq_depth_range",
    "sc_assume",
    "sc_edge",
    "sc_corr",
    "sc_dist",
    "sc_fill",
    "sc_phase",
)

PQ_METRICS = ("pq_fit", "pq_orient", "pq_ret", "pq_nan", "pq_depth_range")
SC_METRICS = (
    "sc_assume",
    "sc_edge",
    "sc_corr",
    "sc_dist",
    "sc_fill",
    "sc_phase",
)
COUNT_METRICS = frozenset({"sc_assume"})
# Unit-interval SC rates eligible for the compact PQ+SC proxy. Free-scale
# distances such as sc_dist stay in the usable SC pool / SC-only baseline.
RATE_METRICS = frozenset({"sc_edge", "sc_corr", "sc_fill", "sc_phase"})


def pq_fit_residual(centres: np.ndarray, fitted: np.ndarray) -> float:
    centres = np.asarray(centres, dtype=float)
    fitted = np.asarray(fitted, dtype=float)
    if centres.size == 0:
        return 0.0
    return float(np.mean(np.linalg.norm(centres - fitted, axis=1)))


def pq_orient_agreement(axis_xy: np.ndarray, drive_xy: np.ndarray) -> float:
    axis = np.asarray(axis_xy, dtype=float).reshape(-1)
    drive = np.asarray(drive_xy, dtype=float).reshape(-1)
    na = float(np.linalg.norm(axis))
    nd = float(np.linalg.norm(drive))
    if na <= 0.0 or nd <= 0.0:
        return 0.0
    return float(abs(np.dot(axis / na, drive / nd)))


def pq_retention(pred: np.ndarray) -> float:
    pred = np.asarray(pred)
    if pred.size == 0:
        return 0.0
    return float(np.mean(pred != 0))


def pq_depth_range(depth: np.ndarray) -> float:
    depth = np.asarray(depth, dtype=float)
    finite = depth[np.isfinite(depth)]
    if finite.size == 0:
        return 0.0
    return float(np.ptp(finite))


def block_boundary_pixels(label_map: np.ndarray) -> np.ndarray:
    labels = np.asarray(label_map)
    boundary = np.zeros(labels.shape, dtype=bool)
    boundary[:, :-1] |= labels[:, :-1] != labels[:, 1:]
    boundary[:, 1:] |= labels[:, 1:] != labels[:, :-1]
    boundary[:-1, :] |= labels[:-1, :] != labels[1:, :]
    boundary[1:, :] |= labels[1:, :] != labels[:-1, :]
    return boundary & (labels > 0)


def depth_edge_pixels(depth: np.ndarray, threshold: float) -> np.ndarray:
    depth = np.asarray(depth, dtype=float)
    finite = np.isfinite(depth)
    edges = np.zeros(depth.shape, dtype=bool)
    # horizontal neighbors
    a = depth[:, :-1]
    b = depth[:, 1:]
    fa = finite[:, :-1]
    fb = finite[:, 1:]
    pair = (fa != fb) | (fa & fb & (np.abs(a - b) > threshold))
    edges[:, :-1] |= pair
    edges[:, 1:] |= pair
    # vertical neighbors
    a = depth[:-1, :]
    b = depth[1:, :]
    fa = finite[:-1, :]
    fb = finite[1:, :]
    pair = (fa != fb) | (fa & fb & (np.abs(a - b) > threshold))
    edges[:-1, :] |= pair
    edges[1:, :] |= pair
    return edges & finite


def rasterize_segments(
    segments: list[tuple[float, float, float, float]] | list[list[float]],
    shape: tuple[int, int],
) -> np.ndarray:
    canvas = np.zeros(shape, dtype=bool)
    h, w = shape
    for seg in segments:
        x1, y1, x2, y2 = [float(v) for v in seg]
        n = int(max(abs(x2 - x1), abs(y2 - y1), 1.0)) + 1
        xs = np.linspace(x1, x2, n)
        ys = np.linspace(y1, y2, n)
        xi = np.rint(xs).astype(int)
        yi = np.rint(ys).astype(int)
        keep = (xi >= 0) & (xi < w) & (yi >= 0) & (yi < h)
        canvas[yi[keep], xi[keep]] = True
    return canvas


def sc_edge_support(boundary: np.ndarray, edges: np.ndarray, radius: int = 25) -> float:
    boundary = np.asarray(boundary, dtype=bool)
    if not boundary.any():
        return 0.0
    near = binary_dilation(np.asarray(edges, dtype=bool), iterations=int(radius))
    return float(np.mean(near[boundary]))


def sc_correspondence(joints: np.ndarray, boundary: np.ndarray, tol: int = 15) -> float:
    joints = np.asarray(joints, dtype=bool)
    if not joints.any():
        return 0.0
    near = binary_dilation(np.asarray(boundary, dtype=bool), iterations=int(tol))
    return float(np.mean(near[joints]))


def sc_line_boundary_distance(
    joints: np.ndarray,
    boundary: np.ndarray,
    cap: float = 200.0,
) -> float:
    joints = np.asarray(joints, dtype=bool)
    boundary = np.asarray(boundary, dtype=bool)
    if not joints.any():
        return float(cap)
    if not boundary.any():
        return float(cap)
    dist_to_boundary = distance_transform_edt(~boundary)
    dist_to_joints = distance_transform_edt(~joints)
    a = np.minimum(dist_to_boundary[joints], cap)
    b = np.minimum(dist_to_joints[boundary], cap)
    return float(0.5 * (a.mean() + b.mean()))


def _canonical_cycle(order: tuple[int, ...]) -> tuple[int, ...]:
    if len(order) <= 1:
        return order
    rotations = [order[i:] + order[:i] for i in range(len(order))]
    reversed_order = tuple(reversed(order))
    rotations.extend(reversed_order[i:] + reversed_order[:i] for i in range(len(order)))
    return min(rotations)


def _ring_label_order(
    rings: np.ndarray,
    labels: np.ndarray,
    ring: int,
    theta: np.ndarray | None,
) -> tuple[int, ...] | None:
    mask = (rings == ring) & (labels > 0)
    if not mask.any():
        return None
    if theta is None:
        return tuple(sorted(set(labels[mask].tolist())))
    order: list[int] = []
    seen: set[int] = set()
    for lab in labels[mask][np.argsort(theta[mask])]:
        lab_i = int(lab)
        if lab_i in seen:
            continue
        seen.add(lab_i)
        order.append(lab_i)
    return _canonical_cycle(tuple(order))


def phase_incoherence(
    rings: np.ndarray,
    labels: np.ndarray,
    *,
    n_exp: int = 10,
    theta: np.ndarray | None = None,
) -> float:
    rings = np.asarray(rings, dtype=int)
    labels = np.asarray(labels, dtype=int)
    orders: dict[int, tuple[int, ...]] = {}
    for ring in sorted(set(rings.tolist())):
        if int(ring) < 0:
            continue
        order = _ring_label_order(rings, labels, int(ring), theta)
        if order is not None:
            orders[int(ring)] = order
    ring_ids = sorted(orders)
    if len(ring_ids) <= 1:
        return 0.0
    changes = 0
    compared = 0
    for left, right in zip(ring_ids, ring_ids[1:]):
        if right != left + 1:
            continue
        compared += 1
        if orders[left] != orders[right]:
            changes += 1
    if compared == 0:
        return 0.0
    denom = max(compared, max(int(n_exp) - 1, 1))
    return float(changes / denom)


def _load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def _fit_to_shape(array: np.ndarray, shape: tuple[int, int]) -> np.ndarray:
    out = np.zeros(shape, dtype=array.dtype)
    h = min(shape[0], array.shape[0])
    w = min(shape[1], array.shape[1])
    out[:h, :w] = array[:h, :w]
    return out


def extract_features(
    arm_dir: Path,
    *,
    input_point_count: int,
    depth_threshold_high: float = 0.015,
    n_exp: int = 10,
) -> dict[str, float]:
    arm_dir = Path(arm_dir)
    unfolding = _load_json(arm_dir / "unfolding_metrics.json")
    joints_meta = _load_json(arm_dir / "detection_joints.json")
    depth = np.load(arm_dir / "depth_map.npy")
    label_map = np.load(arm_dir / "label_map.npy")
    denoised = pd.read_csv(arm_dir / "denoised.csv")
    points = pd.read_csv(arm_dir / "initial_points.csv")
    only = pd.read_csv(arm_dir / "only_label.csv")

    target_shape = (int(label_map.shape[0]), int(label_map.shape[1]))
    segments = joints_meta.get("segments") or []
    joints = rasterize_segments(segments, shape=target_shape)
    depth = _fit_to_shape(np.asarray(depth), target_shape)
    boundary = block_boundary_pixels(label_map)
    edges = depth_edge_pixels(depth, threshold=float(depth_threshold_high))

    pred = only["pred_labels"].to_numpy(dtype=int)
    rings = only["pred_rings"].to_numpy(dtype=int)
    theta = None
    final_csv = arm_dir / "final.csv"
    if final_csv.is_file():
        theta = pd.read_csv(final_csv, usecols=["theta"])["theta"].to_numpy(dtype=float)
        if len(theta) != len(pred):
            theta = None
    if input_point_count <= 0:
        raise ValueError("input_point_count_nonpositive")

    denoise_pred = (
        denoised["pred"].to_numpy()
        if "pred" in denoised.columns
        else np.zeros(len(denoised), dtype=int)
    )
    return {
        "pq_fit": float(unfolding["pq_fit"]),
        "pq_orient": float(unfolding["pq_orient"]),
        "pq_ret": pq_retention(denoise_pred),
        "pq_nan": float(np.mean(~np.isfinite(depth))),
        "pq_depth_range": pq_depth_range(depth),
        "sc_assume": float((points["Type"].astype(str) == "assume").sum()),
        "sc_edge": sc_edge_support(boundary, edges, radius=25),
        "sc_corr": sc_correspondence(joints, boundary, tol=15),
        "sc_dist": sc_line_boundary_distance(joints, boundary, cap=200.0),
        "sc_fill": float(np.mean(pred > 0)),
        "sc_phase": phase_incoherence(rings, pred, n_exp=n_exp, theta=theta),
    }
