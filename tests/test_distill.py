import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "agents"))
sys.path.insert(0, str(ROOT / "src"))

from prior_agent.distill import distill_tune_experience, extract_model_experience
from prior_agent.experience import experience_stem, load_all_experience_pages


class DistillTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.root = self.tmp / "repo"
        (self.root / "dikw/wisdom").mkdir(parents=True)
        (self.root / "dikw/wisdom/experience").mkdir(parents=True)
        tune = self.root / "data/development/1-1/gemini-3.5-flash/tune"
        tune.mkdir(parents=True)
        (tune / "arm_a_result.json").write_text(
            json.dumps(
                {
                    "name": "arm_a",
                    "mIoU": 0.91,
                    "kept": True,
                    "action": "full_run",
                    "rationale": "mirror on",
                    "overrides": {
                        "parameters_sam.json": {"mirror_k_geometry": True}
                    },
                    "classes": {"A2-block": 0.88},
                    "quality": {
                        "features": {"lining_frac": 0.7, "proud_frac": 0.01},
                        "safeguards": {"ring_coverage_min": 0.6},
                        "intensity_floor": -1200,
                    },
                }
            )
            + "\n"
        )
        (tune / "arm_b_result.json").write_text(
            json.dumps(
                {
                    "name": "arm_b",
                    "mIoU": 0.5,
                    "kept": False,
                    "action": "full_run",
                    "rationale": "bad",
                    "overrides": {
                        "parameters_sam.json": {"wrap_theta": True}
                    },
                    "classes": {"A2-block": 0.1},
                }
            )
            + "\n"
        )

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def test_experience_stem_drops_versions(self):
        self.assertEqual(experience_stem("gpt-5.6-sol"), "gpt")
        self.assertEqual(experience_stem("gemini-3.5-flash"), "gemini")
        self.assertEqual(experience_stem("opus"), "opus")

    def test_extract_gemini_includes_all_scored(self):
        path = extract_model_experience(
            self.root,
            "gemini-3.5-flash",
            display_name="gemini",
        )
        text = path.read_text()
        self.assertEqual(path.name, "staggered_tune_experience_gemini.md")
        self.assertIn("## arm_a", text)
        self.assertIn("## arm_b", text)
        self.assertIn("Kept: false.", text)
        self.assertIn("Mechanism:", text)

    def test_distill_splits_gt_sections_and_loads(self):
        extract_model_experience(
            self.root,
            "gemini-3.5-flash",
            display_name="gemini",
        )
        # Add a kept grok arm that clusters separately.
        grok = self.root / "data/development/1-1/grok/tune"
        grok.mkdir(parents=True)
        (grok / "same_as_gemini_result.json").write_text(
            json.dumps(
                {
                    "name": "same_as_gemini",
                    "mIoU": 0.905,
                    "kept": True,
                    "action": "full_run",
                    "overrides": {
                        "parameters_sam.json": {"mirror_k_geometry": True}
                    },
                    "classes": {"A2-block": 0.87},
                    "quality": {
                        "features": {"lining_frac": 0.71},
                        "safeguards": {"ring_coverage_min": 0.61},
                    },
                }
            )
            + "\n"
        )
        page = distill_tune_experience(self.root)
        text = page.read_text()
        self.assertIn("## GT-free", text)
        self.assertIn("## GT-required", text)
        self.assertIn("Models: gemini, grok", text)
        self.assertNotIn("wrap_theta", text)
        loaded = load_all_experience_pages(self.root)
        self.assertEqual(loaded, text.strip())


if __name__ == "__main__":
    unittest.main()
