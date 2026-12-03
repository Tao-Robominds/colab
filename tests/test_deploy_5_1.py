from __future__ import annotations

import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "agents"))
sys.path.insert(0, str(ROOT / "src"))

from prior_agent.deploy import (
    DEPLOY_INSTRUCTIONS,
    keep_decision,
    load_deployment_arms,
    rebuild_deployment_shelves,
    score_final_csv,
)
from rsi4tun.quality_proxy import measure_from_arrays


class LiningLabelMaxTests(unittest.TestCase):
    def test_label_seven_counts_as_lining_when_max_is_seven(self):
        pred = np.array([0, 7, 7, 1], dtype=int)
        radius = np.array([3.75, 3.75, 3.75, 3.75], dtype=float)
        intensity = np.array([-1000.0, -1010.0, -990.0, -1005.0])
        h = np.linspace(0, 1, 4)
        theta = np.linspace(0, 1, 4)
        rings = np.array([0, 0, 1, 1], dtype=int)
        six = measure_from_arrays(
            pred, radius, h=h, theta=theta, rings=rings, intensity=intensity
        )
        seven = measure_from_arrays(
            pred,
            radius,
            h=h,
            theta=theta,
            rings=rings,
            intensity=intensity,
            lining_label_max=7,
        )
        self.assertAlmostEqual(six["features"]["lining_frac"], 0.25)
        self.assertAlmostEqual(seven["features"]["lining_frac"], 0.75)


class KeepDecisionTests(unittest.TestCase):
    def test_keep_requires_rise_and_held_safeguards(self):
        parent_safe = {
            "surface_support": 0.80,
            "joint_agreement": 0.70,
            "ring_coverage_min": 0.40,
        }
        child_safe = dict(parent_safe)
        self.assertFalse(keep_decision(0.50, 0.505, parent_safe, child_safe))
        self.assertTrue(keep_decision(0.50, 0.52, parent_safe, child_safe))
        child_safe["surface_support"] = 0.79
        self.assertFalse(keep_decision(0.50, 0.52, parent_safe, child_safe))
        self.assertTrue(keep_decision(None, 0.40, None, child_safe))
        self.assertFalse(
            keep_decision(0.65, 0.65, parent_safe, child_safe)
        )


class DeploymentShelvesTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        tune = self.root / "data/deployment/5-1/grok/tune"
        tune.mkdir(parents=True)
        (self.root / "dikw/wisdom").mkdir(parents=True)
        (self.root / "dikw/wisdom/complex_tune_experience.md").write_text("# prior\n")
        (self.root / "dikw/wisdom/complex_miou_proxy.md").write_text(
            "# Complex mean IoU proxy\n\nStatus: no fitted proxy recorded yet.\n"
        )
        payload = {
            "arm": "baseline_complex_pack",
            "model": "grok",
            "parent": None,
            "proxy_id": "staggered_quality_v2",
            "proxy_score": 0.61,
            "parent_proxy_score": None,
            "proxy_delta": None,
            "safeguards": {
                "surface_support": 0.81,
                "joint_agreement": 0.72,
                "ring_coverage_min": 0.41,
            },
            "kept": True,
            "overrides": {},
            "action": "full_run",
            "family": "complex",
        }
        (tune / "baseline_complex_pack_result.json").write_text(
            json.dumps(payload, indent=2) + "\n"
        )

    def tearDown(self):
        self.tmp.cleanup()

    def test_rebuild_writes_no_dikw_pages(self):
        written = rebuild_deployment_shelves(self.root, tunnel_id="5-1", model_id="grok")
        self.assertEqual(written, {})
        self.assertFalse((self.root / "dikw/data/5_1_tune.md").exists())
        self.assertFalse((self.root / "dikw/information").exists())
        self.assertFalse((self.root / "dikw/knowledge").exists())
        self.assertEqual(len(load_deployment_arms(self.root, "5-1", "grok")), 1)

    def test_instructions_forbid_gt_and_copied_radii(self):
        text = DEPLOY_INSTRUCTIONS
        self.assertIn("stages 1-5", text.lower().replace("–", "-"))
        self.assertIn("do not read ground truth", text.lower())
        self.assertIn("2.70", text)
        self.assertIn("complex", text.lower())


class ScoreFinalCsvTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.final = self.root / "final.csv"
        n = 8
        rows = [
            "pred,r,intensity,h,theta,pred_ring",
            "0,3.75,-1000,0.0,0.1,0",
            "1,3.75,-1010,0.1,0.2,0",
            "2,3.75,-990,0.2,0.3,1",
            "3,3.75,-1005,0.3,0.4,1",
            "4,3.76,-995,0.4,0.5,2",
            "5,3.74,-1000,0.5,0.6,2",
            "6,3.75,-1002,0.6,0.7,3",
            "7,3.75,-998,0.7,0.8,3",
        ]
        self.final.write_text("\n".join(rows) + "\n")
        self.proxy = self.root / "proxy.json"
        self.proxy.write_text(
            json.dumps(
                {
                    "proxy_id": "staggered_quality_v2",
                    "feature_ids": [
                        "lining_frac",
                        "lining_r_residual",
                        "proud_frac",
                        "intensity_contrast",
                        "low_intensity_frac",
                        "ring_concentration",
                        "theta_breaks",
                        "ring_concentration_deficit",
                    ],
                    "centres": [0.5, 0.001, 0.01, 50.0, 0.1, 0.3, 0.01, 0.0],
                    "scales": [0.1, 0.001, 0.01, 10.0, 0.05, 0.1, 0.01, 0.01],
                    "weights": [0.1, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, -0.1],
                    "intercept": 0.5,
                    "evidence_contract_digest": "staggered-quality-proxy-v2",
                    "backend": "staggered_quality",
                    "validation_receipt": "development_fit_pending",
                    "fit_rows_digest": "test",
                    "ring_concentration_floor": 0.2,
                }
            )
            + "\n"
        )

    def tearDown(self):
        self.tmp.cleanup()

    def test_score_uses_seven_class_lining(self):
        scored = score_final_csv(self.final, self.proxy, lining_label_max=7)
        self.assertAlmostEqual(scored["features"]["lining_frac"], 7 / 8)
        self.assertIn("proxy_score", scored)
        self.assertEqual(scored["proxy_id"], "staggered_quality_v2")


class DeployRunnerRoutingTests(unittest.TestCase):
    def test_case_root_for_complex(self):
        from prior_agent.deploy import case_root_for_family

        self.assertEqual(
            case_root_for_family(ROOT, "complex"),
            ROOT / "sam4tun" / "complex",
        )


if __name__ == "__main__":
    unittest.main()
