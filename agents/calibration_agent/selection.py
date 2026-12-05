from __future__ import annotations

import numpy as np
import pandas as pd
from scipy.stats import spearmanr
from sklearn.linear_model import LinearRegression, QuantileRegressor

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


def _formula_from_model(
    cols: list[str],
    terms: list[str],
    intercept: float,
    coefs: dict[str, float],
    pred: np.ndarray,
    y: np.ndarray,
    *,
    decimals: int = 6,
    model_name: str = "OLS with PQ×SC interactions",
) -> dict:
    parts = [f"{intercept:.{decimals}f}"]
    for term, coef in coefs.items():
        sign = "+" if coef >= 0 else "-"
        parts.append(f"{sign} {abs(coef):.{decimals}f}*{term}")
    clipped = np.clip(pred, 0.0, 1.0)
    return {
        "metrics": list(cols),
        "model": model_name,
        "terms": terms,
        "intercept": round(float(intercept), decimals),
        "coefficients": {
            term: round(float(coef), decimals) for term, coef in coefs.items()
        },
        "equation": "y_hat = " + " ".join(parts),
        "in_sample": {
            "spearman": _spearman_signed(clipped, y),
            "mae": float(np.mean(np.abs(clipped - y))),
            "n_rows": int(len(y)),
        },
    }


