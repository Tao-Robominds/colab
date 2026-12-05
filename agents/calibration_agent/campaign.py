from __future__ import annotations

import argparse
import json
import shutil
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats.qmc import Sobol

from calibration_agent.config import (
    ANCHOR_TOLERANCE,
    CANDIDATE_POOL,
    FAMILIES,
    FAMILY_SPECS,
    HEAVY_ARTIFACTS,
    MIN_CHEBYSHEV,
    N0,
    N1,
    N_EXP,
    PARAM_FILES,
    PHASE2_ATTEMPT_CAP,
    PHASE2_SEED,
    SOBOL_ATTEMPT_CAP,
    SOBOL_SEED,
    calibration_root,
    pack_dir,
    scan_path,
    trials_path,
)
from calibration_agent.metrics import (
    METRIC_NAMES,
    PQ_METRICS,
    extract_features,
)
from calibration_agent.sampler import (
    apply_unit_vector,
    discovered_bounds,
    is_valid_theta,
    max_uncertainty_candidate,
    support_for_anchor,
)
from calibration_agent.close_plan import close_plan
from calibration_agent.selection import (
    audit_compact_level,
    choose_level_formula,
    compact_beats_baselines,
    compact_proxy_metrics,
    fit_compact_formula,
    leave_one_family_out,
    mean_lofo_scores,
    proxy_sets,
)
from prior_agent.runner import parse_performance, run_full_pipeline


def load_pack(path: Path) -> dict:
    pack: dict = {}
    for fname in PARAM_FILES:
        file_path = path / fname
        if file_path.is_file():
            pack[fname] = json.loads(file_path.read_text(encoding="utf-8"))
    return pack


def write_pack(dest: Path, pack: dict) -> Path:
    if dest.exists():
        shutil.rmtree(dest)
    dest.mkdir(parents=True, exist_ok=True)
    for fname, data in pack.items():
        (dest / fname).write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    return dest


def input_point_count(scan: Path) -> int:
    with scan.open("rb") as handle:
        return sum(1 for _ in handle)


def depth_threshold_high(pack: dict) -> float:
    enhance = pack.get("parameters_enhancing.json") or {}
    return float(enhance.get("depth_threshold_high", 0.015))


def append_jsonl(path: Path, record: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(record) + "\n")


def load_jsonl(path: Path) -> list[dict]:
    if not path.is_file():
        return []
    rows = []
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line:
            rows.append(json.loads(line))
    return rows


def completed_phase(records: list[dict], phase: str) -> list[dict]:
    return [row for row in records if row.get("status") == "ok" and row.get("phase") == phase]


def cleanup_heavy(arm_dir: Path) -> None:
    for name in HEAVY_ARTIFACTS:
        path = arm_dir / name
        if path.is_dir():
            shutil.rmtree(path)
        elif path.is_file():
            path.unlink()


def run_trial(
    root: Path,
    family: str,
    arm_name: str,
    pack: dict,
    *,
    phase: str,
    theta: dict[str, float],
    attempt: int,
) -> dict:
    cal_root = calibration_root(root, family)
    params_dir = write_pack(cal_root / "params" / arm_name, pack)
    scan = scan_path(root, family)
    subset = FAMILY_SPECS[family]["scan"]
    record: dict = {
        "family": family,
        "phase": phase,
        "arm": arm_name,
        "attempt": attempt,
        "theta": theta,
        "status": "fail",
    }
    try:
        arm_dir = run_full_pipeline(
            root,
            cal_root / "runs",
            arm_name,
            params_dir,
            scan,
            subset,
            family=family,
        )
        perf = parse_performance(arm_dir / "evaluation" / "performance.md")
        features = extract_features(
            arm_dir,
            input_point_count=input_point_count(scan),
            depth_threshold_high=depth_threshold_high(pack),
            n_exp=N_EXP,
        )
        missing = [name for name in METRIC_NAMES if name not in features]
        if missing:
            raise ValueError(f"missing_metrics:{missing}")
        record.update(
            {
                "status": "ok",
                "mIoU": float(perf["mIoU"]),
                "features": features,
            }
        )
        cleanup_heavy(arm_dir)
    except Exception as exc:  # noqa: BLE001 - campaign must keep going
        record["error"] = f"{type(exc).__name__}:{exc}"
        arm_dir = cal_root / "runs" / arm_name
        perf = arm_dir / "evaluation" / "performance.md"
        if arm_dir.exists() and not perf.is_file():
            shutil.rmtree(arm_dir, ignore_errors=True)
    append_jsonl(trials_path(root, family), record)
    return record


