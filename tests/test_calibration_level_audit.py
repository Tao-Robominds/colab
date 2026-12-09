from __future__ import annotations

import sys
import unittest
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "agents"))

from calibration_agent.selection import (
    choose_level_formula,
    fit_family_formulas,
    predict_family_formula,
    should_replace_formula,
)


def _toy_frame() -> pd.DataFrame:
    rng = np.random.default_rng(11)
    rows = []
    for family in ("staggered", "continuous", "complex"):
        for _ in range(40):
            pq_ret = float(rng.uniform(0.2, 0.9))
            sc_fill = float(rng.uniform(0.2, 0.9))
            sc_edge = float(rng.uniform(0.2, 0.9))
            miou = 0.1 + 0.4 * sc_fill + 0.3 * pq_ret * sc_edge
            rows.append(
                {
                    "family": family,
                    "mIoU": miou,
                    "pq_ret": pq_ret,
                    "sc_fill": sc_fill,
                    "sc_edge": sc_edge,
                    "pq_fit": 0.0,
                    "pq_orient": 1.0,
                    "pq_nan": 0.1,
                    "pq_depth_range": 0.1,
                    "sc_assume": 1.0,
                    "sc_corr": sc_fill,
                    "sc_dist": 10.0,
                    "sc_phase": 0.1,
                }
            )
    return pd.DataFrame(rows)


class LevelAuditTests(unittest.TestCase):
    def test_keep_rule_rejects_worse_mae(self):
        baseline = {"spearman": 0.889, "mae": 0.078}
        worse = {"spearman": 0.900, "mae": 0.090}
        self.assertFalse(should_replace_formula(baseline, worse))

    def test_keep_rule_mae_only_ignores_spearman(self):
        # Spearman may fall; MAE-only keep rule still accepts a lower MAE.
        baseline = {"spearman": 0.889, "mae": 0.078}
        lower_mae = {"spearman": 0.850, "mae": 0.050}
        self.assertTrue(should_replace_formula(baseline, lower_mae))

    def test_keep_rule_accepts_strict_improvement(self):
        baseline = {"spearman": 0.889, "mae": 0.078}
        better = {"spearman": 0.889, "mae": 0.070}
        self.assertTrue(should_replace_formula(baseline, better))

    def test_family_predict_does_not_need_miou(self):
        frame = _toy_frame()
        fits = fit_family_formulas(frame, ["pq_ret", "sc_fill", "sc_edge"])
        features = {"pq_ret": 0.5, "sc_fill": 0.6, "sc_edge": 0.7}
        score = predict_family_formula(features, "staggered", fits)
        self.assertGreaterEqual(score, 0.0)
        self.assertLessEqual(score, 1.0)

    def test_choose_keeps_pooled_when_no_gain(self):
        frame = _toy_frame()
        from calibration_agent.selection import audit_compact_level

        audit = audit_compact_level(frame, ["pq_ret", "sc_fill", "sc_edge"])
        # Force a strong baseline so nothing replaces.
        choice = choose_level_formula(
            frame,
            audit,
            baseline_lofo={"spearman": 0.999, "mae": 0.001},
        )
        self.assertFalse(choice["replaced"])
        self.assertEqual(choice["winner"], "pooled_ols")


if __name__ == "__main__":
    unittest.main()
