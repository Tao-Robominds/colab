"""Refit staggered_quality_v2 on 1-1; hold out 2-1."""

from __future__ import annotations

import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

from rsi4tun.quality_proxy import (
    FEATURE_IDS,
    FEATURE_IDS_V2,
    PROXY_ID_V2,
    load_standing_proxy,
    predict_with_proxy_record,
)


class QualityProxyV2Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.proxy_md = ROOT / "dikw/wisdom/staggered_miou_proxy.md"
        cls.gt_all = ROOT / "data/deployment/2-1/grok/tune/_gt_all.json"
        cls.tune_2_1 = ROOT / "data/deployment/2-1/grok/tune"
        from rsi4tun.quality_proxy import load_proxy_record

        cls.load_proxy_record = staticmethod(load_proxy_record)

    def test_v2_file_exists_with_deficit_feature(self):
        self.assertTrue(self.proxy_md.is_file())
        record = self.load_proxy_record(self.proxy_md, version="v2")
        self.assertEqual(record["proxy_id"], PROXY_ID_V2)
        self.assertEqual(record["status"], "development_fit_pending")
        self.assertEqual(tuple(record["feature_ids"]), FEATURE_IDS_V2)
        self.assertIn("ring_concentration_deficit", record["feature_ids"])
        self.assertIn("ring_concentration_floor", record)
        self.assertNotIn("deployment_correction", record)
        self.assertNotIn("arms", record)
        self.assertGreater(record["n_rows"], 10)
        self.assertTrue(str(record["scope"]["scan"]).endswith("1-1.txt"))

    def test_wrap_theta_in_sample_error_falls(self):
        record = self.load_proxy_record(self.proxy_md, version="v2")
        gate = record["wrap_theta_gate"]
        self.assertTrue(gate["passed"])
        self.assertLess(float(gate["v2_mae"]), float(gate["standing_mae"]))

    def test_verification_block_covers_both_scans(self):
        record = self.load_proxy_record(self.proxy_md, version="v2")
        verification = record["verification"]
        self.assertIn("leave_one_arm_out_mae_1_1", verification)
        self.assertIn("standing_leave_one_arm_out_mae_1_1", verification)
        self.assertIn("holdout_mae_2_1_v2", verification)
        self.assertIn("holdout_mae_2_1_standing_predict", verification)
        self.assertIn("argmax_2_1", verification)
        self.assertNotEqual(verification["argmax_2_1"]["arm"], "mth_11p0")
        self.assertLessEqual(verification["argmax_2_1"]["gap_to_best_gt"], 0.04)

    def test_2_1_holdout_argmax_and_mae(self):
        record = self.load_proxy_record(self.proxy_md, version="v2")
        proxy = load_standing_proxy(self.proxy_md, version="v2")
        self.assertEqual(proxy.proxy_id, PROXY_ID_V2)
        gt = json.loads(self.gt_all.read_text())["arms"]
        best_gt = max(float(arm["gt_mean_iou"]) for arm in gt)
        scored = []
        standing = load_standing_proxy(self.proxy_md, version="v1")
        for arm in gt:
            path = self.tune_2_1 / f"{arm['arm']}_result.json"
            if not path.is_file():
                continue
            result = json.loads(path.read_text())
            feats = result.get("cloud_features")
            if not isinstance(feats, dict) or "ring_concentration" not in feats:
                continue
            v2 = predict_with_proxy_record(feats, proxy, record)
            base_feats = {key: float(feats[key]) for key in FEATURE_IDS}
            v1 = standing.predict(
                base_feats, standing.evidence_contract_digest, standing.backend
            )
            scored.append(
                (
                    v2,
                    v1,
                    float(arm["gt_mean_iou"]),
                    arm["arm"],
                )
            )
        self.assertGreater(len(scored), 20)
        scored.sort(reverse=True)
        top_v2, _, top_gt, top_arm = scored[0]
        self.assertNotEqual(top_arm, "mth_11p0")
        self.assertLessEqual(abs(top_gt - best_gt), 0.04)
        mae_v2 = sum(abs(v2 - gt) for v2, _, gt, _ in scored) / len(scored)
        mae_v1 = sum(abs(v1 - gt) for _, v1, gt, _ in scored) / len(scored)
        self.assertAlmostEqual(mae_v2, record["verification"]["holdout_mae_2_1_v2"], places=5)
        self.assertAlmostEqual(
            mae_v1, record["verification"]["holdout_mae_2_1_standing_predict"], places=5
        )


if __name__ == "__main__":
    unittest.main()
