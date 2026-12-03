"""Deployment correction from the max-proxy false peak on 2-1."""

from __future__ import annotations

import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

from rsi4tun.proxy import FrozenProxy
from rsi4tun.quality_proxy import (
    apply_ring_concentration_floor,
    development_ring_concentration_floor,
    load_standing_proxy,
    predict_corrected,
)


class ProxyDeploymentCorrectionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.proxy_path = ROOT / "dikw/wisdom/staggered_miou_proxy.md"
        cls.tune = ROOT / "data/deployment/2-1/grok/tune"
        cls.peak = json.loads((cls.tune / "mth_11p0_result.json").read_text())
        cls.neighbor = json.loads((cls.tune / "mth_11p5_result.json").read_text())
        cls.gt_all = json.loads((cls.tune / "_gt_all.json").read_text())

    def test_floor_excludes_wrap_theta_and_sits_above_peak(self):
        from rsi4tun.quality_proxy import load_proxy_record

        record = load_proxy_record(self.proxy_path, version="v1")
        floor = development_ring_concentration_floor(record)
        self.assertGreater(floor, 0.33)
        self.assertLess(floor, 0.35)
        self.assertLess(
            self.peak["cloud_features"]["ring_concentration"],
            floor,
        )

    def test_clamp_raises_peak_concentration_to_floor(self):
        from rsi4tun.quality_proxy import load_proxy_record

        record = load_proxy_record(self.proxy_path, version="v1")
        floor = development_ring_concentration_floor(record)
        clamped = apply_ring_concentration_floor(
            self.peak["cloud_features"], floor
        )
        self.assertEqual(clamped["ring_concentration"], floor)
        untouched = apply_ring_concentration_floor(
            self.neighbor["cloud_features"], floor
        )
        self.assertEqual(
            untouched["ring_concentration"],
            self.neighbor["cloud_features"]["ring_concentration"],
        )

    def test_corrected_peak_no_longer_outranks_neighbor(self):
        proxy = load_standing_proxy(self.proxy_path, version="v1")
        peak = predict_corrected(self.peak["cloud_features"], proxy, self.proxy_path)
        neighbor = predict_corrected(
            self.neighbor["cloud_features"], proxy, self.proxy_path
        )
        self.assertLess(peak, neighbor)
        self.assertLess(peak, self.peak["proxy_score"])

    def test_corrected_argmax_near_gt_best(self):
        proxy = load_standing_proxy(self.proxy_path, version="v1")
        scored = []
        for arm in self.gt_all["arms"]:
            result_path = self.tune / f"{arm['arm']}_result.json"
            if not result_path.is_file():
                continue
            result = json.loads(result_path.read_text())
            feats = result.get("cloud_features")
            if not isinstance(feats, dict) or "ring_concentration" not in feats:
                continue
            if not isinstance(result.get("proxy_score"), (int, float)):
                continue
            scored.append(
                (
                    predict_corrected(feats, proxy, self.proxy_path),
                    float(arm["gt_mean_iou"]),
                    arm["arm"],
                    float(result["proxy_score"]),
                )
            )
        scored.sort(reverse=True)
        best_gt = max(arm["gt_mean_iou"] for arm in self.gt_all["arms"])
        top_score, top_gt, top_arm, _ = scored[0]
        self.assertNotEqual(top_arm, "mth_11p0")
        self.assertLessEqual(abs(top_gt - best_gt), 0.04)

        def mae(rows):
            return sum(abs(s - g) for s, g, *_ in rows) / len(rows)

        before = []
        after = []
        for corr, gt, arm, raw in scored:
            if arm == "mth_11p0":
                continue
            before.append((raw, gt, arm))
            after.append((corr, gt, arm))
        self.assertLessEqual(mae(after), mae(before) + 1e-9)

if __name__ == "__main__":
    unittest.main()