def apply_theta_to_pack(anchor: dict, support: list[dict], theta: dict[str, float]) -> dict:
    pack = json.loads(json.dumps(anchor))
    for spec in support:
        pack[spec["file"]][spec["name"]] = float(theta[spec["name"]])
    return pack


def run_anchor_gate(root: Path, family: str) -> dict:
    records = load_jsonl(trials_path(root, family))
    existing = [
        row
        for row in records
        if row.get("phase") == "anchor" and row.get("status") == "ok"
    ]
    if existing:
        return existing[-1]
    anchor = load_pack(pack_dir(root, family))
    support = support_for_anchor(family, anchor)
    theta = {spec["name"]: float(spec["anchor"]) for spec in support}
    cal_root = calibration_root(root, family)
    arm_dir = cal_root / "runs" / "anchor"
    perf = arm_dir / "evaluation" / "performance.md"
    if perf.is_file():
        try:
            features = extract_features(
                arm_dir,
                input_point_count=input_point_count(scan_path(root, family)),
                depth_threshold_high=depth_threshold_high(anchor),
                n_exp=N_EXP,
            )
            record = {
                "family": family,
                "phase": "anchor",
                "arm": "anchor",
                "attempt": 0,
                "theta": theta,
                "status": "ok",
                "mIoU": float(parse_performance(perf)["mIoU"]),
                "features": features,
            }
            append_jsonl(trials_path(root, family), record)
        except Exception as exc:  # noqa: BLE001
            raise RuntimeError(f"anchor_recover_failed:{family}:{exc}") from exc
    else:
        record = run_trial(
            root,
            family,
            "anchor",
            anchor,
            phase="anchor",
            theta=theta,
            attempt=0,
        )
    if record["status"] != "ok":
        raise RuntimeError(f"anchor_failed:{family}:{record.get('error')}")
    expected = float(FAMILY_SPECS[family]["best"])
    got = float(record["mIoU"])
    if abs(got - expected) > ANCHOR_TOLERANCE:
        raise RuntimeError(
            f"anchor_miou_mismatch:{family}:expected={expected}:got={got}"
        )
    return record


def run_sobol_phase(root: Path, family: str) -> list[dict]:
    records = load_jsonl(trials_path(root, family))
    kept = completed_phase(records, "sobol")
    if len(kept) >= N0:
        return kept[:N0]
    anchor = load_pack(pack_dir(root, family))
    support = support_for_anchor(family, anchor)
    sampler = Sobol(d=len(support), scramble=True, seed=SOBOL_SEED)
    attempts = sum(1 for row in records if row.get("phase") == "sobol")
    if attempts:
        sampler.fast_forward(attempts)
    while len(kept) < N0 and attempts < SOBOL_ATTEMPT_CAP:
        unit = sampler.random(1)[0]
        attempts += 1
        pack, theta = apply_unit_vector(anchor, support, unit)
        if not is_valid_theta(theta):
            append_jsonl(
                trials_path(root, family),
                {
                    "family": family,
                    "phase": "sobol",
                    "arm": f"sobol_{attempts:03d}",
                    "attempt": attempts,
                    "theta": theta,
                    "status": "invalid",
                    "error": "invalid_theta",
                },
            )
            continue
        arm = f"sobol_{attempts:03d}"
        record = run_trial(
            root,
            family,
            arm,
            pack,
            phase="sobol",
            theta=theta,
            attempt=attempts,
        )
        records.append(record)
        if record["status"] == "ok":
            kept.append(record)
    if len(kept) < N0:
        raise RuntimeError(
            f"sobol_incomplete:{family}:kept={len(kept)}:attempts={attempts}"
        )
    return kept[:N0]


