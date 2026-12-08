from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "agents"))

from refinement_agent.queue import is_finished_subset, select_subsets


def _write_perf(root: Path, subset: str, miou: float) -> None:
    path = root / "data" / "deployment" / subset / "evaluation" / "performance.md"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        f"# Performance\n\nMean IoU (mIoU): {miou:.3f}\n\n## Per-class IoU\n- K-block: 0.5\n",
        encoding="utf-8",
    )


def _write_finished_ledger(root: Path, model: str, subset: str) -> None:
    path = root / "data" / "refinement" / model / subset / "refinement.md"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        f"# Refinement {subset}\n\n"
        "Stop: 5 consecutive proxy no-rises (limit 5). Tries so far: 5.\n",
        encoding="utf-8",
    )


class QueueTests(unittest.TestCase):
    def test_staggered_selects_all_family_subsets(self):
        rows = select_subsets(ROOT, family="staggered")
        ids = [row["subset"] for row in rows]
        self.assertIn("1-2", ids)
        self.assertIn("1-4", ids)
        for row in rows:
            self.assertEqual(row["family"], "staggered")
            self.assertIn("mIoU", row)

    def test_explicit_subset_keeps_low_miou(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _write_perf(root, "1-3", 0.653)
            _write_perf(root, "1-2", 0.875)
            rows = select_subsets(
                root,
                family="staggered",
                subset_ids=["1-3", "1-2"],
            )
            self.assertEqual([r["subset"] for r in rows], ["1-3", "1-2"])

    def test_family_mismatch_rejected(self):
        with self.assertRaises(ValueError):
            select_subsets(ROOT, family="staggered", subset_ids=["3-2"])

    def test_skip_omits_subset(self):
        rows = select_subsets(ROOT, family="staggered", skip=["1-2"])
        ids = [row["subset"] for row in rows]
        self.assertNotIn("1-2", ids)
        self.assertIn("2-1", ids)

    def test_finished_ledger_skipped_for_model(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _write_perf(root, "1-2", 0.875)
            _write_perf(root, "2-1", 0.849)
            _write_finished_ledger(root, "gpt", "1-2")
            rows = select_subsets(
                root,
                family="staggered",
                subset_ids=["1-2", "2-1"],
                model="gpt",
            )
            self.assertEqual([r["subset"] for r in rows], ["2-1"])
            self.assertTrue(is_finished_subset(root, "gpt", "1-2"))
            self.assertFalse(is_finished_subset(root, "gpt", "2-1"))


if __name__ == "__main__":
    unittest.main()
