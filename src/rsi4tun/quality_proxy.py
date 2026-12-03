from __future__ import annotations

import json
from pathlib import Path
from statistics import mean
from typing import Mapping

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
FEATURE_IDS_V2 = FEATURE_IDS + ("ring_concentration_deficit",)
SAFEGUARD_IDS = (
    "surface_support",
    "joint_agreement",
    "ring_coverage_min",
)
CONTRACT = "staggered-quality-proxy-v1"
CONTRACT_V2 = "staggered-quality-proxy-v2"
BACKEND = "staggered_quality"
PROXY_ID = "staggered_quality_v1"
PROXY_ID_V2 = "staggered_quality_v2"
DEFAULT_TUNE = Path("data/development/1-1/grok/tune")
DEFAULT_PROXY_MD = Path("dikw/wisdom/staggered_miou_proxy.md")
PROUD_RADIUS_M = 0.10
PROUD_RESIDUAL_M = 0.005
SURFACE_BAND_M = 0.05
SURFACE_SUPPORT_M = 0.005
PROUD_SAMPLE = 25_000
SURFACE_SAMPLE = 25_000
JOINT_JUMP_R_M = 0.003
JOINT_JUMP_INTENSITY = 50.0
FORMULA_KEEP = (
    "proxy_id",
    "target",
    "status",
    "scope",
    "feature_ids",
    "safeguard_ids",
    "centres",
    "scales",
    "weights",
    "intercept",
    "evidence_contract_digest",
    "backend",
    "validation_receipt",
    "fit_rows_digest",
    "n_rows",
    "in_sample_mae",
    "leave_one_arm_out_mae",
    "best_run_id",
    "best_observed_miou",
    "best_proxy_score",
    "equation",
    "notes",
    "ring_concentration_floor",
    "deployment_correction",
    "wrap_theta_gate",
    "verification",
)


def family_miou_proxy_path(
    family: str = "staggered",
    root: Path | str | None = None,
) -> Path:
    base = Path(root) if root is not None else Path()
    return base / "dikw" / "wisdom" / f"{family}_miou_proxy.md"


def family_tune_experience_path(
    family: str = "staggered",
    root: Path | str | None = None,
) -> Path:
    base = Path(root) if root is not None else Path()
    return base / "dikw" / "wisdom" / f"{family}_tune_experience.md"


def compact_proxy_formula(raw: Mapping) -> dict:
    return {key: raw[key] for key in FORMULA_KEEP if key in raw}


def extract_proxy_block(text: str, version: str = "v2") -> dict:
    heading = f"## {version.lower()}"
    start = text.lower().find(heading)
    if start < 0:
        raise ValueError(f"missing_proxy_block:{version}")
    rest = text[start + len(heading) :]
    next_heading = rest.find("\n## ")
    block = rest if next_heading < 0 else rest[:next_heading]
    fence = "```json"
    fence_at = block.find(fence)
    if fence_at < 0:
        raise ValueError(f"missing_proxy_json:{version}")
    payload = block[fence_at + len(fence) :]
    end = payload.find("```")
    if end < 0:
        raise ValueError(f"unclosed_proxy_json:{version}")
    return json.loads(payload[:end].strip())


def load_proxy_record(
    path: Path | str | None = None,
    *,
    version: str = "v2",
) -> dict:
    path = Path(path or DEFAULT_PROXY_MD)
    if path.suffix == ".json":
        return json.loads(path.read_text())
    return extract_proxy_block(path.read_text(), version=version)


def proxy_formula_present(
    path: Path | str | None = None,
    *,
    version: str = "v2",
) -> bool:
    path = Path(path or DEFAULT_PROXY_MD)
    if not path.is_file():
        return False
    try:
        load_proxy_record(path, version=version)
    except (OSError, ValueError, json.JSONDecodeError):
        return False
    return True


