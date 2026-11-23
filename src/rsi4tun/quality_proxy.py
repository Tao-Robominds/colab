from __future__ import annotations

import json
from pathlib import Path
from statistics import mean

import numpy as np
import pandas as pd
from scipy.spatial import cKDTree

from rsi4tun.proxy import DevelopmentRow, FrozenProxy, fit_proxy

FEATURE_IDS = (
    "lining_frac",
    "lining_r_residual",
    "proud_frac",
    "intensity_contrast",
    "low_intensity_frac",
    "ring_concentration",
    "theta_breaks",
)
SAFEGUARD_IDS = (
    "surface_support",
    "joint_agreement",
    "ring_coverage_min",
)
CONTRACT = "staggered-quality-proxy-v1"
BACKEND = "staggered_quality"
PROXY_ID = "staggered_quality_v1"
DEFAULT_TUNE = Path("data/development/1-1/grok/tune")
PROUD_RADIUS_M = 0.10
PROUD_RESIDUAL_M = 0.005
SURFACE_BAND_M = 0.05
SURFACE_SUPPORT_M = 0.005
PROUD_SAMPLE = 25_000
SURFACE_SAMPLE = 25_000
JOINT_JUMP_R_M = 0.003
JOINT_JUMP_INTENSITY = 50.0


def measure_from_arrays(
    pred: np.ndarray,
    radius: np.ndarray,
    *,
    h: np.ndarray | None = None,
    theta: np.ndarray | None = None,
    rings: np.ndarray | None = None,
    intensity: np.ndarray | None = None,
) -> dict[str, dict[str, float]]:
    pred = np.asarray(pred)
    radius = np.asarray(radius, dtype=np.float64)
    n = len(pred)
    if n == 0:
        raise ValueError("empty_cloud")
    if intensity is None:
        raise ValueError("intensity_required")
    intensity = np.asarray(intensity, dtype=np.float64)
    lining = (pred >= 1) & (pred <= 6)
    lining_count = int(lining.sum())
    surface = _independent_surface(h, theta, radius)
    on_surface = np.abs(radius - surface) <= SURFACE_SUPPORT_M
    residual = (
        float(np.median(np.abs(radius[lining] - surface[lining])))
        if lining_count
        else 0.0
    )
    proud = _proud_fraction(h, theta, radius, lining) if lining_count else 0.0
    intensity_contrast, low_intensity_frac, intensity_floor = _intensity_features(
        intensity, lining, on_surface
    )
    features = {
        "lining_frac": lining_count / n,
        "lining_r_residual": residual,
        "proud_frac": proud,
        "intensity_contrast": intensity_contrast,
        "low_intensity_frac": low_intensity_frac,
        "ring_concentration": _ring_concentration(pred, rings, lining),
        "theta_breaks": _theta_breaks(pred, theta, rings, lining),
    }
    safeguards = {
        "surface_support": (
            float(on_surface[lining].mean()) if lining_count else 0.0
        ),
        "joint_agreement": _joint_agreement(
            pred, theta, rings, lining, radius, intensity
        ),
        "ring_coverage_min": _ring_coverage_min(rings, lining, on_surface),
    }
    return {
        "features": {key: float(features[key]) for key in FEATURE_IDS},
        "safeguards": {key: float(safeguards[key]) for key in SAFEGUARD_IDS},
        "intensity_floor": float(intensity_floor),
    }


def features_from_arrays(
    pred: np.ndarray,
    radius: np.ndarray,
    *,
    h: np.ndarray | None = None,
    theta: np.ndarray | None = None,
    rings: np.ndarray | None = None,
    intensity: np.ndarray | None = None,
) -> dict[str, float]:
    return measure_from_arrays(
        pred,
        radius,
        h=h,
        theta=theta,
        rings=rings,
        intensity=intensity,
    )["features"]


def measure_from_final_csv(path: Path) -> dict[str, dict[str, float]]:
    path = Path(path)
    header = pd.read_csv(path, nrows=0).columns.tolist()
    if "intensity" not in header:
        raise ValueError(f"intensity_missing:{path}")
    needed = ["pred", "r", "intensity"]
    optional = [name for name in ("h", "theta", "pred_ring") if name in header]
    frame = pd.read_csv(path, usecols=needed + optional)
    return measure_from_arrays(
        frame["pred"].to_numpy(),
        frame["r"].to_numpy(dtype=np.float64),
        h=frame["h"].to_numpy(dtype=np.float64) if "h" in frame.columns else None,
        theta=frame["theta"].to_numpy(dtype=np.float64) if "theta" in frame.columns else None,
        rings=frame["pred_ring"].to_numpy() if "pred_ring" in frame.columns else None,
        intensity=frame["intensity"].to_numpy(dtype=np.float64),
    )