def fit_compact_formula(
    frame: pd.DataFrame,
    cols: list[str] | None = None,
    *,
    decimals: int = 6,
    loss: str = "squared",
) -> dict:
    """Fit one equation on all rows for the compact feature set.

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
    if loss == "squared":
        model = LinearRegression()
        model.fit(x, y)
        model_name = "OLS with PQ×SC interactions"
    elif loss == "absolute":
        model = QuantileRegressor(quantile=0.5, alpha=0.0, solver="highs")
        model.fit(x, y)
        model_name = "LAD with PQ×SC interactions"
    else:
        raise ValueError(f"unknown_loss:{loss}")
    intercept = float(model.intercept_)
    coefs = {
        term: float(coef) for term, coef in zip(terms, model.coef_, strict=True)
    }
    pred = model.predict(x)
    return _formula_from_model(
        cols,
        terms,
        intercept,
        coefs,
        pred,
        y,
        decimals=decimals,
        model_name=model_name,
    )


def _fit_predict(
    x_train: np.ndarray,
    y_train: np.ndarray,
    x_test: np.ndarray,
    *,
    loss: str = "squared",
) -> np.ndarray:
    if x_train.shape[1] == 0:
        return np.full(len(x_test), float(np.mean(y_train)))
    if loss == "squared":
        model = LinearRegression()
        model.fit(x_train, y_train)
        return model.predict(x_test)
    if loss == "absolute":
        # Median regression = least absolute deviation.
        model = QuantileRegressor(quantile=0.5, alpha=0.0, solver="highs")
        model.fit(x_train, y_train)
        return model.predict(x_test)
    raise ValueError(f"unknown_loss:{loss}")


def _clip_scores(pred: np.ndarray, y: np.ndarray) -> dict[str, float]:
    clipped = np.clip(pred, 0.0, 1.0)
    return {
        "spearman": _spearman_signed(clipped, y),
        "mae": float(np.mean(np.abs(clipped - y))),
        "bias": float(np.mean(clipped - y)),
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
            pred = _fit_predict(x_train, y_train, x_test, loss="squared")
            row = _clip_scores(pred, y_test)
            scores[name][held] = {
                "spearman": row["spearman"],
                "mae": row["mae"],
            }
    return scores


def fit_family_formulas(
    frame: pd.DataFrame,
    cols: list[str] | None = None,
    *,
    decimals: int = 6,
) -> dict[str, dict]:
    """One interaction OLS per family. Family is known at score time."""
    if cols is None:
        cols = compact_proxy_metrics(frame)
    out: dict[str, dict] = {}
    for family, sub in frame.groupby("family"):
        out[str(family)] = fit_compact_formula(sub, cols, decimals=decimals)
    return out


def predict_family_formula(
    features: dict[str, float],
    family: str,
    family_fits: dict[str, dict],
) -> float:
    """Score features with the frozen family formula. Does not read mIoU."""
    key = (family or "").strip().lower()
    if key not in family_fits:
        raise KeyError(f"family_formula_missing:{family}")
    fit = family_fits[key]
    y = float(fit["intercept"])
    for term, coef in (fit.get("coefficients") or {}).items():
        if "*" in term:
            left, right = term.split("*", 1)
            value = float(features[left]) * float(features[right])
        else:
            value = float(features[term])
        y += float(coef) * value
    return float(np.clip(y, 0.0, 1.0))


def lofo_compact_candidate(
    frame: pd.DataFrame,
    cols: list[str],
    *,
    loss: str = "squared",
) -> dict[str, dict[str, float]]:
    """Leave-one-family-out scores for one compact design and loss."""
    families = sorted(frame["family"].unique())
    per_family: dict[str, dict[str, float]] = {}
    for held in families:
        train = frame[frame["family"] != held]
        test = frame[frame["family"] == held]
        pred = _fit_predict(
            design_matrix(train, cols),
            train["mIoU"].to_numpy(dtype=float),
            design_matrix(test, cols),
            loss=loss,
        )
        per_family[str(held)] = _clip_scores(
            pred, test["mIoU"].to_numpy(dtype=float)
        )
    rhos = [row["spearman"] for row in per_family.values()]
    maes = [row["mae"] for row in per_family.values()]
    biases = [row["bias"] for row in per_family.values()]
    return {
        "per_family": per_family,
        "mean": {
            "spearman": float(np.mean(rhos)) if rhos else 0.0,
            "mae": float(np.mean(maes)) if maes else 0.0,
            "bias": float(np.mean(biases)) if biases else 0.0,
        },
    }


def lofo_family_specific(
    frame: pd.DataFrame,
    cols: list[str],
) -> dict[str, dict[str, float]]:
    """LOFO for per-family models.

    Held-out family F has no own training rows, so F is scored with the pooled
    interaction OLS trained on the other families. Family-specific fits are
    still reported in-sample via fit_family_formulas.
    """
    return lofo_compact_candidate(frame, cols, loss="squared")


def residual_by_family(
    frame: pd.DataFrame,
    cols: list[str],
    *,
    loss: str = "squared",
) -> dict[str, dict[str, float]]:
    """In-sample clipped residual summary after one fit on all rows."""
    x = design_matrix(frame, cols)
    y = frame["mIoU"].to_numpy(dtype=float)
    pred = _fit_predict(x, y, x, loss=loss)
    clipped = np.clip(pred, 0.0, 1.0)
    out: dict[str, dict[str, float]] = {}
    for family, sub in frame.assign(_pred=clipped).groupby("family"):
        resid = sub["_pred"].to_numpy(dtype=float) - sub["mIoU"].to_numpy(
            dtype=float
        )
        out[str(family)] = {
            "n": int(len(sub)),
            "bias": float(np.mean(resid)),
            "mae": float(np.mean(np.abs(resid))),
        }
    overall = clipped - y
    out["overall"] = {
        "n": int(len(frame)),
        "bias": float(np.mean(overall)),
        "mae": float(np.mean(np.abs(overall))),
    }
    return out


def audit_compact_level(
    frame: pd.DataFrame,
    cols: list[str] | None = None,
) -> dict:
    """Compare pooled OLS, pooled LAD, and family-specific interaction fits."""
    if cols is None:
        cols = compact_proxy_metrics(frame)
    pooled = lofo_compact_candidate(frame, cols, loss="squared")
    lad = lofo_compact_candidate(frame, cols, loss="absolute")
    family = lofo_family_specific(frame, cols)
    family_fits = fit_family_formulas(frame, cols)
    return {
        "metrics": list(cols),
        "candidates": {
            "pooled_ols": {
                "lofo": pooled,
                "in_sample_residual": residual_by_family(
                    frame, cols, loss="squared"
                ),
                "formula": fit_compact_formula(frame, cols),
            },
            "pooled_lad": {
                "lofo": lad,
                "in_sample_residual": residual_by_family(
                    frame, cols, loss="absolute"
                ),
            },
            "family_ols": {
                "lofo": family,
                "formulas": family_fits,
                "note": (
                    "LOFO for a held-out family uses the pooled OLS on the other "
                    "families; family formulas are for in-family scoring only."
                ),
            },
        },
    }


def should_replace_formula(
    baseline: dict[str, float],
    candidate: dict[str, float],
    *,
    spearman_eps: float = 1e-12,
    mae_eps: float = 1e-12,
) -> bool:
    """Keep rule: replace only if MAE falls and Spearman does not fall."""
    if float(candidate["mae"]) + mae_eps >= float(baseline["mae"]):
        return False
    if float(candidate["spearman"]) + spearman_eps < float(baseline["spearman"]):
        return False
    return True


def choose_level_formula(
    frame: pd.DataFrame,
    audit: dict,
    *,
    baseline_lofo: dict[str, float] | None = None,
) -> dict:
    """Pick a replacement formula from the level audit, or keep pooled OLS."""
    cols = list(audit["metrics"])
    pooled = audit["candidates"]["pooled_ols"]
    baseline = dict(baseline_lofo or pooled["lofo"]["mean"])
    best_name = "pooled_ols"
    best_mean = pooled["lofo"]["mean"]
    best_formula = pooled["formula"]
    lad_mean = audit["candidates"]["pooled_lad"]["lofo"]["mean"]
    if should_replace_formula(baseline, lad_mean) and should_replace_formula(
        best_mean, lad_mean
    ):
        best_name = "pooled_lad"
        best_mean = lad_mean
        best_formula = fit_compact_formula(frame, cols, loss="absolute")
    family_mean = audit["candidates"]["family_ols"]["lofo"]["mean"]
    # Family LOFO equals pooled LOFO by construction for the held-out family.
    if should_replace_formula(baseline, family_mean) and should_replace_formula(
        best_mean, family_mean
    ):
        best_name = "family_ols"
        best_mean = family_mean
        best_formula = {
            "metrics": cols,
            "model": "per-family OLS with PQ×SC interactions",
            "formulas": audit["candidates"]["family_ols"]["formulas"],
        }
    replaced = best_name != "pooled_ols"
    if not replaced:
        return {
            "replaced": False,
            "winner": "pooled_ols",
            "formula": pooled["formula"],
            "lofo": pooled["lofo"]["mean"],
            "reason": (
                "No candidate improved LOFO clipped MAE without losing Spearman; "
                "kept published pooled OLS."
            ),
        }
    return {
        "replaced": True,
        "winner": best_name,
        "formula": best_formula,
        "lofo": best_mean,
        "reason": f"Selected {best_name} by LOFO keep rule.",
    }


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
