from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "agents"))

from prior_agent.deployment_best import (
    APPLY_ORDER,
    DONORS,
    apply_one,
    apply_targets,
    family_for_subset,
    is_done,
    pack_dir,
    write_scoreboard,
)


class FamilyMapTests(unittest.TestCase):
    def test_family_for_subset(self):
        self.assertEqual(family_for_subset("1-2"), "staggered")
        self.assertEqual(family_for_subset("2-1"), "staggered")
        self.assertEqual(family_for_subset("3-7"), "continuous")
        self.assertEqual(family_for_subset("4-1"), "complex")
        self.assertEqual(family_for_subset("5-2"), "complex")

    def test_apply_order_excludes_donors(self):
        self.assertEqual(len(APPLY_ORDER), 27)
        for donor in DONORS:
            self.assertNotIn(donor, APPLY_ORDER)

    def test_apply_targets_rejects_donors(self):
        with self.assertRaises(ValueError):
            apply_targets(["1-1"])
        with self.assertRaises(ValueError):
            apply_targets(["3-1"])
        with self.assertRaises(ValueError):
            apply_targets(["5-1"])


class BlueprintTests(unittest.TestCase):
    def test_two_one_blueprint(self):
        meta = json.loads(
            (ROOT / "configs" / "meta" / "tunnel_meta.json").read_text()
        )
        entry = meta["2-1"]
        self.assertEqual(entry["inner_diameter_m"], 5.5)
        self.assertEqual(entry["ring_length_m"], 1.2)
        self.assertEqual(entry["ring_count"], 10)
        self.assertEqual(entry["segment_count"], 6)
        self.assertEqual(entry["k_layout"], "repeating_pattern")
        self.assertEqual(
            entry["orientation_xy"],
            [-0.98915448, -0.14687889],
        )

    def test_pack_dirs_exist(self):
        for family in ("staggered", "continuous", "complex"):
            path = pack_dir(ROOT, family)
            self.assertTrue(path.is_dir(), family)
            self.assertTrue((path / "parameters_sam.json").is_file(), family)


class ResumeTests(unittest.TestCase):
    def test_is_done_reads_performance(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            subset = "3-7"
            perf = (
                root
                / "data"
                / "deployment"
                / subset
                / "evaluation"
                / "performance.md"
            )
            perf.parent.mkdir(parents=True)
            self.assertFalse(is_done(root, subset))
            perf.write_text("# Performance\n\nMean IoU (mIoU): 0.801\n")
            self.assertTrue(is_done(root, subset))

    def test_apply_one_skips_finished(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            subset = "3-7"
            dest = root / "data" / "deployment" / subset
            perf = dest / "evaluation" / "performance.md"
            perf.parent.mkdir(parents=True)
            perf.write_text(
                "# Performance Metrics\n\n"
                "Mean IoU (mIoU): 0.801\n\n"
                "## Per-class IoU\n"
                "- Background: 0.700\n"
                "- K-block: 0.900\n"
            )
            with mock.patch(
                "prior_agent.deployment_best.run_full_pipeline"
            ) as runner:
                entry = apply_one(root, subset)
            runner.assert_not_called()
            self.assertEqual(entry["status"], "skipped")
            self.assertEqual(entry["mIoU"], 0.801)

    def test_apply_one_refuses_donor(self):
        with self.assertRaises(ValueError):
            apply_one(ROOT, "1-1")

    def test_write_scoreboard_includes_donors(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            path = write_scoreboard(
                root,
                [
                    {
                        "subset": "3-7",
                        "family": "continuous",
                        "status": "ran",
                        "mIoU": 0.801,
                        "classes": {"K-block": 0.7, "Background": 0.8},
                    }
                ],
            )
            text = path.read_text()
            self.assertIn("`1-1`", text)
            self.assertIn("`3-1`", text)
            self.assertIn("`5-1`", text)
            self.assertIn("`3-7`", text)
            self.assertIn("0.922", text)
            self.assertIn("0.801", text)

    def test_write_scoreboard_keeps_stored_other_families(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            stored = (
                root
                / "data"
                / "deployment"
                / "1-2"
                / "evaluation"
                / "performance.md"
            )
            stored.parent.mkdir(parents=True)
            stored.write_text(
                "# Performance Metrics\n\n"
                "Mean IoU (mIoU): 0.875\n\n"
                "## Per-class IoU\n"
                "- Background: 0.900\n"
                "- K-block: 0.800\n",
                encoding="utf-8",
            )
            path = write_scoreboard(
                root,
                [
                    {
                        "subset": "3-7",
                        "family": "continuous",
                        "status": "ran",
                        "mIoU": 0.801,
                        "classes": {"K-block": 0.7, "Background": 0.8},
                    }
                ],
            )
            text = path.read_text(encoding="utf-8")
            self.assertIn("`1-2`", text)
            self.assertIn("0.875", text)
            self.assertIn("`3-7`", text)
            self.assertIn("0.801", text)


if __name__ == "__main__":
    unittest.main()