def features_from_final_csv(path: Path) -> dict[str, float]:
    return measure_from_final_csv(path)["features"]


def write_arm_measurement(tune_root: Path, arm_name: str) -> dict[str, dict[str, float]]:
    tune_root = Path(tune_root)
    final_csv = tune_root / arm_name / "final.csv"
    record = measure_from_final_csv(final_csv)
    cache_dir = tune_root / "_quality_features"
    cache_dir.mkdir(parents=True, exist_ok=True)
    (cache_dir / f"{arm_name}.json").write_text(json.dumps(record, indent=2) + "\n")
    return record


def _cache_is_current(payload: dict) -> bool:
    features = payload.get("features")
    safeguards = payload.get("safeguards")
    if not isinstance(features, dict) or not isinstance(safeguards, dict):
        return False
    if "intensity_floor" not in payload:
        return False
    return set(features) == set(FEATURE_IDS) and set(safeguards) == set(SAFEGUARD_IDS)


def _independent_surface(
    h: np.ndarray | None,
    theta: np.ndarray | None,
    radius: np.ndarray,
) -> np.ndarray:
    radius = np.asarray(radius, dtype=np.float64)
    if h is None or theta is None:
        mode = float(np.median(radius))
        return np.full(len(radius), mode)
    bins = max(20, min(200, len(radius) // 5000 + 20))
    counts, edges = np.histogram(radius, bins=bins)
    mode = float(0.5 * (edges[int(np.argmax(counts))] + edges[int(np.argmax(counts)) + 1]))
    near = np.flatnonzero(np.abs(radius - mode) <= SURFACE_BAND_M)
    if near.size == 0:
        near = np.arange(len(radius))
    if near.size > SURFACE_SAMPLE:
        rng = np.random.default_rng(0)
        near = np.sort(rng.choice(near, size=SURFACE_SAMPLE, replace=False))
    period = float(2 * np.pi * mode)
    xy = np.column_stack([h[near], theta[near]])
    stacked = np.vstack(
        [
            xy,
            np.column_stack([xy[:, 0], xy[:, 1] + period]),
            np.column_stack([xy[:, 0], xy[:, 1] - period]),
        ]
    )
    values = np.concatenate([radius[near], radius[near], radius[near]])
    tree = cKDTree(stacked)
    query = np.column_stack([h, theta])
    surface = np.empty(len(radius), dtype=np.float64)
    for start in range(0, len(radius), 256):
        stop = min(start + 256, len(radius))
        batches = tree.query_ball_point(query[start:stop], PROUD_RADIUS_M, return_sorted=False)
        for offset, found in enumerate(batches):
            index = start + offset
            if not found:
                surface[index] = mode
                continue
            ids = np.fromiter(found, dtype=np.int64, count=len(found))
            surface[index] = float(np.median(values[ids]))
    return surface


def _proud_fraction(
    h: np.ndarray | None,
    theta: np.ndarray | None,
    radius: np.ndarray,
    lining: np.ndarray,
) -> float:
    if h is None or theta is None:
        return 0.0
    idx = np.flatnonzero(lining)
    if len(idx) == 0:
        return 0.0
    if len(idx) > PROUD_SAMPLE:
        rng = np.random.default_rng(0)
        idx = np.sort(rng.choice(idx, size=PROUD_SAMPLE, replace=False))
    period = float(2 * np.pi * np.median(radius[idx]))
    xy = np.column_stack([h[idx], theta[idx]])
    stacked = np.vstack(
        [
            xy,
            np.column_stack([xy[:, 0], xy[:, 1] + period]),
            np.column_stack([xy[:, 0], xy[:, 1] - period]),
        ]
    )
    values = np.concatenate([radius[idx], radius[idx], radius[idx]])
    tree = cKDTree(stacked)
    count = len(idx)
    lining_radius = radius[idx]
    proud = 0
    for start in range(0, count, 256):
        stop = min(start + 256, count)
        batches = tree.query_ball_point(xy[start:stop], PROUD_RADIUS_M, return_sorted=False)
        for offset, found in enumerate(batches):
            index = start + offset
            if len(found) <= 1:
                continue
            ids = np.fromiter(found, dtype=np.int64, count=len(found))
            keep = (ids != index) & (ids != index + count) & (ids != index + 2 * count)
            if not keep.any():
                continue
            if lining_radius[index] - float(np.median(values[ids[keep]])) > PROUD_RESIDUAL_M:
                proud += 1
    return proud / count


def _intensity_features(
    intensity: np.ndarray,
    lining: np.ndarray,
    on_surface: np.ndarray,
) -> tuple[float, float, float]:
    lining_on = lining & on_surface
    lining_off = lining & ~on_surface
    if lining_on.any() and lining_off.any():
        contrast = float(
            np.median(intensity[lining_on]) - np.median(intensity[lining_off])
        )
    else:
        contrast = 0.0
    supported = on_surface
    if not supported.any():
        return contrast, 0.0, 0.0
    cutoff = float(np.percentile(intensity[supported], 10))
    if not lining.any():
        return contrast, 0.0, cutoff
    return contrast, float((intensity[lining] < cutoff).mean()), cutoff


def _ring_concentration(
    pred: np.ndarray,
    rings: np.ndarray | None,
    lining: np.ndarray,
) -> float:
    if rings is None:
        return 0.0
    shares = []
    for ring_id in np.unique(rings[lining]):
        mask = lining & (rings == ring_id)
        if not mask.any():
            continue
        counts = np.bincount(pred[mask].astype(int), minlength=7)[1:7]
        total = int(counts.sum())
        if total == 0:
            continue
        shares.append(float(counts.max() / total))
    return float(mean(shares)) if shares else 0.0


def _theta_breaks(
    pred: np.ndarray,
    theta: np.ndarray | None,
    rings: np.ndarray | None,
    lining: np.ndarray,
) -> float:
    if theta is None or rings is None:
        return 0.0
    changes = 0
    points = 0
    for ring_id in np.unique(rings[lining]):
        mask = lining & (rings == ring_id)
        if int(mask.sum()) < 2:
            continue
        order = np.argsort(theta[mask])
        labels = pred[mask][order]
        changes += int(np.sum(labels[1:] != labels[:-1]))
        points += int(labels.size)
    return changes / points if points else 0.0


def _joint_agreement(
    pred: np.ndarray,
    theta: np.ndarray | None,
    rings: np.ndarray | None,
    lining: np.ndarray,
    radius: np.ndarray,
    intensity: np.ndarray,
) -> float:
    if theta is None or rings is None:
        return 0.0
    agreed = 0
    total = 0
    for ring_id in np.unique(rings[lining]):
        mask = lining & (rings == ring_id)
        if int(mask.sum()) < 2:
            continue
        order = np.argsort(theta[mask])
        labels = pred[mask][order]
        radii = radius[mask][order]
        intens = intensity[mask][order]
        breaks = np.flatnonzero(labels[1:] != labels[:-1])
        for index in breaks:
            jump_r = abs(float(radii[index + 1] - radii[index])) >= JOINT_JUMP_R_M
            jump_i = abs(float(intens[index + 1] - intens[index])) >= JOINT_JUMP_INTENSITY
            if jump_r or jump_i:
                agreed += 1
            total += 1
    return agreed / total if total else 0.0


def _ring_coverage_min(
    rings: np.ndarray | None,
    lining: np.ndarray,
    on_surface: np.ndarray,
) -> float:
    if rings is None:
        return 0.0
    ratios = []
    for ring_id in np.unique(rings):
        if int(ring_id) < 0:
            continue
        ring = rings == ring_id
        supported = int((ring & on_surface).sum())
        if supported == 0:
            continue
        ratios.append(float((ring & lining).sum()) / supported)
    return float(min(ratios)) if ratios else 0.0


def _read_miou(tune_root: Path, name: str) -> float:
    result = tune_root / f"{name}_result.json"
    if result.is_file():
        value = float(json.loads(result.read_text())["mIoU"])
    else:
        text = (tune_root / name / "evaluation" / "performance.md").read_text()
        value = next(
            float(line.split(":")[-1]) for line in text.splitlines() if "Mean IoU" in line
        )
    if not 0.0 <= value <= 1.0:
        raise ValueError(f"invalid_miou:{name}")
    return value


def iter_tune_roots(development_case: Path | None = None) -> list[Path]:
    root = Path(development_case or "data/development/1-1")
    if not root.is_dir():
        return []
    return sorted(
        path / "tune"
        for path in root.iterdir()
        if path.is_dir() and (path / "tune").is_dir()
    )


def _load_measurements_from_tune(
    tune_root: Path,
    *,
    run_id_prefix: str | None = None,
) -> list[dict]:
    tune_root = Path(tune_root)
    cache_dir = tune_root / "_quality_features"
    cache_dir.mkdir(parents=True, exist_ok=True)
    records = []
    for arm in sorted(
        path
        for path in tune_root.iterdir()
        if path.is_dir() and path.name not in {"params", "_quality_features"}
    ):
        final_csv = arm / "final.csv"
        if not final_csv.is_file():
            continue
        cache = cache_dir / f"{arm.name}.json"
        payload = None
        if cache.is_file():
            payload = json.loads(cache.read_text())
            if not _cache_is_current(payload):
                payload = None
        if payload is None:
            try:
                payload = measure_from_final_csv(final_csv)
            except ValueError as exc:
                if "intensity_missing" in str(exc):
                    continue
                raise
            cache.write_text(json.dumps(payload, indent=2) + "\n")
        run_id = arm.name if not run_id_prefix else f"{run_id_prefix}/{arm.name}"
        records.append(
            {
                "run_id": run_id,
                "features": {key: float(payload["features"][key]) for key in FEATURE_IDS},
                "safeguards": {
                    key: float(payload["safeguards"][key]) for key in SAFEGUARD_IDS
                },
                "mIoU": _read_miou(tune_root, arm.name),
            }
        )
    return records


def load_quality_measurements(
    tune_root: Path | None = None,
    tune_roots: list[Path] | None = None,
) -> list[dict]:
    if tune_roots is None:
        roots = [Path(tune_root or DEFAULT_TUNE)]
        prefix = False
    else:
        roots = [Path(path) for path in tune_roots]
        prefix = len(roots) > 1
    records: list[dict] = []
    for root in roots:
        model_name = root.parent.name
        records.extend(
            _load_measurements_from_tune(
                root,
                run_id_prefix=model_name if prefix else None,
            )
        )
    if len(records) < 2:
        raise ValueError("insufficient_quality_rows")
    return records


def load_quality_rows(
    tune_root: Path | None = None,
    tune_roots: list[Path] | None = None,
) -> tuple[DevelopmentRow, ...]:
    records = load_quality_measurements(tune_root=tune_root, tune_roots=tune_roots)
    return tuple(
        DevelopmentRow(
            "1-1",
            "1-1",
            record["run_id"],
            tuple((key, float(record["features"][key])) for key in FEATURE_IDS),
            float(record["mIoU"]),
            False,
        )
        for record in records
    )


def fit_quality_proxy(rows: tuple[DevelopmentRow, ...] | None = None) -> FrozenProxy:
    fitted_rows = rows if rows is not None else load_quality_rows()
    return fit_proxy(
        fitted_rows,
        FEATURE_IDS,
        proxy_id=PROXY_ID,
        evidence_contract_digest=CONTRACT,
        backend=BACKEND,
    )


def leave_one_arm_out_mae(
    rows: tuple[DevelopmentRow, ...],
    contract: str = CONTRACT,
    backend: str = BACKEND,
) -> float | None:
    errors = []
    for held in rows:
        train = tuple(row for row in rows if row.run_id != held.run_id)
        if len(train) < 2:
            continue
        fitted = fit_quality_proxy(train)
        pred = fitted.predict(dict(held.features), contract, backend)
        errors.append(abs(pred - held.final_miou))
    if not errors:
        return None
    return float(mean(errors))


def quality_proxy_record(
    rows: tuple[DevelopmentRow, ...] | None = None,
    proxy: FrozenProxy | None = None,
    row_roots: list[Path] | None = None,
    measurements: list[dict] | None = None,
) -> dict:
    if measurements is None:
        measurements = load_quality_measurements(
            tune_roots=[Path(path) for path in row_roots]
            if row_roots is not None
            else ([Path(DEFAULT_TUNE)] if rows is None else None)
        ) if row_roots is not None or rows is None else None
    fitted_rows = rows if rows is not None else load_quality_rows(
        tune_roots=[Path(path) for path in row_roots] if row_roots is not None else None
    )
    if measurements is None:
        measurements = [
            {
                "run_id": row.run_id,
                "features": dict(row.features),
                "safeguards": {key: 0.0 for key in SAFEGUARD_IDS},
                "mIoU": row.final_miou,
            }
            for row in fitted_rows
        ]
    fitted = proxy or fit_quality_proxy(fitted_rows)
    scores = [
        fitted.predict(dict(row.features), CONTRACT, BACKEND) for row in fitted_rows
    ]
    best = max(range(len(fitted_rows)), key=lambda index: scores[index])
    loo = leave_one_arm_out_mae(fitted_rows)
    if loo is None:
        loo = float(
            mean(abs(score - row.final_miou) for score, row in zip(scores, fitted_rows))
        )
    roots = []
    for path in row_roots or [DEFAULT_TUNE]:
        path = Path(path)
        try:
            roots.append(str(path.resolve().relative_to(Path.cwd().resolve())))
        except ValueError:
            roots.append(str(path))
    by_id = {record["run_id"]: record for record in measurements}
    arm_records = []
    for row, score in zip(fitted_rows, scores):
        payload = by_id.get(row.run_id, {})
        arm_records.append(
            {
                "run_id": row.run_id,
                "features": {
                    key: float(dict(row.features)[key]) for key in FEATURE_IDS
                },
                "safeguards": {
                    key: float(payload.get("safeguards", {}).get(key, 0.0))
                    for key in SAFEGUARD_IDS
                },
                "mIoU": float(row.final_miou),
                "proxy_score": float(score),
            }
        )
    return {
        "proxy_id": fitted.proxy_id,
        "target": "final_3d_semantic_miou",
        "status": "development_fit_pending",
        "scope": {
            "family": "staggered",
            "scan": "data/scans/1-1.txt",
            "case_id": "1-1",
            "group_id": "1-1",
            "rows": roots if len(roots) > 1 else roots[0],
        },
        "feature_ids": list(fitted.feature_ids),
        "safeguard_ids": list(SAFEGUARD_IDS),
        "centres": list(fitted.centres),
        "scales": list(fitted.scales),
        "weights": list(fitted.weights),
        "intercept": fitted.intercept,
        "evidence_contract_digest": fitted.evidence_contract_digest,
        "backend": fitted.backend,
        "validation_receipt": fitted.validation_receipt,
        "fit_rows_digest": fitted.fit_rows_digest,
        "n_rows": len(fitted_rows),
        "in_sample_mae": float(
            mean(abs(score - row.final_miou) for score, row in zip(scores, fitted_rows))
        ),
        "leave_one_arm_out_mae": loo,
        "best_run_id": fitted_rows[best].run_id,
        "best_observed_miou": fitted_rows[best].final_miou,
        "best_proxy_score": scores[best],
        "equation": "clip(intercept + sum(weight_i * (x_i - centre_i) / scale_i), 0, 1)",
        "arms": arm_records,
        "notes": (
            "Quality proxy fitted on GT-free measurements of final.csv from "
            + ", ".join(roots)
            + ". Score features only enter fit_proxy. "
            "surface_support, joint_agreement, and ring_coverage_min are validity "
            "checks stored per arm and are not score inputs. "
            "Arms without intensity are dropped. "
            "Ground truth is the training target only. "
            "In-sample and leave-one-arm-out MAE are still one scan. "
            "Leave-one-arm-out is not an unseen tunnel. "
            "Not a released proxy. Not accepted wisdom."
        ),
    }


def write_quality_proxy(
    path: Path | None = None,
    tune_root: Path | None = None,
    development_case: Path | None = None,
) -> Path:
    out = Path(path or "dikw/wisdom/staggered_quality_proxy.json")
    if tune_root is not None:
        roots = [Path(tune_root)]
    else:
        roots = iter_tune_roots(development_case) or [DEFAULT_TUNE]
    measurements = load_quality_measurements(tune_roots=roots)
    rows = tuple(
        DevelopmentRow(
            "1-1",
            "1-1",
            record["run_id"],
            tuple((key, float(record["features"][key])) for key in FEATURE_IDS),
            float(record["mIoU"]),
            False,
        )
        for record in measurements
    )
    record = quality_proxy_record(rows, row_roots=roots, measurements=measurements)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(record, indent=2) + "\n")
    return out


def maybe_write_quality_proxy(
    path: Path | None = None,
    development_case: Path | None = None,
) -> tuple[Path, bool]:
    out = Path(path or "dikw/wisdom/staggered_quality_proxy.json")
    roots = iter_tune_roots(development_case)
    if not roots:
        return out, False
    try:
        measurements = load_quality_measurements(tune_roots=roots)
    except ValueError as exc:
        if "insufficient_quality_rows" in str(exc):
            return out, False
        raise
    rows = tuple(
        DevelopmentRow(
            "1-1",
            "1-1",
            record["run_id"],
            tuple((key, float(record["features"][key])) for key in FEATURE_IDS),
            float(record["mIoU"]),
            False,
        )
        for record in measurements
    )
    record = quality_proxy_record(rows, row_roots=roots, measurements=measurements)
    if out.is_file():
        existing = json.loads(out.read_text())
        if existing.get("fit_rows_digest") == record["fit_rows_digest"]:
            return out, False
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(record, indent=2) + "\n")
    return out, True
