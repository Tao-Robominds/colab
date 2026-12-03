from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "agents"))

from prior_agent.gt_push import (
    CLASS_NAMES_6,
    CLASS_NAMES_7,
    class_names_for_family,
    class_names_for_labels,
    diagnose_arm,
    keep_miou,
    rebuild_gt_shelves,
    summarize_k_confusion,
)


class KeepMiouTests(unittest.TestCase):
    def test_keep_requires_strict_rise(self):
        self.assertTrue(keep_miou(None, 0.838))
        self.assertTrue(keep_miou(0.838, 0.839))
        self.assertFalse(keep_miou(0.838, 0.838))
        self.assertFalse(keep_miou(0.838, 0.837))


class ClassNamesTests(unittest.TestCase):
    def test_six_and_seven_class_maps(self):
        self.assertEqual(CLASS_NAMES_6[6], "B2-block")
        self.assertNotIn(7, CLASS_NAMES_6)
        self.assertEqual(CLASS_NAMES_7[6], "A4-block")
        self.assertEqual(CLASS_NAMES_7[7], "B2-block")

    def test_resolve_by_family_and_labels(self):
        self.assertIs(class_names_for_family("continuous"), CLASS_NAMES_6)
        self.assertIs(class_names_for_family("staggered"), CLASS_NAMES_6)
        self.assertIs(class_names_for_family("complex"), CLASS_NAMES_7)
        self.assertEqual(class_names_for_labels([0, 1, 6])[6], "B2-block")
        self.assertEqual(class_names_for_labels([0, 1, 6, 7])[6], "A4-block")


class DiagnoseTests(unittest.TestCase):
    def test_summarize_k_confusion_finds_partner_and_band(self):
        import numpy as np

        gt = np.array([1, 1, 1, 1, 0, 2], dtype=int)
        pred = np.array([2, 7, 1, 0, 1, 2], dtype=int)
        rings = np.array([4, 4, 4, 4, 3, 3], dtype=int)
        theta = np.array([3.6, 3.7, 3.6, 3.55, 1.0, 1.0], dtype=float)
        summary = summarize_k_confusion(gt, pred, rings, theta)
        self.assertEqual(summary["class_name"], "K-block")
        self.assertIn(summary["fn_partner_name"], {"B1-block", "B2-block", "Background"})
        self.assertEqual(summary["miss_theta_low"], 3.5)
        self.assertEqual(summary["miss_theta_high"], 4.0)

    def test_six_class_labels_name_class_6_as_b2(self):
        import numpy as np

        gt = np.array([6, 6, 1, 0], dtype=int)
        pred = np.array([0, 6, 1, 6], dtype=int)
        rings = np.array([1, 1, 1, 1], dtype=int)
        theta = np.array([5.1, 5.2, 8.0, 5.0], dtype=float)
        names = class_names_for_labels(gt.tolist() + pred.tolist())
        summary = summarize_k_confusion(
            gt, pred, rings, theta, class_id=6, class_names=names
        )
        self.assertEqual(summary["class_name"], "B2-block")
        self.assertEqual(names[6], "B2-block")


class GtShelvesTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        tune = self.root / "data/development/5-1/grok/tune"
        tune.mkdir(parents=True)
        (self.root / "dikw/data").mkdir(parents=True)
        payload = {
            "arm": "parent_band_3p72_3p85",
            "model": "grok",
            "parent": None,
            "mIoU": 0.838,
            "parent_miou": None,
            "kept": True,
            "classes": {"K-block": 0.732, "Background": 0.798},
            "spill": 100,
            "overrides": {"parameters_denoising.json": {"mask_r_low": 3.72, "mask_r_high": 3.85}},
            "action": "seed",
            "family": "complex",
        }
        (tune / "parent_band_3p72_3p85_result.json").write_text(
            json.dumps(payload, indent=2) + "\n"
        )

    def tearDown(self):
        self.tmp.cleanup()

    def test_rebuild_writes_gt_stem_not_deployment_stem(self):
        written = rebuild_gt_shelves(self.root, tunnel_id="5-1", model_id="grok")
        self.assertEqual(set(written), {"data"})
        self.assertTrue(written["data"].name.endswith("5_1_gt_tune.md"))
        text = written["data"].read_text()
        self.assertIn("0.838", text)
        self.assertIn("parent_band_3p72_3p85", text)
        self.assertIn("Mean IoU", text.replace("mean IoU", "Mean IoU"))
        self.assertIn("0.818", text)
        self.assertIn("Family `complex`", text)
        self.assertIn("| A4 |", text)
        self.assertFalse((self.root / "dikw/data/5_1_tune.md").exists())
        self.assertFalse((self.root / "dikw/information").exists())
        self.assertFalse((self.root / "dikw/knowledge").exists())

    def test_rebuild_continuous_uses_six_class_schema(self):
        tune = self.root / "data/development/3-1/grok/tune"
        tune.mkdir(parents=True)
        payload = {
            "arm": "replay_mirror_off_from_baseline",
            "model": "grok",
            "parent": "baseline_continuous_pack",
            "mIoU": 0.861,
            "parent_miou": 0.850,
            "kept": True,
            "classes": {"K-block": 0.792, "B2-block": 0.927, "Background": 0.794},
            "spill": 1,
            "family": "continuous",
        }
        (tune / "replay_mirror_off_from_baseline_result.json").write_text(
            json.dumps(payload, indent=2) + "\n"
        )
        written = rebuild_gt_shelves(self.root, tunnel_id="3-1", model_id="grok")
        text = written["data"].read_text()
        self.assertIn("Family `continuous`", text)
        self.assertIn("6-class", text)
        self.assertIn("0.850", text)
        self.assertNotIn("Family `complex`", text)
        self.assertNotIn("| A4 |", text)


if __name__ == "__main__":
    unittest.main()
