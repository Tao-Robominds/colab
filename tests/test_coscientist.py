import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "agents"))
sys.path.insert(0, str(ROOT / "src"))

from prior_agent.coscientist import (
    compare_rankings,
    idea_overrides_key,
    is_falsified,
    run_coscientist,
)


SHARED_A = {
    "parameters_sam.json": {"dark_lining_below": -1370, "proud_radius_m": 0.08}
}
SHARED_B = {
    "parameters_sam.json": {
        "ring_theta_split": {
            "ring": 5,
            "source_label": 4,
            "theta": 15.2,
            "below_label": 0,
            "at_or_above_label": 4,
        }
    }
}
SHARED_C = {
    "parameters_denoising.json": {"mask_r_low": 2.40, "mask_r_high": 2.85}
}
OPUS_ONLY = {"parameters_sam.json": {"proud_radius_m": 0.06}}
GPT_ONLY = {"parameters_sam.json": {"segment_width": 1.2}}
OPUS_EXTRA = {"parameters_sam.json": {"angle": 8.0}}
GPT_EXTRA = {"parameters_sam.json": {"wrap_theta": True}}


def _idea(name: str, overrides: dict, observation: str) -> dict:
    return {
        "observation": observation,
        "falsifier": f"{name} does not raise A2",
        "action": "full_run",
        "name": name,
        "predicted_miou": 0.93,
        "overrides": overrides,
    }


class FakeChat:
    """Scripted co-scientist replies keyed by stage marker in the prompt."""

    def __init__(self, speaker: str):
        self.speaker = speaker
        self.calls = []
        if speaker == "opus":
            self.generate = [
                _idea("shared_a", SHARED_A, "A2 dark bracket"),
                _idea("shared_b", SHARED_B, "ring5 theta pocket"),
                _idea("shared_c", SHARED_C, "mask width"),
                _idea("opus_only", OPUS_ONLY, "proud down"),
                _idea("opus_extra", OPUS_EXTRA, "angle nudge"),
                _idea(
                    "opus_denoise",
                    {"parameters_denoising.json": {"mask_theta_low": 0.1}},
                    "theta mask",
                ),
            ]
            # Prefer A > B > C so overlap order is A,B,C
            self.prefer = {
                "shared_a": 3,
                "shared_b": 2,
                "shared_c": 1,
                "opus_only": 0,
                "opus_extra": -1,
                "opus_denoise": -2,
                "evolved_opus": 4,
            }
            self.agree_first = [
                {"name": "shared_a", "overrides": SHARED_A},
                {"name": "opus_only", "overrides": OPUS_ONLY},
            ]
        else:
            self.generate = [
                _idea("shared_a", SHARED_A, "A2 dark bracket"),
                _idea("shared_b", SHARED_B, "ring5 theta pocket"),
                _idea("shared_c", SHARED_C, "mask width"),
                _idea("gpt_only", GPT_ONLY, "segment width"),
                _idea("gpt_extra", GPT_EXTRA, "wrap"),
                _idea(
                    "gpt_denoise",
                    {"parameters_denoising.json": {"mask_r_high": 2.90}},
                    "outer mask",
                ),
            ]
            # Prefer B > A > C so overlap order differs
            self.prefer = {
                "shared_b": 3,
                "shared_a": 2,
                "shared_c": 1,
                "gpt_only": 0,
                "gpt_extra": -1,
                "gpt_denoise": -2,
                "evolved_gpt": 4,
            }
            self.agree_first = [
                {"name": "shared_a", "overrides": SHARED_A},
                {"name": "gpt_only", "overrides": GPT_ONLY},
            ]

    def __call__(self, messages):
        prompt = messages[0]["content"]
        self.calls.append(prompt)
        if "COSCIENTIST_STAGE: generate" in prompt:
            return json.dumps({"ideas": self.generate})
        if "COSCIENTIST_STAGE: reflect" in prompt:
            reviews = []
            for idea in self.generate:
                reviews.append(
                    {"name": idea["name"], "keep": True, "reason": "ok"}
                )
            # Also keep evolved names if present
            reviews.append(
                {
                    "name": f"evolved_{self.speaker.split('-')[0]}",
                    "keep": True,
                    "reason": "ok",
                }
            )
            if self.speaker == "opus":
                reviews.append(
                    {"name": "evolved_opus", "keep": True, "reason": "ok"}
                )
            else:
                reviews.append(
                    {"name": "evolved_gpt", "keep": True, "reason": "ok"}
                )
            return json.dumps({"reviews": reviews})
        if "COSCIENTIST_STAGE: pairwise" in prompt:
            data_a = prompt.split("Idea A:\n", 1)[1]
            brief_a = json.loads(data_a.split("\n\nIdea B:\n", 1)[0])
            brief_b = json.loads(
                data_a.split("\n\nIdea B:\n", 1)[1].split("\n\n", 1)[0]
            )
            score_a = self.prefer.get(brief_a["name"], 0)
            score_b = self.prefer.get(brief_b["name"], 0)
            winner = brief_a["name"] if score_a >= score_b else brief_b["name"]
            return json.dumps({"winner": winner, "reason": "preference"})
        if "COSCIENTIST_STAGE: meta_review" in prompt:
            return json.dumps(
                {"note": f"{self.speaker}: prefer targeted ring5 over dark cut"}
            )
        if "COSCIENTIST_STAGE: evolve" in prompt:
            name = "evolved_opus" if self.speaker == "opus" else "evolved_gpt"
            overrides = (
                {"parameters_sam.json": {"proud_residual_mm": 4.0}}
                if self.speaker == "opus"
                else {"parameters_sam.json": {"proud_residual_mm": 5.0}}
            )
            return json.dumps(
                {
                    "ideas": [
                        _idea(name, overrides, "evolved proud residual"),
                        _idea(
                            name + "_b",
                            {
                                "parameters_denoising.json": {
                                    "mask_r_low": 2.35,
                                    "mask_r_high": 2.80,
                                }
                            },
                            "evolved mask",
                        ),
                    ]
                }
            )
        if "COSCIENTIST_STAGE: agree" in prompt:
            return json.dumps({"picks": self.agree_first})
        raise AssertionError(f"unexpected stage for {self.speaker}")


class CoscientistTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.root = self.tmp / "repo"
        self._seed_repo(self.root)

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def _seed_repo(self, root: Path):
        (root / "dikw/wisdom").mkdir(parents=True)
        (root / "dikw/wisdom/experience").mkdir(parents=True)
        (root / "dikw/wisdom/experience/staggered_tune_experience_failures.md").write_text(
            "# Failures\n\nRing5 wide shift failed.\n"
        )
        (root / "dikw/wisdom/experience/staggered_tune_experience_opus.md").write_text(
            "# Opus\n\nBest near 0.921.\n"
        )
        (root / "dikw/wisdom/staggered_tune_experience.md").write_text(
            "# Staggered tune experience\n\n## GT-required\n\nBest near 0.921.\n"
        )
        tune = root / "data/development/1-1/opus/tune"
        tune.mkdir(parents=True)
        (tune / "seed_result.json").write_text(
            json.dumps(
                {
                    "name": "seed",
                    "mIoU": 0.921,
                    "classes": {"Background": 0.91, "A2-block": 0.89},
                    "overrides": {
                        "parameters_sam.json": {"dark_lining_below": -1400}
                    },
                    "action": "full_run",
                }
            )
            + "\n"
        )

    def test_falsified_ring5_wide_shift(self):
        self.assertTrue(
            is_falsified(
                {"parameters_sam.json": {"ring_label_shifts": {"5": 1}}}
            )
        )
        self.assertTrue(
            is_falsified({"parameters_sam.json": {"mirror_k_geometry": False}})
        )
        self.assertFalse(is_falsified(SHARED_A))

    def test_partial_overlap_different_rank_one_agreed(self):
        opus = FakeChat("opus")
        gpt = FakeChat("gpt-5.6-sol")
        report = run_coscientist(
            self.root,
            chats={"opus": opus, "gpt-5.6-sol": gpt},
        )
        comparison = report["comparison"]
        self.assertGreaterEqual(comparison["overlap_count"], 3)
        self.assertFalse(comparison["same_rank"])
        self.assertEqual(len(report["agreed"]), 1)
        self.assertEqual(idea_overrides_key(report["agreed"][0]), json.dumps(SHARED_A, sort_keys=True))
        self.assertFalse(report["runner_called"])
        page = Path(report["page"])
        self.assertTrue(page.is_file())
        text = page.read_text()
        self.assertIn("Same rank on overlap: False", text)
        self.assertIn("1 shared full_run", text)
        self.assertIn("Pipeline not started", text)
        # Sanity: direct compare helper matches report
        direct = compare_rankings(
            report["loops"]["opus"]["ideas"],
            report["loops"]["gpt-5.6-sol"]["ideas"],
        )
        self.assertEqual(direct["overlap_count"], comparison["overlap_count"])


if __name__ == "__main__":
    unittest.main()
