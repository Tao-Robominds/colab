from __future__ import annotations

import sys
import unittest
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "agents"))

from calibration_agent.sampler import (
    apply_unit_vector,
    discovered_bounds,
    is_valid_theta,
    map_unit_to_theta,
    max_uncertainty_candidate,
    scale_to_unit,
    support_for_anchor,
)


class SupportTests(unittest.TestCase):
    def test_support_keys_present_in_anchor(self):
        anchor = {
            "parameters_denoising.json": {
                "mask_r_low": 2.7,
                "mask_r_high": 2.79,
                "grad_threshold": 0.2,
            },
            "parameters_sam.json": {
                "angle": 7.55,
                "dark_lining_below": -1380,
                "segment_order": ["K", "B1"],
            },
            "parameters_unfolding.json": {
                "ransac_threshold": 1.0,
                "diameter": 5.5,
            },
        }
        support = support_for_anchor("staggered", anchor)
        names = {spec["name"] for spec in support}
        self.assertIn("mask_r_low", names)
        self.assertIn("mask_r_high", names)
        self.assertIn("angle", names)
        self.assertIn("dark_lining_below", names)
        self.assertIn("grad_threshold", names)
        self.assertIn("ransac_threshold", names)
        self.assertNotIn("segment_order", names)
        self.assertNotIn("diameter", names)

    def test_continuous_mask_band_is_narrower(self):
        anchor = {
            "parameters_denoising.json": {
                "mask_r_low": 2.85,
                "mask_r_high": 3.0,
                "mask_theta_low": 1.55,
                "mask_theta_high": 17.15,
            },
            "parameters_sam.json": {
                "template_scale": 1.02,
                "K_height": 860.0,
                "crop_taper_mm": 800,
            },
        }
        support = support_for_anchor("continuous", anchor)
        by_name = {spec["name"]: spec for spec in support}
        half = (by_name["mask_r_low"]["high"] - by_name["mask_r_low"]["low"]) / 2
        self.assertAlmostEqual(half, 0.10)
        self.assertIn("mask_theta_low", by_name)
        self.assertIn("template_scale", by_name)


class MappingTests(unittest.TestCase):
    def test_unit_midpoint_returns_anchor(self):
        support = [
            {
                "name": "mask_r_low",
                "file": "parameters_denoising.json",
                "low": 2.55,
                "high": 2.85,
                "anchor": 2.7,
            },
            {
                "name": "angle",
                "file": "parameters_sam.json",
                "low": 5.55,
                "high": 9.55,
                "anchor": 7.55,
            },
        ]
        theta = map_unit_to_theta(np.array([0.5, 0.5]), support)
        self.assertAlmostEqual(theta["mask_r_low"], 2.7)
        self.assertAlmostEqual(theta["angle"], 7.55)

    def test_apply_unit_vector_leaves_frozen_keys(self):
        anchor = {
            "parameters_denoising.json": {
                "mask_r_low": 2.7,
                "mask_r_high": 2.79,
                "grad_threshold": 0.2,
            },
            "parameters_sam.json": {
                "angle": 7.55,
                "segment_order": ["K", "B1"],
            },
        }
        support = support_for_anchor("staggered", anchor)
        unit = np.zeros(len(support))
        pack, theta = apply_unit_vector(anchor, support, unit)
        self.assertEqual(pack["parameters_sam.json"]["segment_order"], ["K", "B1"])
        self.assertLess(theta["mask_r_low"], 2.7)
        self.assertAlmostEqual(
            pack["parameters_denoising.json"]["mask_r_low"],
            theta["mask_r_low"],
        )

    def test_inverted_mask_band_is_invalid(self):
        theta = {"mask_r_low": 2.9, "mask_r_high": 2.7}
        self.assertFalse(is_valid_theta(theta))
        self.assertTrue(is_valid_theta({"mask_r_low": 2.7, "mask_r_high": 2.9}))


class BoundsTests(unittest.TestCase):
    def test_discovered_bounds_from_completed(self):
        support = [
            {
                "name": "a",
                "file": "parameters_denoising.json",
                "low": 0.0,
                "high": 1.0,
                "anchor": 0.5,
            },
            {
                "name": "b",
                "file": "parameters_sam.json",
                "low": 10.0,
                "high": 20.0,
                "anchor": 15.0,
            },
        ]
        vectors = [
            {"a": 0.2, "b": 12.0},
            {"a": 0.8, "b": 18.0},
            {"a": 0.4, "b": 14.0},
        ]
        bounds = discovered_bounds(vectors, support)
        self.assertAlmostEqual(bounds["a"]["low"], 0.2)
        self.assertAlmostEqual(bounds["a"]["high"], 0.8)
        self.assertAlmostEqual(bounds["b"]["low"], 12.0)
        self.assertAlmostEqual(bounds["b"]["high"], 18.0)


class AcquisitionTests(unittest.TestCase):
    def test_max_uncertainty_avoids_near_duplicates(self):
        support = [
            {
                "name": "a",
                "file": "parameters_denoising.json",
                "low": 0.0,
                "high": 1.0,
                "anchor": 0.5,
            },
            {
                "name": "b",
                "file": "parameters_sam.json",
                "low": 0.0,
                "high": 1.0,
                "anchor": 0.5,
            },
        ]
        bounds = {
            "a": {"low": 0.0, "high": 1.0},
            "b": {"low": 0.0, "high": 1.0},
        }
        completed = [
            {"a": 0.1, "b": 0.1},
            {"a": 0.9, "b": 0.9},
            {"a": 0.1, "b": 0.9},
            {"a": 0.9, "b": 0.1},
        ]
        y = np.array([0.5, 0.6, 0.55, 0.58])
        rng = np.random.default_rng(0)
        chosen = max_uncertainty_candidate(
            completed,
            y,
            support,
            bounds,
            n_candidates=512,
            min_chebyshev=0.02,
            rng=rng,
        )
        unit_done = np.array([scale_to_unit(v, support) for v in completed])
        unit_chosen = scale_to_unit(chosen, support)
        dists = np.max(np.abs(unit_done - unit_chosen), axis=1)
        self.assertTrue(np.all(dists >= 0.02 - 1e-12))


if __name__ == "__main__":
    unittest.main()
