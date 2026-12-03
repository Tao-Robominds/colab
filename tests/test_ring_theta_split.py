import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "sam4tun" / "staggered"))

from helpers.ring_theta_split import (
    apply_ring_theta_splits,
    normalize_ring_theta_splits,
    split_ring_source_by_theta,
)


class RingThetaSplitTests(unittest.TestCase):
    def test_splits_original_b2_rows_after_the_cycle(self):
        source = np.array([6, 6, 6, 4, 6])
        shifted = np.array([1, 1, 1, 5, 1])
        rings = np.array([2, 2, 2, 2, 3])
        theta = np.array([10.0, 12.4, 13.0, 10.0, 10.0])
        out = split_ring_source_by_theta(
            shifted,
            source,
            rings,
            theta,
            ring=2,
            source_label=6,
            theta_cut=12.4,
            below_label=2,
            at_or_above_label=1,
        )
        np.testing.assert_array_equal(out, np.array([2, 1, 1, 5, 1]))

    def test_normalize_accepts_object_or_list(self):
        one = {"ring": 2, "source_label": 6, "theta": 12.4, "below_label": 2, "at_or_above_label": 1}
        self.assertEqual(normalize_ring_theta_splits(one), [one])
        self.assertEqual(normalize_ring_theta_splits([one, dict(one, ring=5)]), [one, dict(one, ring=5)])
        self.assertEqual(normalize_ring_theta_splits(None), [])
        self.assertEqual(normalize_ring_theta_splits({}), [])

    def test_list_keeps_ring2_when_ring5_added(self):
        # Rows 0-2: ring 2 B2 source; rows 3-4: ring 5 A2 source.
        source = np.array([6, 6, 6, 4, 4])
        labels = np.array([1, 1, 1, 4, 4])
        rings = np.array([2, 2, 2, 5, 5])
        theta = np.array([10.0, 12.4, 13.0, 14.5, 15.2])
        ring2 = {
            "ring": 2,
            "source_label": 6,
            "theta": 12.4,
            "below_label": 2,
            "at_or_above_label": 1,
        }
        ring5 = {
            "ring": 5,
            "source_label": 4,
            "theta": 15.0,
            "below_label": 4,
            "at_or_above_label": 0,
        }
        out_one = apply_ring_theta_splits(labels, source, rings, theta, ring2)
        np.testing.assert_array_equal(out_one, np.array([2, 1, 1, 4, 4]))

        out_both = apply_ring_theta_splits(labels, source, rings, theta, [ring2, ring5])
        np.testing.assert_array_equal(out_both, np.array([2, 1, 1, 4, 0]))
        # Ring-2 rows still follow the 12.4 cut when ring 5 is present.
        np.testing.assert_array_equal(out_both[:3], np.array([2, 1, 1]))


if __name__ == "__main__":
    unittest.main()
