from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "agents"))

from refinement_agent.proxy import load_formula, predict_proxy, score_arm


class ProxyFormulaTests(unittest.TestCase):
    def test_known_features_recover_published_equation(self):
        formula = load_formula(ROOT)
        features = {"pq_ret": 0.70, "sc_fill": 0.65, "sc_edge": 0.80}
        # Expanded published OLS, then clip to [0, 1].
        raw = (
            0.047639
            - 0.878768 * 0.70
            + 0.409688 * 0.65
            + 0.033504 * 0.80
            + 0.971965 * 0.70 * 0.65
            + 1.000419 * 0.70 * 0.80
        )
        expected = float(np.clip(raw, 0.0, 1.0))
        got = predict_proxy(features, formula)
        self.assertAlmostEqual(got, expected, places=6)

    def test_score_arm_reads_compact_artifacts(self):
        formula = load_formula(ROOT)
        with tempfile.TemporaryDirectory() as tmp:
            arm = Path(tmp)
            h, w = 40, 50
            label = np.zeros((h, w), dtype=np.int32)
            label[5:20, 5:25] = 1
            label[5:20, 25:45] = 2
            depth = np.full((h, w), 0.01, dtype=np.float32)
            depth[5:20, 24:26] = 0.05
            np.save(arm / "label_map.npy", label)
            np.save(arm / "depth_map.npy", depth)
            pd.DataFrame({"pred": [1, 1, 0, 1, 0]}).to_csv(
                arm / "denoised.csv", index=False
            )
            pd.DataFrame({"pred_labels": [1, 1, 0, 2, 2, 0]}).to_csv(
                arm / "only_label.csv", index=False
            )
            scored = score_arm(arm, formula, depth_threshold_high=0.015)
            self.assertIn("proxy", scored)
            self.assertEqual(scored["features"]["pq_ret"], 0.6)
            self.assertAlmostEqual(scored["features"]["sc_fill"], 4.0 / 6.0)
            self.assertGreaterEqual(scored["proxy"], 0.0)
            self.assertLessEqual(scored["proxy"], 1.0)


if __name__ == "__main__":
    unittest.main()
