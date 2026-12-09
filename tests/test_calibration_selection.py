from __future__ import annotations

import sys
import unittest
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "agents"))

from calibration_agent.metrics import PQ_METRICS, SC_METRICS
from calibration_agent.selection import (
    associated_metrics,
    compact_beats_baselines,
    compact_proxy_metrics,
    design_matrix,
    ensure_pq_guard,
    fit_compact_formula,
    leave_one_family_out,
    mean_lofo_scores,
    observable_metrics,
    select_group,
)


def _frame_with_constant_and_signal() -> pd.DataFrame:
    rng = np.random.default_rng(0)
    rows = []
    for family_i, family in enumerate(("staggered", "continuous", "complex")):
        ret = rng.uniform(0.2, 0.9, size=40)
        miou = ret + rng.normal(0, 0.01, size=40)
        nan = 1.0 - ret + rng.normal(0, 0.12, size=40)
        depth_range = 0.05 + 0.02 * ret + rng.normal(0, 0.002, size=40)
        fill = 0.7 * ret + 0.3 * rng.uniform(0.3, 0.9, size=40)
        edge = 0.65 * fill + 0.35 * rng.uniform(0.2, 0.95, size=40)
        dist = 50.0 * (1.0 - fill) + rng.normal(0, 2.0, size=40)
        assume = 8.0 * (1.0 - fill) + rng.normal(0, 0.3, size=40)
        corr = 0.4 * fill + 0.6 * rng.uniform(0.0, 1.0, size=40)
        for i in range(40):
            rows.append(
                {
                    "family": family,
                    "mIoU": float(miou[i]),
                    "pq_fit": float(0.1 * family_i),
                    "pq_orient": 1.0,
                    "pq_ret": float(ret[i]),
                    "pq_nan": float(nan[i]),
                    "pq_depth_range": float(depth_range[i]),
                    "sc_assume": float(max(0.0, assume[i])),
                    "sc_edge": float(edge[i]),
                    "sc_corr": float(corr[i]),
                    "sc_dist": float(max(0.0, dist[i])),
                    "sc_fill": float(fill[i]),
                    "sc_phase": float(rng.uniform(0.0, 0.2)),
                }
            )
    return pd.DataFrame(rows)