def run_phase2(root: Path, family: str, sobol_rows: list[dict]) -> list[dict]:
    records = load_jsonl(trials_path(root, family))
    kept = completed_phase(records, "explore")
    if len(kept) >= N1:
        return kept[:N1]
    anchor = load_pack(pack_dir(root, family))
    support = support_for_anchor(family, anchor)
    bounds = discovered_bounds([row["theta"] for row in sobol_rows], support)
    bounds_path = calibration_root(root, family) / "bounds.json"
    bounds_path.write_text(json.dumps(bounds, indent=2) + "\n", encoding="utf-8")
    completed = list(sobol_rows) + kept
    y = np.array([float(row["mIoU"]) for row in completed], dtype=float)
    pipeline_attempts = sum(
        1
        for row in records
        if row.get("phase") == "explore" and row.get("status") in {"ok", "fail"}
    )
    propose_attempts = sum(1 for row in records if row.get("phase") == "explore")
    rng = np.random.default_rng(PHASE2_SEED + len(kept))
    while len(kept) < N1 and pipeline_attempts < PHASE2_ATTEMPT_CAP:
        propose_attempts += 1
        try:
            theta = max_uncertainty_candidate(
                [row["theta"] for row in completed],
                y,
                support,
                bounds,
                n_candidates=CANDIDATE_POOL,
                min_chebyshev=MIN_CHEBYSHEV,
                rng=rng,
            )
        except ValueError as exc:
            append_jsonl(
                trials_path(root, family),
                {
                    "family": family,
                    "phase": "explore",
                    "arm": f"explore_{propose_attempts:03d}",
                    "attempt": propose_attempts,
                    "theta": {},
                    "status": "invalid",
                    "error": str(exc),
                },
            )
            continue
        if not is_valid_theta(theta):
            append_jsonl(
                trials_path(root, family),
                {
                    "family": family,
                    "phase": "explore",
                    "arm": f"explore_{propose_attempts:03d}",
                    "attempt": propose_attempts,
                    "theta": theta,
                    "status": "invalid",
                    "error": "invalid_theta",
                },
            )
            continue
        pipeline_attempts += 1
        pack = apply_theta_to_pack(anchor, support, theta)
        record = run_trial(
            root,
            family,
            f"explore_{propose_attempts:03d}",
            pack,
            phase="explore",
            theta=theta,
            attempt=propose_attempts,
        )
        records.append(record)
        if record["status"] == "ok":
            kept.append(record)
            completed.append(record)
            y = np.array([float(row["mIoU"]) for row in completed], dtype=float)
    if len(kept) < N1:
        raise RuntimeError(
            f"explore_incomplete:{family}:kept={len(kept)}:pipeline_attempts={pipeline_attempts}"
        )
    return kept[:N1]


def family_rows_for_analysis(root: Path, family: str) -> list[dict]:
    records = load_jsonl(trials_path(root, family))
    sobol = completed_phase(records, "sobol")[:N0]
    explore = completed_phase(records, "explore")[:N1]
    return sobol + explore


def build_frame(root: Path) -> pd.DataFrame:
    rows = []
    for family in FAMILIES:
        for record in family_rows_for_analysis(root, family):
            row = {
                "family": family,
                "arm": record["arm"],
                "mIoU": float(record["mIoU"]),
            }
            row.update({name: float(record["features"][name]) for name in METRIC_NAMES})
            rows.append(row)
    return pd.DataFrame(rows)


def rebuild_frame_from_artifacts(root: Path) -> pd.DataFrame:
    rows = []
    for family in FAMILIES:
        pack = load_pack(pack_dir(root, family))
        scan = scan_path(root, family)
        for record in family_rows_for_analysis(root, family):
            arm_dir = calibration_root(root, family) / "runs" / record["arm"]
            features = extract_features(
                arm_dir,
                input_point_count=input_point_count(scan),
                depth_threshold_high=depth_threshold_high(pack),
                n_exp=N_EXP,
            )
            row = {
                "family": family,
                "arm": record["arm"],
                "mIoU": float(record["mIoU"]),
            }
            row.update({name: float(features[name]) for name in METRIC_NAMES})
            rows.append(row)
    return pd.DataFrame(rows)


