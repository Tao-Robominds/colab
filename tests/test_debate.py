import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "agents"))
sys.path.insert(0, str(ROOT / "src"))

from prior_agent.debate import (
    proposals_agree,
    run_agreed_full,
    run_debate,
    write_agreed_page,
)


class DebateTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.root = self.tmp / "repo"
        self._seed_repo(self.root)
        self.runner_calls = []

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def _seed_repo(self, root: Path):
        (root / "dikw/wisdom").mkdir(parents=True)
        (root / "dikw/wisdom/experience").mkdir(parents=True)
        (root / "dikw/wisdom/experience/staggered_tune_experience_failures.md").write_text(
            "# Failures\n\nA2/Background ring5 theta around 15 failed.\n"
        )
        (root / "dikw/wisdom/experience/staggered_tune_experience_opus.md").write_text(
            "# Opus\n\nBest near 0.921.\n"
        )
        (root / "dikw/wisdom/staggered_tune_experience.md").write_text(
            "# Staggered tune experience\n\n## GT-required\n\nBest near 0.921.\n"
        )
        (root / "configs/families/staggered").mkdir(parents=True)
        for name, body in {
            "parameters_family.json": {"family_mode": "staggered"},
            "parameters_sam.json": {"AB_height": 3239.77, "angle": 7.52},
            "parameters_denoising.json": {
                "mask_r_low": 2.32,
                "mask_r_high": 2.79,
            },
            "parameters_enhancing.json": {"window_size": 9},
            "parameters_detecting.json": {"binary_threshold": 127},
            "parameters_unfolding.json": {"delta": 0.005},
        }.items():
            (root / "configs/families/staggered" / name).write_text(
                json.dumps(body) + "\n"
            )
        (root / "data/scans").mkdir(parents=True)
        (root / "data/scans/1-1.txt").write_text("0 0 0 2.75 0 0\n")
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

    def _proposal(self, name: str, dark: int, diagnosis: str) -> str:
        return json.dumps(
            {
                "diagnosis": diagnosis,
                "action": "full_run",
                "name": name,
                "rationale": diagnosis,
                "predicted_miou": 0.94,
                "overrides": {
                    "parameters_sam.json": {"dark_lining_below": dark}
                },
            }
        )

    def test_disagree_once_then_agree_runs_once(self):
        opus_replies = [
            self._proposal("opus_r0", -1450, "A2 ring bleed"),
            self._proposal("opus_r1", -1500, "Accept GPT dark floor"),
        ]
        gpt_replies = [
            self._proposal("gpt_r0", -1500, "Dark floor too high"),
            self._proposal("gpt_r1", -1500, "Keep dark floor"),
        ]
        opus_i = {"n": 0}
        gpt_i = {"n": 0}

        def opus_chat(_messages):
            text = opus_replies[min(opus_i["n"], len(opus_replies) - 1)]
            opus_i["n"] += 1
            return text

        def gpt_chat(_messages):
            text = gpt_replies[min(gpt_i["n"], len(gpt_replies) - 1)]
            gpt_i["n"] += 1
            return text

        def fake_run(root, tune_root, name, params_dir, scan_path, subset_id):
            self.runner_calls.append(name)
            dest = tune_root / name
            dest.mkdir(parents=True, exist_ok=True)
            eval_dir = dest / "evaluation"
            eval_dir.mkdir(parents=True, exist_ok=True)
            (dest / "final.csv").write_text(
                "h,theta,r,pred,pred_ring,intensity\n0,0,2.75,0,-1,-100\n"
            )
            (eval_dir / "performance.md").write_text(
                "# Performance\n"
                "## Overall Metrics\n"
                "- Mean IoU (mIoU): 0.930\n"
                "## Per-class IoU\n"
                "- Background: 0.920\n"
                "- A2-block: 0.900\n"
            )
            return dest

        debate = run_debate(
            self.root,
            chats={"opus": opus_chat, "gpt-5.6-sol": gpt_chat},
        )
        self.assertFalse(
            proposals_agree(
                debate["history"][0]["proposal"],
                debate["history"][1]["proposal"],
            )
        )
        self.assertTrue(debate["agreed"])
        self.assertEqual(opus_i["n"], 2)
        self.assertEqual(gpt_i["n"], 2)
        self.assertEqual(len(self.runner_calls), 0)

        result = run_agreed_full(
            self.root,
            debate["action"],
            run_full=fake_run,
        )
        self.assertEqual(self.runner_calls, [debate["action"]["name"]])
        self.assertEqual(result["mIoU"], 0.930)
        page = write_agreed_page(self.root, debate, result)
        text = page.read_text()
        self.assertIn("0.930", text)
        self.assertIn("Both models matched", text)

    def test_no_agreement_skips_runner(self):
        def always_left(_messages):
            return self._proposal("left", -1400, "left")

        def always_right(_messages):
            return self._proposal("right", -1600, "right")

        debate = run_debate(
            self.root,
            chats={"opus": always_left, "gpt-5.6-sol": always_right},
            max_rounds=3,
        )
        self.assertFalse(debate["agreed"])
        self.assertIsNone(debate["action"])
        page = write_agreed_page(self.root, debate, None)
        self.assertIn("No matching full_run", page.read_text())
        self.assertEqual(self.runner_calls, [])


if __name__ == "__main__":
    unittest.main()
