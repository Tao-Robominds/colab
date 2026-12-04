from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "agents"))

from prior_agent.gt_push import rebuild_gt_shelves


def _write_result(path: Path, **fields) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(fields, indent=2) + "\n")


class RebuildGtShelvesTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        (self.root / "dikw/wisdom").mkdir(parents=True)
        (self.root / "dikw/wisdom/keep_me.txt").write_text("untouched\n")
        self.wisdom_before = {
            path.relative_to(self.root / "dikw/wisdom"): path.read_bytes()
            for path in (self.root / "dikw/wisdom").rglob("*")
            if path.is_file()
        }
        tune = self.root / "data/development/3-1/grok/tune"
        _write_result(
            tune / "replay_k_height_840_on_best_result.json",
            arm="replay_k_height_840_on_best",
            model="grok",
            mIoU=0.874,
            spill=0,
            kept=True,
            action="replay",
            parent="replay_template_scale_1p02_on_best",
            family="continuous",
            classes={
                "Background": 0.84,
                "K-block": 0.79,
                "B1-block": 0.89,
                "A1-block": 0.91,
                "A2-block": 0.83,
                "A3-block": 0.92,
                "B2-block": 0.93,
            },
        )

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def test_rebuild_gt_shelves_writes_data_only(self) -> None:
        written = rebuild_gt_shelves(self.root, tunnel_id="3-1", model_id="grok")
        data = written["data"].read_text()

        self.assertEqual(set(written), {"data"})
        self.assertIn("0.874", data)
        self.assertIn("replay_k_height_840_on_best", data)
        self.assertIn("Family `continuous`", data)
        self.assertIn("6-class", data)
        self.assertNotIn("Family `complex`", data)

        first = written["data"].read_text()
        rebuild_gt_shelves(self.root, tunnel_id="3-1", model_id="grok")
        self.assertEqual(first, written["data"].read_text())

        wisdom_after = {
            path.relative_to(self.root / "dikw/wisdom"): path.read_bytes()
            for path in (self.root / "dikw/wisdom").rglob("*")
            if path.is_file()
        }
        self.assertEqual(self.wisdom_before, wisdom_after)
        self.assertFalse((self.root / "dikw/information").exists())
        self.assertTrue(written["data"].name.endswith("3_1_gt_tune.md"))


if __name__ == "__main__":
    unittest.main()