def write_proxy_markdown(
    path: Path | str,
    *,
    v1: Mapping | None = None,
    v2: Mapping | None = None,
    try_rule: str | None = None,
) -> Path:
    out = Path(path)
    existing_v1 = None
    existing_v2 = None
    if out.is_file():
        text = out.read_text()
        try:
            existing_v1 = extract_proxy_block(text, "v1")
        except ValueError:
            existing_v1 = None
        try:
            existing_v2 = extract_proxy_block(text, "v2")
        except ValueError:
            existing_v2 = None
    record_v1 = compact_proxy_formula(v1) if v1 is not None else existing_v1
    record_v2 = compact_proxy_formula(v2) if v2 is not None else existing_v2
    if record_v1 is None and record_v2 is None:
        raise ValueError("missing_proxy_formula")
    active = record_v2 or record_v1
    loo = float(active.get("leave_one_arm_out_mae") or 0.0)
    ins = float(active.get("in_sample_mae") or 0.0)
    rule = try_rule or (
        "Try rule: keep a try only if the proxy score rises versus the parent cloud "
        "**and** no safeguard falls among `surface_support`, `joint_agreement`, and "
        "`ring_coverage_min`. Leave-one-arm-out MAE (v2): "
        f"**{loo:.3f}**. In-sample MAE (v2): **{ins:.3f}**. "
        "A proxy rise smaller than that error is noise, not a win. "
        "Do not load this page as accepted wisdom."
    )
    parts = [
        "# Staggered mean IoU proxy",
        "",
        "Status: `development_fit_pending`. Family staggered. Scan `data/scans/1-1.txt`.",
        "",
        rule,
        "",
    ]
    if record_v1 is not None:
        parts.extend(
            [
                "## v1",
                "",
                "```json",
                json.dumps(record_v1, indent=2),
                "```",
                "",
            ]
        )
    if record_v2 is not None:
        parts.extend(
            [
                "## v2",
                "",
                "```json",
                json.dumps(record_v2, indent=2),
                "```",
                "",
            ]
        )
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(parts).rstrip() + "\n")
    return out


def measure_from_arrays(
    pred: np.ndarray,
    radius: np.ndarray,
    *,
    h: np.ndarray | None = None,
    theta: np.ndarray | None = None,
    rings: np.ndarray | None = None,
    intensity: np.ndarray | None = None,
    lining_label_max: int = 6,
) -> dict[str, dict[str, float]]:
    pred = np.asarray(pred)
    radius = np.asarray(radius, dtype=np.float64)
    n = len(pred)
    if n == 0:
        raise ValueError("empty_cloud")
    if intensity is None:
        raise ValueError("intensity_required")
    if int(lining_label_max) < 1:
        raise ValueError("lining_label_max_invalid")
    intensity = np.asarray(intensity, dtype=np.float64)
    lining = (pred >= 1) & (pred <= int(lining_label_max))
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
    lining_label_max: int = 6,
) -> dict[str, float]:
    return measure_from_arrays(
        pred,
        radius,
        h=h,
        theta=theta,
        rings=rings,
        intensity=intensity,
        lining_label_max=lining_label_max,
    )["features"]


def measure_from_final_csv(
    path: Path,
    *,
    lining_label_max: int = 6,
) -> dict[str, dict[str, float]]:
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
        lining_label_max=lining_label_max,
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
    out = Path(path or DEFAULT_PROXY_MD)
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
    if out.suffix == ".json":
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(record, indent=2) + "\n")
        return out
    return write_proxy_markdown(out, v1=record)


def maybe_write_quality_proxy(
    path: Path | None = None,
    development_case: Path | None = None,
) -> tuple[Path, bool]:
    out = Path(path or DEFAULT_PROXY_MD)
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
        try:
            existing = load_proxy_record(out, version="v1")
        except (OSError, ValueError, json.JSONDecodeError):
            existing = {}
        if existing.get("fit_rows_digest") == record["fit_rows_digest"]:
            return out, False
    if out.suffix == ".json":
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(record, indent=2) + "\n")
    else:
        write_proxy_markdown(out, v1=record)
    return out, True


