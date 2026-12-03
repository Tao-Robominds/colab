from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "agents"))

from prior_agent.dikw import rebuild_tune_shelves


def _write_result(path: Path, **fields) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(fields, indent=2) + "\n")


class RebuildTuneShelvesTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        (self.root / "dikw/wisdom").mkdir(parents=True)
        (self.root / "dikw/wisdom/staggered_tune_experience.md").write_text(
            "# distilled experience\n"
        )
        (self.root / "dikw/wisdom/keep_me.txt").write_text("untouched\n")
        self.wisdom_before = {
            path.relative_to(self.root / "dikw/wisdom"): path.read_bytes()
            for path in (self.root / "dikw/wisdom").rglob("*")
            if path.is_file()
        }
        grok = self.root / "data/development/1-1/grok/tune"
        opus = self.root / "data/development/1-1/opus/tune"
        _write_result(
            grok / "a45_result.json",
            name="a45",
            mIoU=0.917,
            spill=0,
            kept=True,
            action="full_run",
            source_arm="a44",
            overrides={"parameters_sam.json": {"angle": 6.5}},
            classes={
                "Background": 0.99,
                "K-block": 0.91,
                "B1-block": 0.90,
                "A1-block": 0.89,
                "A2-block": 0.88,
                "A3-block": 0.87,
                "B2-block": 0.86,
            },
        )
        _write_result(
            opus / "best_arm_result.json",
            name="best_arm",
            mIoU=0.920,
            spill=1,
            kept=True,
            action="full_run",
            source_stack="a45_pack",
            overrides={"parameters_denoising.json": {"mask_min": 2.71}},
            classes={
                "Background": 0.99,
                "K-block": 0.92,
                "B1-block": 0.91,
                "A1-block": 0.90,
                "A2-block": 0.89,
                "A3-block": 0.88,
                "B2-block": 0.87,
            },
        )

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def test_rebuild_shapes_and_idempotence(self) -> None:
        written = rebuild_tune_shelves(self.root, "1-1")
        data = written["data"].read_text()

        self.assertEqual(set(written), {"data"})
        self.assertIn("0.920", data)
        self.assertIn("best_arm", data)
        self.assertIn("0.917", data)
        self.assertIn("| opus | `best_arm` | 0.920 |", data)
        self.assertNotIn("overrides", data.lower())
        self.assertNotIn("mask_min", data)

        first = written["data"].read_text()
        rebuild_tune_shelves(self.root, "1-1")
        self.assertEqual(first, written["data"].read_text())
        self.assertEqual(written["data"].read_text().count("| opus | `best_arm` | 0.920 |"), 1)

        wisdom_after = {
            path.relative_to(self.root / "dikw/wisdom"): path.read_bytes()
            for path in (self.root / "dikw/wisdom").rglob("*")
            if path.is_file()
        }
        self.assertEqual(self.wisdom_before, wisdom_after)
        self.assertFalse((self.root / "dikw/information").exists())
        self.assertFalse((self.root / "dikw/knowledge").exists())
        self.assertTrue(written["data"].name.endswith("1_1_gt_tune.md"))


if __name__ == "__main__":
    unittest.main()