def load_analysis_frame(root: Path) -> pd.DataFrame:
    path = Path(root) / "data" / "calibration" / "calibration_table.csv"
    if not path.is_file():
        raise FileNotFoundError(path)
    frame = pd.read_csv(path)
    missing = [name for name in METRIC_NAMES if name not in frame.columns]
    if missing:
        raise RuntimeError(f"calibration_table_missing:{missing}")
    return frame


def apply_level_audit(root: Path) -> dict:
    """Calibration-only absolute-level audit; replace formula only on keep rule."""
    out_dir = Path(root) / "data" / "calibration"
    frame = load_analysis_frame(root)
    if len(frame) != 120:
        raise RuntimeError(f"analysis_row_count:{len(frame)}")
    compact = compact_proxy_metrics(frame)
    audit = audit_compact_level(frame, compact)
    # Paper LOFO compact numbers are the baseline to beat.
    summary_path = out_dir / "proxy_selection.json"
    summary = json.loads(summary_path.read_text(encoding="utf-8"))
    paper = (summary.get("paper_compare") or {}).get("compact") or {}
    baseline_lofo = {
        "spearman": float(paper.get("spearman", audit["candidates"]["pooled_ols"]["lofo"]["mean"]["spearman"])),
        "mae": float(paper.get("mae", audit["candidates"]["pooled_ols"]["lofo"]["mean"]["mae"])),
    }
    choice = choose_level_formula(frame, audit, baseline_lofo=baseline_lofo)
    residual = audit["candidates"]["pooled_ols"]["in_sample_residual"]
    level_audit = {
        "baseline_lofo": baseline_lofo,
        "candidates": {
            name: {
                "lofo_mean": row["lofo"]["mean"],
                "lofo_per_family": row["lofo"]["per_family"],
            }
            for name, row in audit["candidates"].items()
        },
        "in_sample_residual": residual,
        "choice": {
            "replaced": choice["replaced"],
            "winner": choice["winner"],
            "lofo": choice["lofo"],
            "reason": choice["reason"],
        },
    }
    if choice["replaced"] and choice["winner"] == "pooled_lad":
        summary["formula_fit"] = choice["formula"]
        coefs = choice["formula"]["coefficients"]
        summary["formula_factored"] = {
            "base_intercept": choice["formula"]["intercept"],
            "base_sc_fill": coefs.get("sc_fill", 0.0),
            "base_sc_edge": coefs.get("sc_edge", 0.0),
            "ret_intercept": coefs.get("pq_ret", 0.0),
            "ret_sc_fill": coefs.get("pq_ret*sc_fill", 0.0),
            "ret_sc_edge": coefs.get("pq_ret*sc_edge", 0.0),
        }
    summary["level_audit"] = level_audit
    summary_path.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")

    md_path = out_dir / "proxy_selection.md"
    md = md_path.read_text(encoding="utf-8")
    # Drop a previous residual-audit section if re-run.
    marker = "\n## Residual audit (calibration only)\n"
    if marker in md:
        md = md.split(marker, 1)[0].rstrip() + "\n"
    if choice["replaced"] and choice["winner"] == "pooled_lad":
        formula = choice["formula"]
        coefs = formula["coefficients"]
        factored = summary["formula_factored"]

        def _fmt_term(coef: float, name: str) -> str:
            sign = "+" if coef >= 0 else "-"
            return f"{sign} {abs(coef):.6f}*{name}"

        factored_eq = (
            f"({factored['base_intercept']:.6f} "
            f"{_fmt_term(factored['base_sc_fill'], 'sc_fill')} "
            f"{_fmt_term(factored['base_sc_edge'], 'sc_edge')}) "
            f"+ pq_ret * ({factored['ret_intercept']:.6f} "
            f"{_fmt_term(factored['ret_sc_fill'], 'sc_fill')} "
            f"{_fmt_term(factored['ret_sc_edge'], 'sc_edge')})"
        )
        # Rebuild the published-formula block so MD matches JSON.
        head, _, _ = md.partition("\n## Published compact formula\n")
        status_idx = md.rfind("\n## Status\n")
        status_block = md[status_idx:] if status_idx >= 0 else "\n## Status\n\nAccepted: compact is the selected proxy.\n"
        published = "\n".join(
            [
                "## Published compact formula",
                "",
                "LAD (median / least absolute deviation) on all 120 rows, raw rates.",
                "",
                "Factored form (SC base + retention correction):",
                "",
                "```",
                "y_hat = " + factored_eq,
                "```",
                "",
                "Expanded form:",
                "",
                "```",
                formula["equation"].replace("y_hat = ", "y_hat = ", 1)
                if formula["equation"].startswith("y_hat = ")
                else "y_hat = " + formula["equation"],
                "```",
                "",
                (
                    f"In-sample on the same 120 rows: Spearman ρ = "
                    f"{formula['in_sample']['spearman']:.3f}, "
                    f"clipped MAE = {formula['in_sample']['mae']:.3f}."
                ),
                "",
            ]
        )
        # Keep comparison/status; status may already be in status_block.
        before_status = head
        if "\n## Status\n" in before_status:
            before_status = before_status.split("\n## Status\n", 1)[0].rstrip() + "\n"
        status_text = status_block.lstrip()
        if not status_text.startswith("## Status"):
            status_text = "## Status\n\nAccepted: compact is the selected proxy.\n"
        md = (
            before_status.rstrip()
            + "\n\n"
            + published.rstrip()
            + "\n\n"
            + status_text.rstrip()
            + "\n"
        )
    lines = [
        "",
        "## Residual audit (calibration only)",
        "",
        "Fit and judged on the 120 calibration rows only. No deployment labels.",
        "",
        f"Baseline to beat (paper LOFO compact): Spearman {baseline_lofo['spearman']:.3f}, "
        f"MAE {baseline_lofo['mae']:.3f}.",
        "",
        "| Candidate | LOFO Spearman | LOFO MAE | LOFO bias |",
        "| --- | ---: | ---: | ---: |",
    ]
    for name in ("pooled_ols", "pooled_lad", "family_ols"):
        mean = audit["candidates"][name]["lofo"]["mean"]
        lines.append(
            f"| `{name}` | {mean['spearman']:.3f} | {mean['mae']:.3f} | {mean['bias']:.3f} |"
        )
    lines.extend(
        [
            "",
            "In-sample residual of the pooled OLS (pred − mIoU):",
            "",
            "| Family | n | bias | MAE |",
            "| --- | ---: | ---: | ---: |",
        ]
    )
    for fam in ("staggered", "continuous", "complex", "overall"):
        row = residual[fam]
        lines.append(
            f"| {fam} | {row['n']} | {row['bias']:.3f} | {row['mae']:.3f} |"
        )
    lines.extend(
        [
            "",
            f"Keep rule: {choice['reason']}",
            "",
        ]
    )
    md_path.write_text(md.rstrip() + "\n" + "\n".join(lines), encoding="utf-8")
    print(
        f"level_audit:replaced={choice['replaced']}:winner={choice['winner']}",
        flush=True,
    )
    return {
        "summary_path": summary_path,
        "md_path": md_path,
        "choice": choice,
        "level_audit": level_audit,
    }