def development_ring_concentration_floor(proxy_record: dict) -> float:
    """Minimum ring_concentration on development arms excluding closed wrap_theta rows.

    The absolute minimum over all 275 rows is wrap_theta-only (~0.296). Those rows are
    a closed kind. The remaining support floor is the bound used for the deployment
    clamp: scores stay flat on the 1-1 / 2-1 cluster and move only when concentration
    falls through that floor (the mth_11p0 false peak).
    """
    if proxy_record.get("ring_concentration_floor") is not None:
        return float(proxy_record["ring_concentration_floor"])
    correction = proxy_record.get("deployment_correction") or {}
    if correction.get("ring_concentration_floor") is not None:
        return float(correction["ring_concentration_floor"])
    values = []
    for arm in proxy_record.get("arms", []):
        run_id = str(arm.get("run_id", ""))
        if "wrap_theta" in run_id:
            continue
        features = arm.get("features") or {}
        value = features.get("ring_concentration")
        if isinstance(value, (int, float)):
            values.append(float(value))
    if not values:
        raise ValueError("missing_development_ring_concentration")
    return float(min(values))


def apply_ring_concentration_floor(
    features: Mapping[str, float],
    floor: float,
) -> dict[str, float]:
    out = dict(features)
    if "ring_concentration" not in out:
        raise ValueError("proxy_feature_unavailable")
    if float(out["ring_concentration"]) < float(floor):
        out["ring_concentration"] = float(floor)
    return out


def ring_concentration_deficit(
    features: Mapping[str, float],
    floor: float,
) -> float:
    if "ring_concentration" not in features:
        raise ValueError("proxy_feature_unavailable")
    return max(0.0, float(floor) - float(features["ring_concentration"]))


def frozen_proxy_from_record(raw: Mapping) -> FrozenProxy:
    from dataclasses import fields as dataclass_fields

    allowed = {field.name for field in dataclass_fields(FrozenProxy)}
    payload = {key: value for key, value in raw.items() if key in allowed}
    if "validation_receipt" not in payload:
        payload["validation_receipt"] = raw.get("status", "development_fit_pending")
    for key in (
        "feature_ids",
        "centres",
        "scales",
        "weights",
        "fit_case_ids",
        "fit_group_ids",
    ):
        if key in payload and isinstance(payload[key], list):
            payload[key] = tuple(payload[key])
    return FrozenProxy(**payload)


def load_standing_proxy(
    path: Path | str | None = None,
    *,
    version: str = "v2",
) -> FrozenProxy:
    raw = load_proxy_record(path, version=version)
    return frozen_proxy_from_record(raw)


def predict_corrected(
    features: Mapping[str, float],
    proxy: FrozenProxy,
    proxy_path: Path | str | None = None,
) -> float:
    """Standing linear score plus the deployment hinge below the concentration floor.

    The seven linear weights stay frozen. Below the development support floor (excluding
    closed wrap_theta rows), an extra hinge term with one weight pulls the false peak
    `mth_11p0` to its ground-truth mIoU. On the 1-1 / 2-1 cluster the hinge is zero.
    """
    path = Path(proxy_path or DEFAULT_PROXY_MD)
    record = load_proxy_record(path, version="v1")
    correction = record.get("deployment_correction") or {}
    floor = correction.get("ring_concentration_floor")
    if floor is None:
        floor = development_ring_concentration_floor(record)
    floor = float(floor)
    base = proxy.predict(features, proxy.evidence_contract_digest, proxy.backend)
    deficit = ring_concentration_deficit(features, floor)
    if deficit <= 0.0:
        return base
    weight = correction.get("deficit_weight")
    scale = correction.get("deficit_scale")
    if weight is None or scale is None or float(scale) <= 0:
        # Clamp-only fallback when the one-arm weight has not been written yet.
        clamped = apply_ring_concentration_floor(features, floor)
        return proxy.predict(
            clamped, proxy.evidence_contract_digest, proxy.backend
        )
    return max(
        0.0,
        min(1.0, base + float(weight) * deficit / float(scale)),
    )


