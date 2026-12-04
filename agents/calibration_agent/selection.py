from __future__ import annotations

import numpy as np
import pandas as pd
from scipy.stats import spearmanr
from sklearn.linear_model import LinearRegression

from calibration_agent.metrics import PQ_METRICS, RATE_METRICS, SC_METRICS


def _spearman_abs(x: np.ndarray, y: np.ndarray) -> float:
    if len(x) < 3:
        return 0.0
    if np.allclose(x, x[0]) or np.allclose(y, y[0]):
        return 0.0
    rho, _ = spearmanr(x, y)
    if not np.isfinite(rho):
        return 0.0
    return float(abs(rho))


def _spearman_signed(x: np.ndarray, y: np.ndarray) -> float:
    if len(x) < 3:
        return 0.0
    if np.allclose(x, x[0]) or np.allclose(y, y[0]):
        return 0.0
    rho, _ = spearmanr(x, y)
    if not np.isfinite(rho):
        return 0.0
    return float(rho)


def family_abs_spearman(frame: pd.DataFrame, metric: str) -> dict[str, float]:
    out: dict[str, float] = {}
    for family in sorted(frame["family"].unique()):
        sub = frame[frame["family"] == family]
        out[str(family)] = _spearman_abs(
            sub[metric].to_numpy(dtype=float),
            sub["mIoU"].to_numpy(dtype=float),
        )
    return out


def mean_abs_spearman(frame: pd.DataFrame, metrics: list[str]) -> dict[str, float]:
    out: dict[str, float] = {}
    for metric in metrics:
        vals = list(family_abs_spearman(frame, metric).values())
        out[metric] = float(np.mean(vals)) if vals else 0.0
    return out


def observable_metrics(
    frame: pd.DataFrame,
    metrics: list[str],
    *,
    min_families: int = 2,
    std_floor: float = 1e-12,
) -> list[str]:
    kept: list[str] = []
    for metric in metrics:
        varying = 0
        for _, sub in frame.groupby("family"):
            if float(sub[metric].std(ddof=0)) > std_floor:
                varying += 1
        if varying >= min_families:
            kept.append(metric)
    return kept


def associated_metrics(
    frame: pd.DataFrame,
    metrics: list[str],
    *,
    mean_floor: float = 0.5,
    family_floor: float = 0.4,
) -> list[str]:
    means = mean_abs_spearman(frame, metrics)
    kept: list[str] = []
    for metric in metrics:
        if means[metric] <= mean_floor:
            continue
        per_family = family_abs_spearman(frame, metric)
        if any(value <= family_floor for value in per_family.values()):
            continue
        kept.append(metric)
    return kept


def select_group(
    frame: pd.DataFrame,
    metrics: list[str],
    *,
    mean_floor: float = 0.5,
    family_floor: float = 0.4,
    red_floor: float = 0.7,
    min_families: int = 2,
) -> list[str]:
    observable = observable_metrics(frame, metrics, min_families=min_families)
    associated = associated_metrics(
        frame,
        observable,
        mean_floor=mean_floor,
        family_floor=family_floor,
    )
    means = mean_abs_spearman(frame, associated)
    candidates = sorted(associated, key=lambda metric: (-means[metric], metric))
    selected: list[str] = []
    for metric in candidates:
        redundant = False
        for kept in selected:
            rho = _spearman_abs(
                frame[metric].to_numpy(dtype=float),
                frame[kept].to_numpy(dtype=float),
            )
            if rho >= red_floor:
                redundant = True
                break
        if not redundant:
            selected.append(metric)
    return selected


def _pq_names(metrics: list[str]) -> list[str]:
    pq = set(PQ_METRICS)
    return [metric for metric in metrics if metric in pq]


def _sc_names(metrics: list[str]) -> list[str]:
    sc = set(SC_METRICS)
    return [metric for metric in metrics if metric in sc]


def ensure_pq_guard(frame: pd.DataFrame, pq: list[str]) -> list[str]:
    """Keep at least one PQ metric so preprocessing can be gated early."""
    if pq:
        return list(pq)
    observable = observable_metrics(frame, list(PQ_METRICS))
    if not observable:
        raise RuntimeError("no_observable_pq_for_preprocess_guard")
    means = mean_abs_spearman(frame, observable)
    best = sorted(observable, key=lambda metric: (-means[metric], metric))[0]
    return [best]


def compact_proxy_metrics(frame: pd.DataFrame) -> list[str]:
    pq = ensure_pq_guard(frame, select_group(frame, list(PQ_METRICS)))
    sc_pool = [metric for metric in SC_METRICS if metric in RATE_METRICS]
    sc = select_group(frame, sc_pool)
    return pq + sc


def usable_group_metrics(frame: pd.DataFrame, metrics: list[str]) -> list[str]:
    return select_group(frame, metrics)


def proxy_sets(frame: pd.DataFrame, compact: list[str]) -> dict[str, list[str]]:
    pq = usable_group_metrics(frame, list(PQ_METRICS))
    if not pq:
        pq = ensure_pq_guard(frame, [])
    sc = usable_group_metrics(frame, list(SC_METRICS))
    return {
        "pq_only": pq,
        "sc_only": sc,
        "full": pq + sc,
        "compact": list(compact),
    }


# Additive PQ does not beat SC-only: retention modulates how SC maps to mIoU.
# Any set that mixes PQ and SC is therefore scored with main effects plus PQ×SC.
ACCEPTANCE_BASELINES = ("pq_only", "sc_only", "full")


