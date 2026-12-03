from __future__ import annotations

import importlib.util
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _load_cleaner():
    path = ROOT / ".cursor" / "rules" / "private" / "clean_below_floor.py"
    spec = importlib.util.spec_from_file_location("clean_below_floor", path)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    sys.modules["clean_below_floor"] = mod
    spec.loader.exec_module(mod)
    return mod


class CleanBelowFloorTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.clean = _load_cleaner()

    def test_continuous_promotes_kept_tip_above_baseline(self) -> None:
        previous = self.clean.existing_stored_best().get("continuous")
        self.assertIsNotNone(previous)
        assert previous is not None

        # Even when previous is only the labelled baseline, discover the kept tip.
        baseline_prev = self.clean.FamilyState(
            family="continuous",
            scan="3-1",
            case="continuous",
            pack="configs/families/continuous",
            floor=0.850,
            best_miou=0.850,
            best_arm="data/development/3-1/baseline",
            pain=list(previous.pain),
        )
        state = self.clean.build_family("continuous", baseline_prev)
        self.assertIsNotNone(state)
        assert state is not None
        self.assertAlmostEqual(state.best_miou, 0.872, places=3)
        self.assertIn("replay_template_scale_1p02_on_best", state.best_arm)
        self.assertTrue(state.gain)
        self.assertAlmostEqual(state.gain[0].parent_miou, 0.850, places=3)
        self.assertAlmostEqual(state.gain[-1].new_miou, 0.872, places=3)
        self.assertTrue(state.gain_ok)
        # Historic pain stays (edit name lives in PainLine.scan).
        self.assertTrue(any("mask_r" in p.scan for p in state.pain))


if __name__ == "__main__":
    unittest.main()
