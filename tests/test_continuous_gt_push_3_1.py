from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "agents"))

from prior_agent.continuous_gt_push_3_1 import propose_tries
from prior_agent.plan_rules import (
    MAX_NO_RISE,
    apply_try_result,
    plan_stopped,
    target_for_family,
)

TARGET = target_for_family("continuous")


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

    def test_stop_only_at_target_or_budget(self) -> None:
        self.assertFalse(plan_stopped(0.861, 6, target=TARGET))
        self.assertTrue(plan_stopped(TARGET, 0, target=TARGET))
        self.assertTrue(plan_stopped(0.861, MAX_NO_RISE, target=TARGET))

    def test_propose_tries_for_new_parent_are_fresh(self) -> None:
        done = {"replay_angle_6p00_on_baseline_continuous_pack"}
        first = propose_tries("baseline_continuous_pack", done)
        self.assertTrue(first)
        self.assertNotIn(first[0]["name"], done)
        second = propose_tries("replay_mirror_off_from_baseline", done)
        self.assertTrue(second)
        self.assertTrue(all(spec["name"] not in done for spec in second))
        self.assertTrue(
            any("replay_mirror_off_from_baseline" in spec["name"] for spec in second)
        )


if __name__ == "__main__":
    unittest.main()