def design_matrix_terms(frame: pd.DataFrame, cols: list[str]) -> list[str]:
    """Term names in the same order as design_matrix columns."""
    if not cols:
        return []
    use = [col for col in cols if float(frame[col].std(ddof=0)) > 1e-12]
    if not use:
        return []
    terms = list(use)
    pq = _pq_names(use)
    sc = _sc_names(use)
    if pq and sc:
        terms.extend(f"{p}*{s}" for p in pq for s in sc)
    return terms


def design_matrix(frame: pd.DataFrame, cols: list[str]) -> np.ndarray:
    """Build the regression matrix for a metric set.

    PQ-only and SC-only stay additive. PQ+SC sets add every pq_i * sc_j term so
    preprocessing quality can change the SC→mIoU slopes.
    """
    if not cols:
        return np.zeros((len(frame), 0), dtype=float)
    use = [col for col in cols if float(frame[col].std(ddof=0)) > 1e-12]
    if not use:
        return np.zeros((len(frame), 0), dtype=float)
    base = frame[use].to_numpy(dtype=float)
    pq = _pq_names(use)
    sc = _sc_names(use)
    if not pq or not sc:
        return base
    interactions = [
        frame[p].to_numpy(dtype=float) * frame[s].to_numpy(dtype=float)
        for p in pq
        for s in sc
    ]
    return np.column_stack([base, *interactions])


def fit_compact_formula(
    frame: pd.DataFrame,
    cols: list[str] | None = None,
    *,
    decimals: int = 6,
) -> dict:
    """Fit one OLS equation on all rows for the compact feature set.

    Returns raw-scale intercept/slopes (no standardization), the equation string,
    and in-sample Spearman / clipped MAE of the frozen predictor.
    """
    if cols is None:
        cols = compact_proxy_metrics(frame)
    terms = design_matrix_terms(frame, cols)
    x = design_matrix(frame, cols)
    y = frame["mIoU"].to_numpy(dtype=float)
    if x.shape[1] == 0 or len(frame) == 0:
        raise RuntimeError("compact_formula_empty_design")
    model = LinearRegression()
    model.fit(x, y)
    intercept = float(model.intercept_)
    coefs = {
        term: float(coef) for term, coef in zip(terms, model.coef_, strict=True)
    }
    pred = model.predict(x)
    rho = _spearman_signed(pred, y)
    mae = float(np.mean(np.abs(np.clip(pred, 0.0, 1.0) - y)))
    parts = [f"{intercept:.{decimals}f}"]
    for term, coef in coefs.items():
        sign = "+" if coef >= 0 else "-"
        parts.append(f"{sign} {abs(coef):.{decimals}f}*{term}")
    equation = "y_hat = " + " ".join(parts)
    return {
        "metrics": list(cols),
        "terms": terms,
        "intercept": round(intercept, decimals),
        "coefficients": {term: round(coef, decimals) for term, coef in coefs.items()},
        "equation": equation,
        "in_sample": {
            "spearman": float(rho),
            "mae": float(mae),
            "n_rows": int(len(frame)),
        },
    }


def leave_one_family_out(
    frame: pd.DataFrame,
) -> dict[str, dict[str, dict[str, float]]]:
    compact = compact_proxy_metrics(frame)
    sets = proxy_sets(frame, compact)
    families = sorted(frame["family"].unique())
    scores: dict[str, dict[str, dict[str, float]]] = {name: {} for name in sets}
    for held in families:
        train = frame[frame["family"] != held]
        test = frame[frame["family"] == held]
        y_train = train["mIoU"].to_numpy(dtype=float)
        y_test = test["mIoU"].to_numpy(dtype=float)
        for name, cols in sets.items():
            x_train = design_matrix(train, cols)
            x_test = design_matrix(test, cols)
            if x_train.shape[1] == 0:
                pred = np.full(len(test), float(y_train.mean()))
            else:
                model = LinearRegression()
                model.fit(x_train, y_train)
                pred = model.predict(x_test)
            rho = _spearman_signed(pred, y_test)
            mae = float(np.mean(np.abs(np.clip(pred, 0.0, 1.0) - y_test)))
            scores[name][held] = {"spearman": rho, "mae": mae}
    return scores


def mean_lofo_scores(
    lofo: dict[str, dict[str, dict[str, float]]],
) -> dict[str, dict[str, float]]:
    out: dict[str, dict[str, float]] = {}
    for name, per_family in lofo.items():
        rhos = [row["spearman"] for row in per_family.values()]
        maes = [row["mae"] for row in per_family.values()]
        out[name] = {
            "spearman": float(np.mean(rhos)) if rhos else 0.0,
            "mae": float(np.mean(maes)) if maes else 0.0,
            "n_metrics": 0,
        }
    return out


def compact_beats_baselines(
    means: dict[str, dict[str, float]],
    *,
    compact_metrics: list[str] | None = None,
    baselines: tuple[str, ...] = ACCEPTANCE_BASELINES,
) -> tuple[bool, list[str]]:
    compact = means["compact"]
    failures: list[str] = []
    if compact_metrics is not None and not _pq_names(compact_metrics):
        failures.append("missing_pq_preprocess_guard")
    if compact_metrics is not None and not _sc_names(compact_metrics):
        failures.append("missing_sc_stage_signal")
    for name in baselines:
        other = means[name]
        if compact["spearman"] + 1e-12 < other["spearman"]:
            failures.append(
                f"spearman_below_{name}:{compact['spearman']:.3f}<{other['spearman']:.3f}"
            )
        if compact["mae"] - 1e-12 > other["mae"]:
            failures.append(
                f"mae_above_{name}:{compact['mae']:.3f}>{other['mae']:.3f}"
            )
    return (len(failures) == 0), failures