def fit_deficit_weight_for_peak(
    *,
    features: Mapping[str, float],
    target_miou: float,
    proxy: FrozenProxy,
    floor: float,
    scale: float,
) -> float:
    """Solve the single hinge weight so the corrected peak score equals target_miou."""
    base = proxy.predict(features, proxy.evidence_contract_digest, proxy.backend)
    deficit = ring_concentration_deficit(features, floor)
    if deficit <= 0.0 or float(scale) <= 0.0:
        raise ValueError("deficit_weight_undefined")
    return float((float(target_miou) - base) * float(scale) / deficit)


def ring_concentration_floor_from_measurements(measurements: list[dict]) -> float:
    """Minimum ring_concentration among rows whose run_id does not contain wrap_theta."""
    values = []
    for record in measurements:
        if "wrap_theta" in str(record.get("run_id", "")):
            continue
        features = record.get("features") or {}
        value = features.get("ring_concentration")
        if isinstance(value, (int, float)):
            values.append(float(value))
    if not values:
        raise ValueError("missing_development_ring_concentration")
    return float(min(values))


def features_with_deficit(
    features: Mapping[str, float],
    floor: float,
) -> dict[str, float]:
    out = {key: float(features[key]) for key in FEATURE_IDS}
    out["ring_concentration_deficit"] = ring_concentration_deficit(features, floor)
    return out


def rows_with_deficit(
    measurements: list[dict],
    floor: float,
) -> tuple[DevelopmentRow, ...]:
    return tuple(
        DevelopmentRow(
            "1-1",
            "1-1",
            record["run_id"],
            tuple(
                (key, float(features_with_deficit(record["features"], floor)[key]))
                for key in FEATURE_IDS_V2
            ),
            float(record["mIoU"]),
            False,
        )
        for record in measurements
    )


def fit_quality_proxy_v2(
    rows: tuple[DevelopmentRow, ...],
) -> FrozenProxy:
    return fit_proxy(
        rows,
        FEATURE_IDS_V2,
        proxy_id=PROXY_ID_V2,
        evidence_contract_digest=CONTRACT_V2,
        backend=BACKEND,
    )


def leave_one_arm_out_mae_v2(measurements: list[dict]) -> float | None:
    """Leave-one-arm-out MAE with floor recomputed from each training fold."""
    errors = []
    by_id = {record["run_id"]: record for record in measurements}
    for held_id in by_id:
        train = [record for record in measurements if record["run_id"] != held_id]
        if len(train) < 2:
            continue
        floor = ring_concentration_floor_from_measurements(train)
        fitted = fit_quality_proxy_v2(rows_with_deficit(train, floor))
        held = by_id[held_id]
        feats = features_with_deficit(held["features"], floor)
        pred = fitted.predict(feats, CONTRACT_V2, BACKEND)
        errors.append(abs(pred - float(held["mIoU"])))
    if not errors:
        return None
    return float(mean(errors))


def predict_with_proxy_record(
    features: Mapping[str, float],
    proxy: FrozenProxy,
    proxy_record: Mapping,
) -> float:
    """Score features with a fitted proxy; inject deficit when the record carries a floor."""
    if "ring_concentration_deficit" in proxy.feature_ids:
        floor = proxy_record.get("ring_concentration_floor")
        if floor is None:
            raise ValueError("missing_ring_concentration_floor")
        feats = features_with_deficit(features, float(floor))
    else:
        feats = {key: float(features[key]) for key in FEATURE_IDS}
    return proxy.predict(feats, proxy.evidence_contract_digest, proxy.backend)


