from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "agents"))

from prior_agent.plan_rules import CONTINUOUS_UNSUPPORTED_SAM
from prior_agent.runner import filter_overrides


class ContinuousSamFilterTests(unittest.TestCase):
    def test_unsupported_set_is_ring_layout_only(self):
        self.assertEqual(
            CONTINUOUS_UNSUPPORTED_SAM,
            frozenset({"ring_label_shifts", "ring_theta_split"}),
        )

    def test_continuous_allows_dark_and_proud_keys(self):
        cleaned = filter_overrides(
            {
                "parameters_sam.json": {
                    "dark_lining_below": -1380,
                    "proud_radius_m": 0.1,
                    "proud_residual_mm": 6.0,
                }
            },
            family="continuous",
        )
        sam = cleaned["parameters_sam.json"]
        self.assertEqual(sam["dark_lining_below"], -1380)
        self.assertEqual(sam["proud_radius_m"], 0.1)
        self.assertEqual(sam["proud_residual_mm"], 6.0)

    def test_continuous_still_rejects_ring_layout_keys(self):
        with self.assertRaises(ValueError):
            filter_overrides(
                {"parameters_sam.json": {"ring_label_shifts": {"2": 1}}},
                family="continuous",
            )
        with self.assertRaises(ValueError):
            filter_overrides(
                {
                    "parameters_sam.json": {
                        "ring_theta_split": {
                            "ring": 2,
                            "source_label": 6,
                            "theta": 12.4,
                            "below_label": 2,
                            "at_or_above_label": 1,
                        }
                    }
                },
                family="continuous",
            )


if __name__ == "__main__":
    unittest.main()