class SelectionTests(unittest.TestCase):
    def test_constant_column_rejected(self):
        frame = _frame_with_constant_and_signal()
        observable = observable_metrics(frame, list(PQ_METRICS))
        self.assertNotIn("pq_orient", observable)
        self.assertNotIn("pq_fit", observable)
        self.assertIn("pq_ret", observable)

    def test_redundant_twin_dropped(self):
        frame = _frame_with_constant_and_signal()
        selected = select_group(frame, list(PQ_METRICS))
        self.assertIn("pq_ret", selected)
        self.assertNotIn("pq_nan", selected)
        self.assertEqual(selected[0], "pq_ret")

    def test_family_floor_rejects_uneven_metric(self):
        rng = np.random.default_rng(3)
        rows = []
        for family in ("staggered", "continuous", "complex"):
            for i in range(40):
                if family == "continuous":
                    metric = float(rng.uniform(0, 1))
                    miou = float(rng.uniform(0, 1))
                else:
                    metric = float(i / 40)
                    miou = metric + float(rng.normal(0, 0.01))
                rows.append(
                    {
                        "family": family,
                        "mIoU": miou,
                        "pq_depth_range": metric,
                    }
                )
        frame = pd.DataFrame(rows)
        kept = associated_metrics(frame, ["pq_depth_range"])
        self.assertNotIn("pq_depth_range", kept)

    def test_compact_keeps_pq_rates_excludes_dist_and_count(self):
        frame = _frame_with_constant_and_signal()
        compact = compact_proxy_metrics(frame)
        self.assertIn("pq_ret", compact)
        self.assertNotIn("sc_assume", compact)
        self.assertNotIn("sc_dist", compact)
        self.assertNotIn("pq_orient", compact)
        self.assertTrue(any(name.startswith("sc_") for name in compact))
        scores = leave_one_family_out(frame)
        self.assertEqual(set(scores), {"pq_only", "sc_only", "full", "compact"})
        for per_family in scores.values():
            self.assertEqual(set(per_family), {"staggered", "continuous", "complex"})
            for value in per_family.values():
                self.assertIn("spearman", value)
                self.assertIn("mae", value)
                self.assertTrue(np.isfinite(value["spearman"]))
                self.assertTrue(np.isfinite(value["mae"]))

    def test_design_matrix_adds_pq_sc_interactions(self):
        frame = _frame_with_constant_and_signal().head(10)
        additive = design_matrix(frame, ["sc_fill", "sc_edge"])
        mixed = design_matrix(frame, ["pq_ret", "sc_fill", "sc_edge"])
        self.assertEqual(additive.shape[1], 2)
        self.assertEqual(mixed.shape[1], 5)  # 3 mains + 2 interactions

    def test_compact_beats_baselines_includes_sc_only(self):
        means = {
            "pq_only": {"spearman": 0.70, "mae": 0.20},
            "sc_only": {"spearman": 0.80, "mae": 0.18},
            "full": {"spearman": 0.81, "mae": 0.17},
            "compact": {"spearman": 0.85, "mae": 0.11},
        }
        ok, failures = compact_beats_baselines(
            means,
            compact_metrics=["pq_ret", "sc_fill"],
        )
        self.assertTrue(ok, failures)
        means["compact"]["mae"] = 0.19  # worse than sc_only MAE 0.18
        ok, failures = compact_beats_baselines(
            means,
            compact_metrics=["pq_ret", "sc_fill"],
        )
        self.assertFalse(ok)
        self.assertTrue(any("mae_above_sc_only" in item for item in failures))

    def test_pq_guard_required_and_fallback(self):
        frame = _frame_with_constant_and_signal()
        self.assertEqual(ensure_pq_guard(frame, ["pq_ret"]), ["pq_ret"])
        self.assertEqual(ensure_pq_guard(frame, []), ["pq_ret"])
        ok, failures = compact_beats_baselines(
            {
                "pq_only": {"spearman": 0.7, "mae": 0.2},
                "sc_only": {"spearman": 0.8, "mae": 0.15},
                "full": {"spearman": 0.8, "mae": 0.15},
                "compact": {"spearman": 0.85, "mae": 0.1},
            },
            compact_metrics=["sc_fill", "sc_edge"],
        )
        self.assertFalse(ok)
        self.assertIn("missing_pq_preprocess_guard", failures)

    def test_fit_compact_formula_recovers_known_slopes(self):
        rng = np.random.default_rng(7)
        rows = []
        for family in ("staggered", "continuous", "complex"):
            for _ in range(40):
                pq_ret = float(rng.uniform(0.1, 0.9))
                sc_fill = float(rng.uniform(0.2, 0.95))
                sc_edge = float(rng.uniform(0.2, 0.95))
                miou = (
                    0.12
                    + 0.31 * pq_ret
                    + 0.27 * sc_fill
                    + 0.19 * sc_edge
                    + 0.41 * pq_ret * sc_fill
                    - 0.23 * pq_ret * sc_edge
                )
                rows.append(
                    {
                        "family": family,
                        "mIoU": miou,
                        "pq_ret": pq_ret,
                        "sc_fill": sc_fill,
                        "sc_edge": sc_edge,
                        "pq_fit": 0.0,
                        "pq_orient": 1.0,
                        "pq_nan": 1.0 - pq_ret,
                        "pq_depth_range": 0.1,
                        "sc_assume": 1.0,
                        "sc_corr": sc_fill,
                        "sc_dist": 10.0,
                        "sc_phase": 0.1,
                    }
                )
        frame = pd.DataFrame(rows)
        fit = fit_compact_formula(
            frame,
            ["pq_ret", "sc_fill", "sc_edge"],
            decimals=6,
        )
        self.assertAlmostEqual(fit["intercept"], 0.12, places=5)
        self.assertAlmostEqual(fit["coefficients"]["pq_ret"], 0.31, places=5)
        self.assertAlmostEqual(fit["coefficients"]["sc_fill"], 0.27, places=5)
        self.assertAlmostEqual(fit["coefficients"]["sc_edge"], 0.19, places=5)
        self.assertAlmostEqual(fit["coefficients"]["pq_ret*sc_fill"], 0.41, places=5)
        self.assertAlmostEqual(fit["coefficients"]["pq_ret*sc_edge"], -0.23, places=5)
        self.assertIn("y_hat =", fit["equation"])
        self.assertGreater(fit["in_sample"]["spearman"], 0.99)
        self.assertLess(fit["in_sample"]["mae"], 1e-6)


if __name__ == "__main__":
    unittest.main()