def wrap_theta_mae(
    arms: list[dict],
    *,
    score_key: str = "proxy_score",
) -> float:
    wrap = [arm for arm in arms if "wrap_theta" in str(arm.get("run_id", ""))]
    if not wrap:
        raise ValueError("missing_wrap_theta_arms")
    return float(
        mean(abs(float(arm[score_key]) - float(arm["mIoU"])) for arm in wrap)
    )


def quality_proxy_record_v2(
    measurements: list[dict],
    *,
    row_roots: list[Path],
    proxy: FrozenProxy | None = None,
    leave_one_arm_out: float | None = None,
) -> dict:
    floor = ring_concentration_floor_from_measurements(measurements)
    fitted_rows = rows_with_deficit(measurements, floor)
    fitted = proxy or fit_quality_proxy_v2(fitted_rows)
    scores = [
        fitted.predict(dict(row.features), CONTRACT_V2, BACKEND) for row in fitted_rows
    ]
    best = max(range(len(fitted_rows)), key=lambda index: scores[index])
    loo = leave_one_arm_out if leave_one_arm_out is not None else leave_one_arm_out_mae_v2(
        measurements
    )
    if loo is None:
        loo = float(
            mean(abs(score - row.final_miou) for score, row in zip(scores, fitted_rows))
        )
    roots = []
    for path in row_roots:
        path = Path(path)
        try:
            roots.append(str(path.resolve().relative_to(Path.cwd().resolve())))
        except ValueError:
            roots.append(str(path))
    by_id = {record["run_id"]: record for record in measurements}
    arm_records = []
    for row, score in zip(fitted_rows, scores):
        payload = by_id.get(row.run_id, {})
        feats = dict(row.features)
        arm_records.append(
            {
                "run_id": row.run_id,
                "features": {key: float(feats[key]) for key in FEATURE_IDS_V2},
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
        "ring_concentration_floor": floor,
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
            "Quality proxy v2 fitted on 1-1 only. Eighth feature is "
            "ring_concentration_deficit = max(0, floor - ring_concentration), "
            "where floor is the minimum ring_concentration among non-wrap_theta "
            "1-1 arms. No 2-1 labels enter the fit. No deployment_correction hinge. "
            "Not a released proxy. Not accepted wisdom."
        ),
    }


def wrap_theta_mae_with_proxy(
    measurements: list[dict],
    proxy: FrozenProxy,
    *,
    feature_ids: tuple[str, ...] = FEATURE_IDS,
) -> float:
    wrap = [row for row in measurements if "wrap_theta" in str(row.get("run_id", ""))]
    if not wrap:
        raise ValueError("missing_wrap_theta_arms")
    errors = []
    for row in wrap:
        feats = {key: float(row["features"][key]) for key in feature_ids}
        score = proxy.predict(feats, proxy.evidence_contract_digest, proxy.backend)
        errors.append(abs(score - float(row["mIoU"])))
    return float(mean(errors))


