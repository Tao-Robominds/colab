from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "agents"))

from calibration_agent.metrics import (
    METRIC_NAMES,
    block_boundary_pixels,
    depth_edge_pixels,
    extract_features,
    phase_incoherence,
    pq_depth_range,
    pq_fit_residual,
    pq_orient_agreement,
    pq_retention,
    rasterize_segments,
    sc_correspondence,
    sc_edge_support,
    sc_line_boundary_distance,
)


class FormulaTests(unittest.TestCase):
    def test_pq_fit_and_orient(self):
        centres = np.array([[0.0, 0.0, 0.0], [1.0, 0.0, 0.0], [2.0, 0.0, 0.0]])
        fitted = np.array([[0.0, 0.1, 0.0], [1.0, -0.1, 0.0], [2.0, 0.0, 0.0]])
        self.assertAlmostEqual(pq_fit_residual(centres, fitted), 0.2 / 3.0)
        axis = np.array([1.0, 0.0])
        drive = np.array([1.0, 0.0])
        self.assertAlmostEqual(pq_orient_agreement(axis, drive), 1.0)
        self.assertAlmostEqual(pq_orient_agreement(axis, np.array([0.0, 1.0])), 0.0)

    def test_pq_retention_and_depth_range(self):
        self.assertAlmostEqual(pq_retention(np.array([0, 7, 7, 0])), 0.5)
        depth = np.array([[1.0, np.nan], [3.0, 2.0]], dtype=float)
        self.assertAlmostEqual(pq_depth_range(depth), 2.0)

    def test_boundary_edge_and_joint_metrics(self):
        label_map = np.zeros((20, 20), dtype=int)
        label_map[:, 10:] = 1
        depth = np.ones((20, 20), dtype=float)
        depth[:, 10:] = 2.0
        boundary = block_boundary_pixels(label_map)
        edges = depth_edge_pixels(depth, threshold=0.5)
        self.assertTrue(boundary.any())
        self.assertTrue(edges.any())
        support = sc_edge_support(boundary, edges, radius=25)
        self.assertGreater(support, 0.9)

        joints = rasterize_segments(
            [(0, 10, 19, 10)],
            shape=label_map.shape,
        )
        self.assertGreater(sc_correspondence(joints, boundary, tol=15), 0.9)
        dist = sc_line_boundary_distance(joints, boundary, cap=200)
        self.assertLessEqual(dist, 5.0)
        self.assertEqual(sc_correspondence(np.zeros_like(joints), boundary, tol=15), 0.0)
        self.assertEqual(
            sc_line_boundary_distance(np.zeros_like(joints), boundary, cap=200),
            200.0,
        )

    def test_phase_incoherence(self):
        rings = np.array([0, 0, 0, 0, 1, 1, 1, 1, 2, 2, 2, 2])
        labels_ok = np.array([1, 2, 3, 4, 1, 2, 3, 4, 1, 2, 3, 4])
        labels_rot = np.array([1, 2, 3, 4, 2, 3, 4, 1, 4, 1, 2, 3])
        labels_bad = np.array([1, 2, 3, 4, 1, 2, 4, 3, 1, 2, 3, 4])
        theta = np.array([0.0, 1.0, 2.0, 3.0] * 3)
        self.assertEqual(phase_incoherence(rings, labels_ok, n_exp=3, theta=theta), 0.0)
        self.assertEqual(phase_incoherence(rings, labels_rot, n_exp=3, theta=theta), 0.0)
        self.assertGreater(phase_incoherence(rings, labels_bad, n_exp=3, theta=theta), 0.0)


class ExtractorTests(unittest.TestCase):
    def test_extract_features_from_arm(self):
        with tempfile.TemporaryDirectory() as tmp:
            arm = Path(tmp)
            (arm / "evaluation").mkdir()
            unfolding = {
                "pq_fit": 0.12,
                "pq_orient": 0.95,
            }
            (arm / "unfolding_metrics.json").write_text(json.dumps(unfolding) + "\n")
            joints = {
                "segments": [[0, 5, 19, 5]],
                "shape": [20, 20],
            }
            (arm / "detection_joints.json").write_text(json.dumps(joints) + "\n")
            depth = np.ones((20, 20), dtype=np.float32)
            depth[:, 10:] = 3.0
            depth[0, 0] = np.nan
            np.save(arm / "depth_map.npy", depth)
            label_map = np.zeros((20, 20), dtype=np.int32)
            label_map[:, 10:] = 2
            np.save(arm / "label_map.npy", label_map)
            pd.DataFrame({"pred": [0, 7, 7]}).to_csv(arm / "denoised.csv", index=False)
            pd.DataFrame(
                {
                    "Type": ["midpoint", "assume", "horizontal"],
                    "X": [1, 2, 3],
                    "Y": [1, 2, 3],
                }
            ).to_csv(arm / "initial_points.csv", index=False)
            pd.DataFrame(
                {
                    "pred_labels": [0, 1, 2, 1, 2],
                    "pred_rings": [0, 0, 0, 1, 1],
                }
            ).to_csv(arm / "only_label.csv", index=False)
            features = extract_features(
                arm,
                input_point_count=10,
                depth_threshold_high=0.5,
                n_exp=2,
            )
            self.assertEqual(set(features), set(METRIC_NAMES))
            self.assertAlmostEqual(features["pq_fit"], 0.12)
            self.assertAlmostEqual(features["pq_orient"], 0.95)
            self.assertAlmostEqual(features["pq_ret"], 2.0 / 3.0)
            self.assertGreater(features["pq_nan"], 0.0)
            self.assertAlmostEqual(features["pq_depth_range"], 2.0)
            self.assertEqual(features["sc_assume"], 1)
            self.assertGreater(features["sc_fill"], 0.0)
            self.assertGreaterEqual(features["sc_corr"], 0.0)
            self.assertLessEqual(features["sc_dist"], 200.0)


if __name__ == "__main__":
    unittest.main()