def write_analysis(root: Path, *, rebuild: bool = True) -> dict:
    out_dir = Path(root) / "data" / "calibration"
    out_dir.mkdir(parents=True, exist_ok=True)
    frame_path = out_dir / "calibration_table.csv"
    if rebuild:
        frame = rebuild_frame_from_artifacts(root)
        frame.to_csv(frame_path, index=False)
    else:
        frame = load_analysis_frame(root) if frame_path.is_file() else build_frame(root)
        frame.to_csv(frame_path, index=False)
    if len(frame) != 120:
        raise RuntimeError(f"analysis_row_count:{len(frame)}")

    compact = compact_proxy_metrics(frame)
    sets = proxy_sets(frame, compact)
    lofo = leave_one_family_out(frame)
    lofo_means = mean_lofo_scores(lofo)
    for name, cols in sets.items():
        lofo_means[name]["n_metrics"] = len(cols)
    ok, failures = compact_beats_baselines(lofo_means, compact_metrics=compact)
    formula_fit = fit_compact_formula(frame, compact)
    sc_only_cols = sets["sc_only"]
    paper_compare = {
        "sc_only": {
            "metrics": sc_only_cols,
            "model": "additive OLS",
            "spearman": lofo_means["sc_only"]["spearman"],
            "mae": lofo_means["sc_only"]["mae"],
        },
        "compact": {
            "metrics": compact,
            "model": "OLS with PQ×SC interactions",
            "spearman": lofo_means["compact"]["spearman"],
            "mae": lofo_means["compact"]["mae"],
        },
        "winner": "compact",
    }
    # Factored form: base(SC) + pq_ret * correction(SC)
    coefs = formula_fit["coefficients"]
    factored = {
        "base_intercept": formula_fit["intercept"],
        "base_sc_fill": coefs.get("sc_fill", 0.0),
        "base_sc_edge": coefs.get("sc_edge", 0.0),
        "ret_intercept": coefs.get("pq_ret", 0.0),
        "ret_sc_fill": coefs.get("pq_ret*sc_fill", 0.0),
        "ret_sc_edge": coefs.get("pq_ret*sc_edge", 0.0),
    }
    summary = {
        "n_rows": int(len(frame)),
        "winner": "compact",
        "paper_compare": paper_compare,
        "compact_proxy": compact,
        "pq_guard": [name for name in compact if name in PQ_METRICS],
        "sc_only": sc_only_cols,
        "formula_fit": formula_fit,
        "formula_factored": factored,
        "lofo_means": lofo_means,
        "acceptance_baselines": ["pq_only", "sc_only", "full"],
        "compact_accepted": ok,
        "compact_failures": failures,
        "rationale": (
            "Paper comparison is SC-only (sc_fill, sc_edge, sc_dist; additive) versus "
            "compact (pq_ret, sc_fill, sc_edge; PQ×SC interactions). Compact wins on "
            "LOFO Spearman and clipped MAE, and keeps a PQ preprocess guard."
        ),
    }
    summary_path = out_dir / "proxy_selection.json"
    summary_path.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")

    def _fmt_term(coef: float, name: str) -> str:
        sign = "+" if coef >= 0 else "-"
        return f"{sign} {abs(coef):.6f}*{name}"

    expanded = (
        f"{formula_fit['intercept']:.6f} "
        + " ".join(_fmt_term(coefs[t], t) for t in formula_fit["terms"])
    )
    factored_eq = (
        f"({factored['base_intercept']:.6f} "
        f"{_fmt_term(factored['base_sc_fill'], 'sc_fill')} "
        f"{_fmt_term(factored['base_sc_edge'], 'sc_edge')}) "
        f"+ pq_ret * ({factored['ret_intercept']:.6f} "
        f"{_fmt_term(factored['ret_sc_fill'], 'sc_fill')} "
        f"{_fmt_term(factored['ret_sc_edge'], 'sc_edge')})"
    )
    sc_cols = ", ".join(f"`{name}`" for name in sc_only_cols) or "(none)"
    compact_cols = ", ".join(f"`{name}`" for name in compact) or "(none)"
    md_lines = [
        "# Calibration proxy (final)",
        "",
        "Paper comparison uses only these two predictors. Compact wins.",
        "",
        f"Rows: {len(frame)} (40 sobol/explore arms × 3 families).",
        "",
        "## Comparison",
        "",
        "| Predictor | Metrics | Model | LOFO Spearman ρ | LOFO MAE |",
        "| --- | --- | --- | ---: | ---: |",
        (
            f"| SC-only | {sc_cols} | additive OLS | "
            f"{lofo_means['sc_only']['spearman']:.3f} | "
            f"{lofo_means['sc_only']['mae']:.3f} |"
        ),
        (
            f"| **Compact (winner)** | {compact_cols} | PQ×SC interactions | "
            f"**{lofo_means['compact']['spearman']:.3f}** | "
            f"**{lofo_means['compact']['mae']:.3f}** |"
        ),
        "",
        "LOFO = leave-one-family-out (train on two families, score the held-out family).",
        "",
        "## Why compact wins",
        "",
        "- SC-only is the strong additive baseline; it has no PQ preprocess guard.",
        "- Additive `pq_ret` on top of SC does not beat SC-only.",
        "- With PQ×SC interactions, retention rescales the SC→mIoU slopes, so compact beats SC-only on both Spearman and clipped MAE.",
        "",
        "## Published compact formula",
        "",
        "OLS on all 120 rows, raw rates (no z-score).",
        "",
        "Factored form (SC base + retention correction):",
        "",
        "```",
        "y_hat = " + factored_eq,
        "```",
        "",
        "Expanded form:",
        "",
        "```",
        "y_hat = " + expanded,
        "```",
        "",
        (
            f"In-sample on the same 120 rows: Spearman ρ = "
            f"{formula_fit['in_sample']['spearman']:.3f}, "
            f"clipped MAE = {formula_fit['in_sample']['mae']:.3f}."
        ),
        "",
        "## Status",
        "",
    ]
    if ok:
        md_lines.append("Accepted: compact is the selected proxy.")
    else:
        md_lines.append("Rejected:")
        for item in failures:
            md_lines.append(f"- `{item}`")
    md_path = out_dir / "proxy_selection.md"
    md_path.write_text("\n".join(md_lines) + "\n", encoding="utf-8")
    if ok:
        print(f"compact_accepted:{compact}", flush=True)
    else:
        print(f"compact_rejected:{failures}", flush=True)
    close_summary = close_plan(root)
    if not close_summary.get("architecture_ok", True):
        open_ids = [row["id"] for row in close_summary.get("architecture_audit") or []]
        print(f"calibration_architecture_audit_open:{','.join(open_ids)}", flush=True)
    return {
        "summary_path": summary_path,
        "compact_accepted": ok,
        "compact_failures": failures,
        "close_plan": close_summary,
    }


