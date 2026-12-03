import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "agents"))
sys.path.insert(0, str(ROOT / "src"))

from prior_agent.opus_splits import (
    RING2_SPLIT,
    propose_full_run,
    validate_second_split,
    write_splits_page,
)


class OpusSplitsTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.root = self.tmp / "repo"
        (self.root / "dikw/wisdom").mkdir(parents=True)

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def _valid_overrides(self, theta=15.0, above=0, below=4):
        return {
            "parameters_denoising.json": {"mask_r_low": 2.7, "mask_r_high": 2.79},
            "parameters_sam.json": {
                "angle": 7.55,
                "dark_lining_below": -1380,
                "mirror_k_geometry": True,
                "proud_radius_m": 0.08,
                "proud_residual_mm": 6.0,
                "ring_label_shifts": {"2": 1},
                "ring_theta_split": [
                    RING2_SPLIT,
                    {
                        "ring": 5,
                        "source_label": 4,
                        "theta": theta,
                        "below_label": below,
                        "at_or_above_label": above,
                    },
                ],
            },
        }

    def test_validate_requires_both_rings_and_real_ids(self):
        self.assertIsNone(validate_second_split(self._valid_overrides()))
        bad = self._valid_overrides()
        bad["parameters_sam.json"]["ring_theta_split"] = [
            {
                "ring": 5,
                "source_label": 4,
                "theta": 15.0,
                "below_label": 4,
                "at_or_above_label": 0,
            }
        ]
        self.assertEqual(validate_second_split(bad), "need_ring2_and_ring5_splits")
        wrong_ids = self._valid_overrides(above=5, below=1)
        self.assertEqual(
            validate_second_split(wrong_ids),
            "ring5_sides_must_be_background_0_and_a2_4",
        )

    def test_propose_rejects_then_accepts(self):
        replies = [
            json.dumps(
                {
                    "action": "full_run",
                    "name": "bad",
                    "rationale": "drop ring2",
                    "predicted_miou": 0.93,
                    "overrides": {
                        "parameters_sam.json": {
                            "ring_theta_split": {
                                "ring": 5,
                                "source_label": 4,
                                "theta": 15.0,
                                "below_label": 4,
                                "at_or_above_label": 0,
                            }
                        }
                    },
                }
            ),
            json.dumps(
                {
                    "action": "full_run",
                    "name": "good",
                    "rationale": "keep both",
                    "predicted_miou": 0.93,
                    "overrides": self._valid_overrides(),
                }
            ),
        ]
        i = {"n": 0}

        def chat(_messages):
            text = replies[min(i["n"], len(replies) - 1)]
            i["n"] += 1
            return text

        action = propose_full_run(chat, "case")
        self.assertEqual(action["name"], "good")
        splits = action["overrides"]["parameters_sam.json"]["ring_theta_split"]
        self.assertEqual(len(splits), 2)
        self.assertEqual(i["n"], 2)

    def test_write_page(self):
        best = {
            "model": "gemini",
            "name": "best",
            "mIoU": 0.922,
            "classes": {"A2-block": 0.891},
        }
        history = [
            {
                "name": "split12_01_x",
                "rationale": "cut",
                "predicted_miou": 0.93,
                "mIoU": 0.921,
                "classes": {"A2-block": 0.9},
                "overrides": self._valid_overrides(),
            }
        ]
        path = write_splits_page(self.root, best, history)
        text = path.read_text()
        self.assertIn("0.921", text)
        self.assertIn("vs prior best", text)


if __name__ == "__main__":
    unittest.main()
