from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "agents"))

from refinement_agent.queue import select_subsets


def _write_perf(root: Path, subset: str, miou: float) -> None:
    path = root / "data" / "deployment" / subset / "evaluation" / "performance.md"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        f"# Performance\n\nMean IoU (mIoU): {miou:.3f}\n\n## Per-class IoU\n- K-block: 0.5\n",
        encoding="utf-8",
    )


class QueueTests(unittest.TestCase):
    def test_staggered_miou_below_selects_known_low_subsets(self):
        # Uses the real deployment scoreboard when present.
        rows = select_subsets(ROOT, family="staggered", miou_below=0.8)
        ids = [row["subset"] for row in rows]
        for expected in ("1-3", "1-4", "1-5", "2-2", "2-5"):
            self.assertIn(expected, ids)
        self.assertNotIn("1-2", ids)
        for row in rows:
            self.assertEqual(row["family"], "staggered")
            self.assertLess(row["mIoU"], 0.8)

    def test_explicit_subset_filters_by_cutoff(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _write_perf(root, "1-3", 0.653)
            _write_perf(root, "1-2", 0.875)
            rows = select_subsets(
                root,
                family="staggered",
                subset_ids=["1-3", "1-2"],
                miou_below=0.8,
            )
            self.assertEqual([r["subset"] for r in rows], ["1-3"])

    def test_family_mismatch_rejected(self):
        with self.assertRaises(ValueError):
            select_subsets(
                ROOT, family="staggered", subset_ids=["3-2"], miou_below=0.8
            )

    def test_skip_omits_subset(self):
        rows = select_subsets(
            ROOT, family="staggered", miou_below=0.8, skip=["1-3"]
        )
        ids = [row["subset"] for row in rows]
        self.assertNotIn("1-3", ids)
        for expected in ("1-4", "1-5", "2-2", "2-5"):
            self.assertIn(expected, ids)


if __name__ == "__main__":
    unittest.main()
