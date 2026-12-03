import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "agents"))
sys.path.insert(0, str(ROOT / "src"))

from prior_agent.artifacts import diff_stage_products, write_arm_diff
from prior_agent.client import parse_action
from prior_agent.experience import experience_path, load_all_experience_pages, render_experience_page
from prior_agent.loop import load_prior_best, run_episode, seal_prediction
from prior_agent.prompt import TRACKED_INSTRUCTIONS
from prior_agent.runner import (
    filter_overrides,
    model_slug,
    relay_output,
    start_stage_from_overrides,
)

EXPERIENCE_PROSE = (
    "Mechanism: Sparse lining from a tight mask.\n"
    "Observable signature: Lining fraction low.\n"
    "Intervention: Widen the mid radial mask.\n"
    "Applicability: Current denoise pack below mid band.\n"
    "Predicted response: Lining fraction rises.\n"
    "Falsifier: Lining fraction stays flat.\n"
)


class PriorAgentTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.root = self.tmp / "repo"
        self._seed_repo(self.root)
        self.calls = []
        self.runner_called_after_prediction = []

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def _seed_repo(self, root: Path):
        (root / ".cursor/rules/private").mkdir(parents=True)
        (root / ".cursor/rules/private/identity.mdc").write_text(
            "---\nalwaysApply: true\n---\n\nI pursue novelty through evidence.\n"
        )
        (root / "dikw/wisdom").mkdir(parents=True)
        (root / "dikw/wisdom/experience").mkdir(parents=True)
        grok_page = (
            "# Staggered tune experience (grok)\n\n"
            "## a45_a44_intensity_m1400\n\n"
            "Intervention: overrides "
            '`{"dark_lining_below": -1400, "ring_label_shifts": {"2": 1}, '
            '"ring_theta_split": {"ring": 2, "source_label": 6, "theta": 12.4, '
            '"below_label": 2, "at_or_above_label": 1}}`.\n'
        )
        opus_page = "# Staggered tune experience (opus)\n\n## seed\n\nMechanism: seed.\n"
        distilled = (
            "# Staggered tune experience\n\n"
            "## GT-free\n\n"
            "### a45_a44_intensity_m1400\n\n"
            "Intervention from grok archive.\n\n"
            "## GT-required\n\n"
            "# Staggered tune experience (opus)\n\n"
            "## seed\n\n"
            "Mechanism: seed.\n"
        )
        (root / "dikw/wisdom/experience/staggered_tune_experience_grok.md").write_text(
            grok_page
        )
        (root / "dikw/wisdom/experience/staggered_tune_experience_opus.md").write_text(
            opus_page
        )
        (root / "dikw/wisdom/staggered_tune_experience.md").write_text(distilled)
        self.distilled_experience = distilled
        (root / "dikw/wisdom/staggered_miou_proxy.md").write_text(
            "# Staggered mean IoU proxy\n\n"
            "## v1\n\n```json\n"
            + json.dumps(
                {
                    "proxy_id": "staggered_quality_v1",
                    "status": "development_fit_pending",
                    "fit_rows_digest": "seed",
                    "n_rows": 0,
                }
            )
            + "\n```\n"
        )
        self.grok_experience = grok_page
        self.opus_experience = opus_page
        self.standing_quality = (root / "dikw/wisdom/staggered_miou_proxy.md").read_bytes()
        (root / "configs/families/staggered").mkdir(parents=True)
        for name, body in {
            "parameters_family.json": {"family_mode": "staggered"},
            "parameters_sam.json": {
                "mirror_k_geometry": False,
                "AB_height": 3239.77,
                "angle": 7.52,
            },
            "parameters_denoising.json": {
                "mask_r_low": 2.32,
                "mask_r_high": 2.79,
                "smoothing_offset": -0.003,
            },
            "parameters_enhancing.json": {"window_size": 9},
            "parameters_detecting.json": {"binary_threshold": 127},
            "parameters_unfolding.json": {"delta": 0.005},
        }.items():
            (root / "configs/families/staggered" / name).write_text(json.dumps(body) + "\n")
        (root / "data/scans").mkdir(parents=True)
        (root / "data/scans/1-1.txt").write_text("0 0 0 2.75 0 0\n0 0 0 2.75 1 0\n")
        (root / "data/development/1-1/grok/tune").mkdir(parents=True)
        (root / "data/development/1-1/grok/tune/marker.txt").write_text("archive\n")

    def _write_metrics(self, run_dir: Path, miou: float):
        eval_dir = run_dir / "evaluation"
        eval_dir.mkdir(parents=True, exist_ok=True)
        (run_dir / "only_label.csv").write_text("pred_labels,pred_rings\n0,-1\n1,-1\n")
        (run_dir / "final.csv").write_text(
            "h,theta,r,pred,pred_ring,intensity\n"
            "0,0,2.75,0,-1,-100\n"
            "0.1,0.2,2.76,1,0,-1200\n"
            "0.2,0.4,2.74,1,0,-1100\n"
            "0.3,0.6,2.80,2,1,-900\n"
        )
        (eval_dir / "performance.md").write_text(
            "\n".join(
                [
                    f"# Performance Metrics for Tunnel {run_dir.name}",
                    "## Overall Metrics",
                    f"- Mean IoU (mIoU): {miou:.3f}",
                    "## Per-class IoU",
                    "- Background: 0.820",
                    "- K-block: 0.720",
                    "- B1-block: 0.860",
                    "- A1-block: 0.800",
                    "- A2-block: 0.630",
                    "- A3-block: 0.820",
                    "- B2-block: 0.870",
                ]
            )
            + "\n"
        )

    def _fake_full(self, root, tune_root, name, params_dir, scan_path, subset_id):
        self.runner_called_after_prediction.append(
            (tune_root / f"{name}_PREDICTION.md").is_file()
        )
        dest = tune_root / name
        dest.mkdir(parents=True, exist_ok=True)
        (dest / "state.pkl").write_bytes(b"state")
        for fname in (
            "unwrapped.csv",
            "denoised.csv",
            "enhanced.csv",
            "initial_points.csv",
        ):
            (dest / fname).write_text("a\n1\n")
        (dest / "depth_map.npy").write_bytes(b"")
        import numpy as np

        np.save(dest / "depth_map.npy", np.zeros((2, 2)))
        self._write_metrics(dest, 0.850)
        return dest

    def _fake_replay(
        self,
        root,
        tune_root,
        name,
        source_arm,
        params_dir,
        scan_path,
        subset_id,
        start_stage,
    ):
        self.runner_called_after_prediction.append(
            (tune_root / f"{name}_PREDICTION.md").is_file()
        )
        self.calls.append({"name": name, "source": source_arm, "start_stage": start_stage})
        source = tune_root / source_arm
        dest = tune_root / name
        if dest.exists():
            shutil.rmtree(dest)
        shutil.copytree(source, dest)
        miou = 0.910 if "rise" in name else 0.840
        self._write_metrics(dest, miou)
        if start_stage <= 2:
            (dest / "denoised.csv").write_text("a\n2\n")
        if start_stage <= 5:
            (dest / "final.csv").write_text(
                "h,theta,r,pred,pred_ring,intensity\n"
                "0,0,2.75,0,-1,-1000\n"
                "0,1,2.76,2,2,-1500\n"
            )
        return dest

    def test_chat_context_stays_one_turn(self):
        replies = [
            json.dumps(
                {
                    "action": "full_run",
                    "name": "a01",
                    "rationale": "start",
                    "predicted_miou": 0.85,
                    "overrides": {"parameters_sam.json": {"mirror_k_geometry": True}},
                }
            ),
            json.dumps(
                {
                    "action": "replay",
                    "name": "a02_rise",
                    "rationale": "proud",
                    "predicted_miou": 0.91,
                    "source_arm": "a01",
                    "overrides": {
                        "parameters_sam.json": {
                            "proud_residual_mm": 5,
                            "proud_radius_m": 0.1,
                        }
                    },
                }
            ),
            json.dumps(
                {
                    "action": "stop",
                    "name": "done",
                    "rationale": "target",
                    "predicted_miou": 0.91,
                    "stop_reason": "reached",
                }
            ),
        ]
        seen = []

        def chat(messages):
            seen.append(messages)
            return replies[len(seen) - 1]

        def chat_all(messages):
            if any("Write Mechanism" in m.get("content", "") for m in messages):
                return EXPERIENCE_PROSE
            return chat(messages)

        summary = run_episode(
            self.root,
            model_id="opus",
            target=0.9,
            max_full_runs=2,
            chat=chat_all,
            run_full=self._fake_full,
            run_replay=self._fake_replay,
        )
        self.assertTrue(summary["reached_target"])
        self.assertEqual(summary["best"]["mIoU"], 0.91)
        for messages in seen:
            self.assertEqual(messages[0]["role"], "system")
            self.assertIn("Loaded tune experience:", messages[0]["content"])
            self.assertIn("a45_a44_intensity_m1400", messages[0]["content"])
            self.assertIn("Staggered tune experience (opus)", messages[0]["content"])
            self.assertNotIn("intensity_floor", messages[0]["content"])
            self.assertEqual(len(messages), 2)

    def _action_or_prose(self, replies):
        def chat(messages):
            if "Write Mechanism" in messages[-1]["content"]:
                return EXPERIENCE_PROSE
            return next(replies)

        return chat

    def test_prediction_sealed_before_runner(self):
        replies = iter(
            [
                json.dumps(
                    {
                        "action": "full_run",
                        "name": "a01",
                        "rationale": "start",
                        "predicted_miou": 0.85,
                        "overrides": {},
                    }
                ),
                json.dumps(
                    {
                        "action": "stop",
                        "name": "done",
                        "rationale": "stop",
                        "predicted_miou": 0.85,
                    }
                ),
            ]
        )

        run_episode(
            self.root,
            model_id="opus",
            target=0.99,
            max_full_runs=1,
            chat=self._action_or_prose(replies),
            run_full=self._fake_full,
            run_replay=self._fake_replay,
        )
        self.assertTrue(all(self.runner_called_after_prediction))

    def test_disallowed_override_is_retried(self):
        replies = iter(
            [
                json.dumps(
                    {
                        "action": "full_run",
                        "name": "a01",
                        "rationale": "start",
                        "predicted_miou": 0.85,
                        "overrides": {},
                    }
                ),
                json.dumps(
                    {
                        "action": "replay",
                        "name": "a02_bad",
                        "rationale": "bad key",
                        "predicted_miou": 0.86,
                        "source_arm": "a01",
                        "overrides": {
                            "parameters_sam.json": {"proud_drop_enabled": True}
                        },
                    }
                ),
                json.dumps(
                    {
                        "action": "replay",
                        "name": "a02_rise",
                        "rationale": "proud",
                        "predicted_miou": 0.91,
                        "source_arm": "a01",
                        "overrides": {
                            "parameters_sam.json": {"proud_residual_mm": 5}
                        },
                    }
                ),
            ]
        )
        summary = run_episode(
            self.root,
            model_id="opus",
            target=0.9,
            max_full_runs=3,
            chat=self._action_or_prose(replies),
            run_full=self._fake_full,
            run_replay=self._fake_replay,
        )
        names = [entry["name"] for entry in summary["history"] if "mIoU" in entry]
        self.assertIn("a01", names)
        self.assertIn("a02_rise", names)
        self.assertNotIn("a02_bad", names)

    def test_pipeline_failure_is_retried(self):
        replies = iter(
            [
                json.dumps(
                    {
                        "action": "full_run",
                        "name": "a01",
                        "rationale": "start",
                        "predicted_miou": 0.85,
                        "overrides": {},
                    }
                ),
                json.dumps(
                    {
                        "action": "replay",
                        "name": "a02_fail",
                        "rationale": "bad split",
                        "predicted_miou": 0.86,
                        "source_arm": "a01",
                        "overrides": {
                            "parameters_sam.json": {"proud_residual_mm": 5}
                        },
                    }
                ),
                json.dumps(
                    {
                        "action": "replay",
                        "name": "a02_rise",
                        "rationale": "continue",
                        "predicted_miou": 0.91,
                        "source_arm": "a01",
                        "overrides": {
                            "parameters_sam.json": {"proud_residual_mm": 5}
                        },
                    }
                ),
            ]
        )
        notices = []
        fail_once = {"done": False}

        def run_replay(*args, **kwargs):
            if not fail_once["done"]:
                fail_once["done"] = True
                raise RuntimeError("sam_failed")
            return self._fake_replay(*args, **kwargs)

        def chat(messages):
            content = messages[-1]["content"]
            if "Write Mechanism" in content:
                return EXPERIENCE_PROSE
            payload = json.loads(content)
            if payload.get("notice"):
                notices.append(payload["notice"])
            return next(replies)

        summary = run_episode(
            self.root,
            model_id="opus",
            target=0.9,
            max_full_runs=3,
            chat=chat,
            run_full=self._fake_full,
            run_replay=run_replay,
        )
        self.assertTrue(
            any(str(n.get("error", "")).startswith("pipeline_failed:") for n in notices)
        )
        self.assertTrue(summary["reached_target"])
        self.assertIn("a02_rise", [entry["name"] for entry in summary["history"]])
        self.assertNotIn(
            "a02_fail",
            [entry["name"] for entry in summary["history"] if "mIoU" in entry],
        )

    def test_tracked_instructions_are_workflow_only(self):
        self.assertIn("mask_r_low", TRACKED_INSTRUCTIONS)
        self.assertIn("mask_r_high", TRACKED_INSTRUCTIONS)
        self.assertIn("mask_theta_low", TRACKED_INSTRUCTIONS)
        self.assertIn("mask_theta_high", TRACKED_INSTRUCTIONS)
        self.assertIn("segment_width", TRACKED_INSTRUCTIONS)
        self.assertIn("wrap_theta", TRACKED_INSTRUCTIONS)
        self.assertIn("parameters_denoising.json", TRACKED_INSTRUCTIONS)
        self.assertIn("angle", TRACKED_INSTRUCTIONS)
        self.assertIn("mean IoU 0.95", TRACKED_INSTRUCTIONS)
        self.assertIn("ring-wide ring_label_shifts on pred_ring 5", TRACKED_INSTRUCTIONS)
        self.assertNotIn("intensity_floor", TRACKED_INSTRUCTIONS)
        self.assertNotIn(
            "set it to the arm quality intensity_floor",
            TRACKED_INSTRUCTIONS,
        )
        self.assertNotIn("apply a mechanism only as that loaded page states it", TRACKED_INSTRUCTIONS)
        self.assertNotIn("Keep testing a different mechanism", TRACKED_INSTRUCTIONS)

    def test_client_uses_explicit_model_id(self):
        from prior_agent.client import OpusClient

        env = {
            "LLM_BASE_URL": "https://example.test/v1",
            "LLM_API_KEY": "test-key",
            "LLM_MODEL_OPUS": "claude-opus-5.5",
            "LLM_MAX_OUTPUT_TOKENS": "256",
        }
        client = OpusClient(self.root, env=env, model="gpt-5.6-sol")
        self.assertEqual(client.model, "gpt-5.6-sol")
        defaulted = OpusClient(self.root, env=env)
        self.assertEqual(defaulted.model, "claude-opus-5.5")

    def test_stop_rejected_while_budget_remains(self):
        replies = iter(
            [
                json.dumps(
                    {
                        "action": "full_run",
                        "name": "a01",
                        "rationale": "start",
                        "predicted_miou": 0.85,
                        "overrides": {},
                    }
                ),
                json.dumps(
                    {
                        "action": "stop",
                        "name": "early_stop",
                        "rationale": "done",
                        "predicted_miou": 0.85,
                        "stop_reason": "tired",
                    }
                ),
                json.dumps(
                    {
                        "action": "replay",
                        "name": "a02_rise",
                        "rationale": "continue",
                        "predicted_miou": 0.91,
                        "source_arm": "a01",
                        "overrides": {
                            "parameters_sam.json": {"proud_residual_mm": 5}
                        },
                    }
                ),
            ]
        )
        notices = []

        def chat(messages):
            content = messages[-1]["content"]
            if "Write Mechanism" in content:
                return EXPERIENCE_PROSE
            payload = json.loads(content)
            if payload.get("notice"):
                notices.append(payload["notice"])
            return next(replies)

        summary = run_episode(
            self.root,
            model_id="opus",
            target=0.9,
            max_full_runs=3,
            chat=chat,
            run_full=self._fake_full,
            run_replay=self._fake_replay,
        )
        self.assertTrue(
            any(n.get("error") == "stop_rejected_budget_remaining" for n in notices)
        )
        self.assertTrue(summary["reached_target"])
        self.assertEqual(summary["best"]["name"], "a02_rise")
        self.assertNotIn(
            "early_stop",
            [entry["name"] for entry in summary["history"]],
        )

    def test_invalid_action_json_is_retried(self):
        replies = iter(
            [
                "not json at all",
                json.dumps(
                    {
                        "action": "full_run",
                        "name": "a01",
                        "rationale": "start",
                        "predicted_miou": 0.85,
                        "overrides": {},
                    }
                ),
                json.dumps(
                    {
                        "action": "replay",
                        "name": "a02_rise",
                        "rationale": "after retry",
                        "predicted_miou": 0.91,
                        "source_arm": "a01",
                        "overrides": {
                            "parameters_sam.json": {"proud_residual_mm": 5}
                        },
                    }
                ),
            ]
        )
        notices = []

        def chat(messages):
            content = messages[-1]["content"]
            if "Write Mechanism" in content:
                return EXPERIENCE_PROSE
            payload = json.loads(content)
            if payload.get("notice"):
                notices.append(payload["notice"])
            return next(replies)

        summary = run_episode(
            self.root,
            model_id="opus",
            target=0.9,
            max_full_runs=2,
            chat=chat,
            run_full=self._fake_full,
            run_replay=self._fake_replay,
        )
        self.assertTrue(
            any(n.get("error") == "action_json_invalid" for n in notices)
        )
        self.assertTrue(summary["reached_target"])
        self.assertEqual(summary["best"]["name"], "a02_rise")

    def test_start_stage_from_overrides(self):
        self.assertEqual(
            start_stage_from_overrides(
                {"parameters_denoising.json": {"mask_r_low": 2.72}}
            ),
            2,
        )
        self.assertEqual(
            start_stage_from_overrides(
                {"parameters_detecting.json": {"binary_threshold": 100}}
            ),
            4,
        )
        self.assertEqual(
            start_stage_from_overrides(
                {"parameters_sam.json": {"proud_residual_mm": 5}}
            ),
            5,
        )
        self.assertEqual(
            start_stage_from_overrides(
                {"parameters_unfolding.json": {"delta": 0.01}}
            ),
            1,
        )
        with self.assertRaises(ValueError):
            filter_overrides({"parameters_sam.json": {"batch_size": 10}})
        with self.assertRaises(ValueError):
            filter_overrides({"parameters_sam.json": {"not_a_real_key": 1}})

    def test_first_changed_stage(self):
        parent = self.tmp / "parent"
        child = self.tmp / "child"
        parent.mkdir()
        child.mkdir()
        for name in ("unwrapped.csv", "denoised.csv", "enhanced.csv", "initial_points.csv"):
            (parent / name).write_text("a\n1\n")
            (child / name).write_text("a\n1\n")
        import numpy as np

        np.save(parent / "depth_map.npy", np.zeros((2, 2)))
        np.save(child / "depth_map.npy", np.zeros((2, 2)))
        (parent / "final.csv").write_text("pred,pred_ring\n1,0\n2,0\n")
        (child / "final.csv").write_text("pred,pred_ring\n1,0\n3,0\n")
        report = diff_stage_products(parent, child)
        self.assertEqual(report["first_changed_stage"], 5)

        (child / "denoised.csv").write_text("a\n2\n")
        report = diff_stage_products(parent, child)
        self.assertEqual(report["first_changed_stage"], 2)

    def test_replay_uses_start_stage(self):
        replies = iter(
            [
                json.dumps(
                    {
                        "action": "full_run",
                        "name": "a01",
                        "rationale": "start",
                        "predicted_miou": 0.85,
                        "overrides": {},
                    }
                ),
                json.dumps(
                    {
                        "action": "replay",
                        "name": "a02_denoise_rise",
                        "rationale": "mask",
                        "predicted_miou": 0.91,
                        "source_arm": "a01",
                        "overrides": {
                            "parameters_denoising.json": {
                                "mask_r_low": 2.72,
                                "mask_r_high": 2.78,
                            }
                        },
                    }
                ),
            ]
        )

        def chat(messages):
            content = messages[-1]["content"]
            if "Write Mechanism" in content:
                return EXPERIENCE_PROSE
            return next(replies)

        run_episode(
            self.root,
            model_id="opus",
            target=0.9,
            max_full_runs=3,
            chat=chat,
            run_full=self._fake_full,
            run_replay=self._fake_replay,
        )
        self.assertEqual(self.calls[0]["start_stage"], 2)

    def test_stops_at_target(self):
        replies = iter(
            [
                json.dumps(
                    {
                        "action": "full_run",
                        "name": "a01",
                        "rationale": "start",
                        "predicted_miou": 0.85,
                        "overrides": {},
                    }
                ),
                json.dumps(
                    {
                        "action": "replay",
                        "name": "a02_rise",
                        "rationale": "rise",
                        "predicted_miou": 0.91,
                        "source_arm": "a01",
                        "overrides": {"parameters_sam.json": {"proud_residual_mm": 5}},
                    }
                ),
            ]
        )

        summary = run_episode(
            self.root,
            model_id="opus",
            target=0.9,
            chat=self._action_or_prose(replies),
            run_full=self._fake_full,
            run_replay=self._fake_replay,
        )
        self.assertTrue(summary["reached_target"])
        self.assertGreaterEqual(summary["best"]["mIoU"], 0.9)

    def test_model_paths_and_standing_files_untouched(self):
        replies = iter(
            [
                json.dumps(
                    {
                        "action": "full_run",
                        "name": "a01",
                        "rationale": "start",
                        "predicted_miou": 0.85,
                        "overrides": {},
                    }
                ),
                json.dumps(
                    {
                        "action": "stop",
                        "name": "done",
                        "rationale": "stop",
                        "predicted_miou": 0.85,
                    }
                ),
            ]
        )
        writer_prompts = []

        def chat(messages):
            if "Write Mechanism" in messages[-1]["content"]:
                writer_prompts.append(messages[-1]["content"])
                return EXPERIENCE_PROSE
            return next(replies)

        summary = run_episode(
            self.root,
            model_id="opus",
            target=0.99,
            max_full_runs=1,
            chat=chat,
            run_full=self._fake_full,
            run_replay=self._fake_replay,
        )
        tune = self.root / "data/development/1-1/opus/tune"
        self.assertTrue(tune.is_dir())
        self.assertEqual(Path(summary["tune_root"]), tune)
        page = experience_path(self.root, "opus")
        self.assertTrue(page.is_file())
        self.assertEqual(page.name, "staggered_tune_experience_opus.md")
        text = page.read_text()
        self.assertIn("opus", text)
        self.assertIn("Falsifier:", text)
        result = json.loads(
            (tune / "a01_result.json").read_text()
        )
        self.assertIn("quality", result)
        self.assertIn("features", result["quality"])
        self.assertIn("safeguards", result["quality"])
        self.assertIn("surface_support", result["quality"]["safeguards"])
        self.assertIn("Quality measurement", text)
        self.assertTrue(writer_prompts)
        self.assertIn("Loaded experience pages:", writer_prompts[0])
        self.assertIn("a45_a44_intensity_m1400", writer_prompts[0])
        self.assertEqual(
            (
                self.root
                / "dikw/wisdom/experience/staggered_tune_experience_grok.md"
            ).read_text(),
            self.grok_experience,
        )
        self.assertEqual(
            (self.root / "dikw/wisdom/staggered_tune_experience.md").read_text(),
            self.distilled_experience,
        )
        self.assertEqual(
            (self.root / "dikw/wisdom/staggered_miou_proxy.md").read_bytes(),
            self.standing_quality,
        )
        self.assertFalse((self.root / "data/development/1-1/tune").exists())
        self.assertEqual(
            (self.root / "data/development/1-1/grok/tune/marker.txt").read_text(),
            "archive\n",
        )

    def test_kept_arm_shares_quality_with_evidence_and_page(self):
        replies = iter(
            [
                json.dumps(
                    {
                        "action": "full_run",
                        "name": "a01",
                        "rationale": "start",
                        "predicted_miou": 0.85,
                        "overrides": {},
                    }
                ),
                json.dumps(
                    {
                        "action": "replay",
                        "name": "a02_rise",
                        "rationale": "proud cut",
                        "predicted_miou": 0.91,
                        "source_arm": "a01",
                        "overrides": {
                            "parameters_sam.json": {
                                "proud_residual_mm": 5,
                                "proud_radius_m": 0.1,
                            }
                        },
                    }
                ),
            ]
        )
        evidence_turns = []

        def chat(messages):
            content = messages[-1]["content"]
            if "Write Mechanism" in content:
                return EXPERIENCE_PROSE
            evidence_turns.append(json.loads(content))
            return next(replies)

        summary = run_episode(
            self.root,
            model_id="opus",
            target=0.9,
            chat=chat,
            run_full=self._fake_full,
            run_replay=self._fake_replay,
        )
        self.assertTrue(summary["reached_target"])
        self.assertEqual(summary["best"]["name"], "a02_rise")
        self.assertGreater(summary["best"]["mIoU"], 0.85)
        self.assertEqual(len(evidence_turns), 2)
        first = evidence_turns[1]["history"][0]
        self.assertTrue(first["kept"])
        self.assertIn("quality", first)
        self.assertIn("surface_support", first["quality"]["safeguards"])
        page = experience_path(self.root, "opus").read_text()
        self.assertIn("a02_rise", page)
        self.assertIn("surface_support", page)
        a01 = json.loads(
            (self.root / "data/development/1-1/opus/tune/a01_result.json").read_text()
        )
        self.assertIn(
            json.dumps(a01["quality"], sort_keys=True),
            page,
        )
        self.assertEqual(
            (
                self.root
                / "dikw/wisdom/experience/staggered_tune_experience_grok.md"
            ).read_text(),
            self.grok_experience,
        )
        self.assertIn("prior_best", evidence_turns[0])

    def test_load_all_experience_and_prior_best(self):
        grok_tune = self.root / "data/development/1-1/grok/tune"
        grok_tune.mkdir(parents=True, exist_ok=True)
        (grok_tune / "a45_a44_intensity_m1400_result.json").write_text(
            json.dumps(
                {
                    "name": "a45_a44_intensity_m1400",
                    "mIoU": 0.917,
                    "classes": {"A2-block": 0.88},
                    "dark_lining_below": -1400,
                    "ring_label_shifts": {"2": 1},
                    "ring_theta_split": {
                        "ring": 2,
                        "source_label": 6,
                        "theta": 12.4,
                        "below_label": 2,
                        "at_or_above_label": 1,
                    },
                }
            )
            + "\n"
        )
        (grok_tune / "low_result.json").write_text(
            json.dumps({"name": "low", "mIoU": 0.5, "kept": True}) + "\n"
        )
        opus_tune = self.root / "data/development/1-1/opus/tune"
        opus_tune.mkdir(parents=True, exist_ok=True)
        (opus_tune / "best_result.json").write_text(
            json.dumps({"name": "best", "mIoU": 0.846, "kept": True}) + "\n"
        )
        (opus_tune / "higher_unkept_result.json").write_text(
            json.dumps({"name": "higher_unkept", "mIoU": 0.85, "kept": False}) + "\n"
        )
        pages = load_all_experience_pages(self.root)
        self.assertIn("a45_a44_intensity_m1400", pages)
        self.assertIn("Staggered tune experience (opus)", pages)
        self.assertIn("## GT-free", pages)
        prior = load_prior_best(self.root, "1-1")
        by_model = {row["model"]: row for row in prior}
        self.assertEqual(by_model["grok"]["name"], "a45_a44_intensity_m1400")
        self.assertEqual(by_model["grok"]["mIoU"], 0.917)
        self.assertEqual(by_model["grok"]["knobs"]["dark_lining_below"], -1400)
        self.assertEqual(by_model["opus"]["name"], "higher_unkept")
        self.assertEqual(by_model["opus"]["mIoU"], 0.85)

    def test_resume_keeps_completed_arms(self):
        tune = self.root / "data/development/1-1/opus/tune"
        tune.mkdir(parents=True)
        (tune / "a01_result.json").write_text(
            json.dumps(
                {
                    "name": "a01",
                    "action": "full_run",
                    "mIoU": 0.85,
                    "kept": True,
                    "classes": {},
                }
            )
            + "\n"
        )
        self._write_metrics(tune / "a01", 0.85)
        (tune / "a01" / "state.pkl").write_bytes(b"state")
        replies = iter(
            [
                json.dumps(
                    {
                        "action": "stop",
                        "name": "done",
                        "rationale": "enough",
                        "predicted_miou": 0.85,
                    }
                )
            ]
        )

        def chat(messages):
            if "Write Mechanism" in messages[-1]["content"]:
                return EXPERIENCE_PROSE
            return next(replies)

        summary = run_episode(
            self.root,
            model_id="opus",
            target=0.99,
            max_full_runs=1,
            chat=chat,
            run_full=self._fake_full,
            run_replay=self._fake_replay,
        )
        self.assertEqual(summary["history"][0]["name"], "a01")
        self.assertEqual(len(self.runner_called_after_prediction), 0)

    def test_parse_action_strips_fence(self):
        raw = '```json\n{"action": "stop", "name": "x", "predicted_miou": 0.9, "rationale": "r"}\n```'
        self.assertEqual(parse_action(raw)["action"], "stop")

    def test_relay_output_keeps_only_the_tail(self):
        class Stream:
            def __init__(self, data):
                self.data = data
                self.pos = 0

            def read(self, n):
                if self.pos >= len(self.data):
                    return b""
                block = self.data[self.pos : self.pos + n]
                self.pos += n
                return block

        dest = self.tmp / "out.bin"
        with dest.open("wb") as fp:
            relay_output(Stream(b"abcdefghij" * 10000), fp, max_bytes=100)
        text = dest.read_bytes()
        self.assertIn(b"earlier log dropped", text)
        self.assertLessEqual(len(text), 200)

    def test_model_slug(self):
        self.assertEqual(model_slug("claude-opus-5.5"), "claude-opus-5.5")
        self.assertEqual(model_slug("gpt 5.6"), "gpt_5.6")

    def test_write_arm_diff_roundtrip(self):
        tune = self.tmp / "tune"
        parent = tune / "a01"
        child = tune / "a02"
        parent.mkdir(parents=True)
        child.mkdir(parents=True)
        for name in ("unwrapped.csv", "denoised.csv", "enhanced.csv", "initial_points.csv"):
            (parent / name).write_text("a\n1\n")
            (child / name).write_text("a\n1\n")
        import numpy as np

        np.save(parent / "depth_map.npy", np.zeros((2, 2)))
        np.save(child / "depth_map.npy", np.zeros((2, 2)))
        (parent / "final.csv").write_text("pred,pred_ring\n1,2\n")
        (child / "final.csv").write_text("pred,pred_ring\n2,2\n")
        path = write_arm_diff(tune, "a02", "a01")
        report = json.loads(path.read_text())
        self.assertEqual(report["first_changed_stage"], 5)


if __name__ == "__main__":
    unittest.main()