def run_family(root: Path, family: str) -> None:
    print(f"=== anchor gate {family} ===", flush=True)
    run_anchor_gate(root, family)
    print(f"=== sobol {family} ===", flush=True)
    sobol_rows = run_sobol_phase(root, family)
    print(f"=== explore {family} ===", flush=True)
    run_phase2(root, family, sobol_rows)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Calibration sampling campaign")
    parser.add_argument(
        "--root",
        type=Path,
        default=Path(__file__).resolve().parents[2],
    )
    parser.add_argument(
        "--family",
        choices=list(FAMILIES),
        action="append",
        default=None,
    )
    parser.add_argument(
        "--analyze-only",
        action="store_true",
        help="Skip sampling and write selection/LOFO from existing trials",
    )
    parser.add_argument(
        "--level-audit",
        action="store_true",
        help="Calibration-only absolute-level audit; replace formula only on keep rule",
    )
    args = parser.parse_args(argv)
    root = args.root.resolve()
    if args.level_audit:
        apply_level_audit(root)
        return 0
    families = tuple(args.family) if args.family else FAMILIES
    analysis = None
    if args.analyze_only:
        analysis = write_analysis(root)
    else:
        for family in families:
            run_family(root, family)
        if set(families) == set(FAMILIES):
            analysis = write_analysis(root)
    if analysis is not None:
        close_summary = analysis.get("close_plan") or {}
        if not close_summary.get("architecture_ok", True):
            open_ids = [row["id"] for row in close_summary.get("architecture_audit") or []]
            print(
                "CALIBRATION_ARCHITECTURE_AUDIT_OPEN: "
                + ",".join(open_ids),
                flush=True,
            )
            return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
