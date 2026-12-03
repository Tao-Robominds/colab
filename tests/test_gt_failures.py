from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "agents"))

from prior_agent.failures import (
    candidate_fixes,
    render_failures_experience,
    summarize_class_failures,
    write_failures_page,
)


class GtFailureExperienceTests(unittest.TestCase):
    def test_a2_background_swap_names_ring_and_candidates(self) -> None:
        # 8 points: four GT A2, two predicted Background on ring 5 / theta 15.2
        gt = np.array([4, 4, 4, 4, 1, 1, 0, 0])
        pred = np.array([4, 4, 0, 0, 1, 1, 0, 0])
        rings = np.array([5, 5, 5, 5, 1, 1, 0, 0])
        theta = np.array([15.1, 15.2, 15.2, 15.3, 8.1, 8.2, 1.0, 1.1])
        summary = summarize_class_failures(gt, pred, rings, theta, 4)
        self.assertEqual(summary["class_name"], "A2-block")
        self.assertEqual(summary["fn_partner_name"], "Background")
        self.assertEqual(summary["miss_ring"], 5)
        self.assertEqual(summary["miss_theta_low"], 15.0)
        self.assertEqual(summary["miss_theta_high"], 15.5)
        moves = {c["move"] for c in candidate_fixes(summary)}
        self.assertIn("dark_lining_below", moves)
        self.assertIn("ring_theta_split", moves)
        self.assertTrue(all(c["falsifier"] for c in candidate_fixes(summary)))
        continuous_moves = {c["move"] for c in candidate_fixes(summary, family="continuous")}
        self.assertNotIn("dark_lining_below", continuous_moves)
        self.assertNotIn("ring_theta_split", continuous_moves)
        self.assertNotIn("ring_label_shifts", continuous_moves)
        page = render_failures_experience([summary], arm_ref="arm/demo")
        self.assertIn("A2-block", page)
        self.assertIn("Background", page)
        self.assertIn("dark_lining_below", page)
        self.assertIn("Falsifier:", page)

    def test_k_neighbour_swap_prefers_mirror_not_mask(self) -> None:
        gt = np.array([1, 1, 1, 1, 6, 6])
        pred = np.array([1, 6, 6, 6, 6, 6])
        rings = np.array([1, 1, 1, 1, 1, 1])
        theta = np.array([8.1, 8.2, 8.2, 8.3, 8.1, 8.2])
        summary = summarize_class_failures(gt, pred, rings, theta, 1)
        self.assertEqual(summary["fn_partner_name"], "B2-block")
        moves = {c["move"] for c in candidate_fixes(summary)}
        self.assertIn("mirror_k_geometry", moves)
        self.assertIn("ring_label_shifts", moves)
        self.assertNotIn("mask_r_low", moves)

    def test_write_leaves_existing_experience_bytes(self) -> None:
        tmp = Path(tempfile.mkdtemp())
        wisdom = tmp / "dikw/wisdom"
        archive = tmp / "dikw/wisdom/experience"
        wisdom.mkdir(parents=True)
        archive.mkdir(parents=True)
        existing = {
            "staggered_tune_experience_grok.md": b"grok page\n",
            "staggered_tune_experience_opus.md": b"opus page\n",
            "staggered_tune_experience_gpt.md": b"gpt page\n",
        }
        for name, body in existing.items():
            (archive / name).write_bytes(body)

        scan = tmp / "data/scans/1-1.txt"
        scan.parent.mkdir(parents=True)
        # six-column scan rows: x y z intensity label ring
        scan.write_text(
            "\n".join(
                [
                    "0 0 0 0 4 5",
                    "0 0 0 0 4 5",
                    "0 0 0 0 4 5",
                    "0 0 0 0 1 1",
                    "0 0 0 0 1 1",
                    "0 0 0 0 0 0",
                ]
            )
            + "\n"
        )
        arm = (
            tmp
            / "data/development/1-1/gemini-3.5-flash/tune"
            / "replay_dark_m1380_on_sol_pack_mask270_279"
        )
        arm.mkdir(parents=True)
        # final.csv: x,y,z,intensity,r,theta,h,pred,pred_ring
        (arm / "final.csv").write_text(
            "x,y,z,intensity,r,theta,h,pred,pred_ring\n"
            "0,0,0,0,2.7,15.2,0,4,5\n"
            "0,0,0,0,2.7,15.2,0,0,5\n"
            "0,0,0,0,2.7,15.3,0,0,5\n"
            "0,0,0,0,2.7,8.2,0,6,1\n"
            "0,0,0,0,2.7,8.2,0,1,1\n"
            "0,0,0,0,2.7,1.0,0,0,0\n"
        )
        before = {name: (archive / name).read_bytes() for name in existing}
        out = write_failures_page(tmp)
        self.assertTrue(out.is_file())
        self.assertEqual(out.parent, archive)
        self.assertIn("A2-block", out.read_text())
        self.assertIn("K-block", out.read_text())
        for name, body in before.items():
            self.assertEqual((archive / name).read_bytes(), body)


if __name__ == "__main__":
    unittest.main()
