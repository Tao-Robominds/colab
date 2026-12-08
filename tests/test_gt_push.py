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
    COMPLEX_CLOSED_MECHANISMS,
    class_names_for_family,
    class_names_for_labels,
    diagnose_arm,
    keep_miou,
    propose_tries,
    rebuild_gt_shelves,
    resume_state,
    summarize_k_confusion,
)
from prior_agent.plan_rules import (
    MAX_NO_RISE,
    apply_try_result,
    max_no_rise_for_family,
    plan_stopped,
    target_for_family,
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


class ComplexProposeTests(unittest.TestCase):
    def test_complex_budget_is_40(self) -> None:
        self.assertEqual(max_no_rise_for_family("complex"), 40)
        self.assertFalse(plan_stopped(0.869, 10, target=0.9, family="complex"))
        self.assertTrue(plan_stopped(0.869, 40, target=0.9, family="complex"))

    def test_max_no_rise_override_wins_over_family_budget(self) -> None:
        self.assertEqual(max_no_rise_for_family("complex"), 40)
        self.assertEqual(max_no_rise_for_family("continuous"), 40)
        self.assertTrue(plan_stopped(0.869, 10, target=0.9, max_no_rise=10))
        self.assertFalse(plan_stopped(0.869, 10, target=0.9, max_no_rise=40))
        self.assertFalse(plan_stopped(0.869, 9, target=0.9, max_no_rise=10))

    def test_proposed_tries_exclude_closed_and_include_template_scale(self) -> None:
        parent = "replay_proud_r010_6mm_on_parent_band_3p72_3p85"
        queue = propose_tries("complex", parent, set())
        mechanisms = {spec["mechanism"] for spec in queue}
        names = [spec["name"] for spec in queue]
        self.assertIn("template_scale", mechanisms)
        self.assertTrue(any("template_scale_1p02" in name for name in names))
        self.assertTrue(any("k_height_" in name for name in names))
        for closed in COMPLEX_CLOSED_MECHANISMS:
            self.assertNotIn(closed, mechanisms)
        self.assertFalse(any("dark_m1300" in name for name in names))
        self.assertFalse(any("angle_9p7" in name for name in names))
        self.assertFalse(any("ring4_shift" in name for name in names))
        self.assertFalse(any("proud_r008" in name for name in names))
        self.assertFalse(any("band_3p74" in name for name in names))


class ContinuousPushRulesTests(unittest.TestCase):
    def test_rise_becomes_parent_and_reopens_budget(self) -> None:
        parent, miou, no_rise = apply_try_result(
            parent_arm="baseline",
            parent_miou=0.850,
            no_rise=6,
            child_arm="mirror_off",
            child_miou=0.861,
        )
        self.assertEqual(parent, "mirror_off")
        self.assertEqual(miou, 0.861)
        self.assertEqual(no_rise, 0)

    def test_flat_or_fall_consumes_budget(self) -> None:
        parent, miou, no_rise = apply_try_result(
            parent_arm="mirror_off",
            parent_miou=0.861,
            no_rise=6,
            child_arm="angle_step",
            child_miou=0.860,
        )
        self.assertEqual(parent, "mirror_off")
        self.assertEqual(miou, 0.861)
        self.assertEqual(no_rise, 7)

    def test_stop_only_at_target_or_family_budget(self) -> None:
        target = target_for_family("continuous")
        budget = max_no_rise_for_family("continuous")
        self.assertEqual(budget, 40)
        self.assertEqual(max_no_rise_for_family("staggered"), 10)
        self.assertEqual(MAX_NO_RISE, 10)
        self.assertFalse(plan_stopped(0.872, 10, target=target, family="continuous"))
        self.assertFalse(plan_stopped(0.872, 39, target=target, max_no_rise=budget))
        self.assertTrue(plan_stopped(target, 0, target=target, family="continuous"))
        self.assertTrue(plan_stopped(0.872, budget, target=target, family="continuous"))
        self.assertTrue(plan_stopped(0.861, MAX_NO_RISE, target=0.95, family="staggered"))

    def test_propose_tries_excludes_banned_and_includes_template_1p04(self) -> None:
        parent = "replay_template_scale_1p02_on_best"
        done = {
            "replay_angle_m0p12_on_replay_template_scale_1p02_on_best",
            "replay_mirror_toggle_on_replay_template_scale_1p02_on_best",
            "replay_segwidth_1180_on_replay_template_scale_1p02_on_best",
            "full_theta_low_1p20_from_baseline",
        }
        queue = propose_tries("continuous", parent, done)
        names = [spec["name"] for spec in queue]
        self.assertTrue(names)
        self.assertEqual(
            names[0], "replay_dark_m1200_on_replay_template_scale_1p02_on_best"
        )
        self.assertTrue(any("dark_m1380" in name for name in names))
        self.assertTrue(any("proud_r010_6mm" in name for name in names))
        self.assertTrue(any("template_scale_1p04" in name for name in names))
        self.assertTrue(any("k_height_810" in name for name in names))
        self.assertTrue(any("segwidth_1150" in name for name in names))
        self.assertFalse(any("theta_low_1p20" in name for name in names))
        self.assertFalse(any("angle_m0p12" in name for name in names))
        self.assertFalse(any("mirror_toggle" in name for name in names))
        self.assertFalse(any("segwidth_1180" in name for name in names))

    def test_fresh_resume_resets_no_rise(self) -> None:
        tune = ROOT / "data/development/3-1/grok/tune"
        if not tune.is_dir():
            self.skipTest("continuous tune dir missing")
        parent, miou, no_rise, done, _rows = resume_state(
            ROOT, family="continuous", fresh=True
        )
        self.assertEqual(no_rise, 0)
        self.assertGreaterEqual(miou, 0.850)
        self.assertIn(parent, done or {parent})


if __name__ == "__main__":
    unittest.main()