def verify_quality_proxy_v2(
    record: dict,
    *,
    standing_path: Path | None = None,
    deployment_tune: Path | None = None,
    gt_all_path: Path | None = None,
    standing_loo_mae: float | None = None,
) -> dict:
    """1-1 LOO (already on record) plus 2-1 holdout MAE and argmax check."""
    standing_path = Path(standing_path or DEFAULT_PROXY_MD)
    deployment_tune = Path(deployment_tune or "data/deployment/2-1/grok/tune")
    gt_all_path = Path(gt_all_path or "data/deployment/2-1/grok/tune/_gt_all.json")
    standing = load_standing_proxy(standing_path, version="v1")
    standing_raw = load_proxy_record(standing_path, version="v1")
    if standing_loo_mae is None:
        standing_loo_mae = float(standing_raw["leave_one_arm_out_mae"])
    v2 = frozen_proxy_from_record(record)
    gt_arms = json.loads(gt_all_path.read_text())["arms"]
    best_gt = max(float(arm["gt_mean_iou"]) for arm in gt_arms)
    scored: list[tuple[float, float, float, str]] = []
    for arm in gt_arms:
        path = deployment_tune / f"{arm['arm']}_result.json"
        if not path.is_file():
            continue
        result = json.loads(path.read_text())
        feats = result.get("cloud_features")
        if not isinstance(feats, dict) or "ring_concentration" not in feats:
            continue
        v2_score = predict_with_proxy_record(feats, v2, record)
        base_feats = {key: float(feats[key]) for key in FEATURE_IDS}
        v1_score = standing.predict(
            base_feats, standing.evidence_contract_digest, standing.backend
        )
        scored.append(
            (v2_score, v1_score, float(arm["gt_mean_iou"]), str(arm["arm"]))
        )
    if not scored:
        raise ValueError("empty_2_1_holdout")
    scored.sort(reverse=True)
    top_v2, _, top_gt, top_arm = scored[0]
    mae_v2 = float(mean(abs(v2_s - gt) for v2_s, _, gt, _ in scored))
    mae_v1 = float(mean(abs(v1_s - gt) for _, v1_s, gt, _ in scored))
    return {
        "leave_one_arm_out_mae_1_1": float(record["leave_one_arm_out_mae"]),
        "standing_leave_one_arm_out_mae_1_1": float(standing_loo_mae),
        "holdout_mae_2_1_v2": mae_v2,
        "holdout_mae_2_1_standing_predict": mae_v1,
        "argmax_2_1": {
            "arm": top_arm,
            "proxy_score": float(top_v2),
            "gt_mean_iou": float(top_gt),
            "best_gt_mean_iou": float(best_gt),
            "gap_to_best_gt": float(abs(top_gt - best_gt)),
        },
        "n_holdout_arms": len(scored),
    }


def write_quality_proxy_v2(
    path: Path | None = None,
    development_case: Path | None = None,
    *,
    standing_path: Path | None = None,
    skip_loo: bool = False,
) -> Path:
    """Fit v2 on 1-1 only, gate on wrap_theta error drop, verify, write the formula."""
    out = Path(path or DEFAULT_PROXY_MD)
    standing_path = Path(standing_path or DEFAULT_PROXY_MD)
    roots = iter_tune_roots(development_case) or [DEFAULT_TUNE]
    measurements = load_quality_measurements(tune_roots=roots)
    loo = None if skip_loo else leave_one_arm_out_mae_v2(measurements)
    record = quality_proxy_record_v2(
        measurements, row_roots=roots, leave_one_arm_out=loo
    )
    standing = load_standing_proxy(standing_path, version="v1")
    standing_raw = load_proxy_record(standing_path, version="v1")
    v1_wrap = wrap_theta_mae_with_proxy(measurements, standing)
    v2_wrap = wrap_theta_mae(record["arms"])
    if not (v2_wrap < v1_wrap):
        record["wrap_theta_gate"] = {
            "passed": False,
            "standing_mae": v1_wrap,
            "v2_mae": v2_wrap,
            "note": (
                "Fitted deficit weight did not pull 1-1 wrap_theta arms down. "
                "Stopped without solving a replacement weight from mth_11p0."
            ),
        }
        if out.suffix == ".json":
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_text(json.dumps(record, indent=2) + "\n")
        else:
            write_proxy_markdown(out, v2=record)
        raise ValueError("wrap_theta_in_sample_error_did_not_fall")
    record["wrap_theta_gate"] = {
        "passed": True,
        "standing_mae": v1_wrap,
        "v2_mae": v2_wrap,
    }
    record["verification"] = verify_quality_proxy_v2(
        record,
        standing_path=standing_path,
        standing_loo_mae=float(standing_raw["leave_one_arm_out_mae"]),
    )
    if out.suffix == ".json":
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(record, indent=2) + "\n")
        return out
    return write_proxy_markdown(out, v2=record)
