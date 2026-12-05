from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "agents"))

from refinement_agent.close_plan import close_plan, proxy_best_path, proxy_experience_path
from refinement_agent.propose import build_prompt, read_family_proxy_best_section, read_proxy_experience


def _write_result(
    tune: Path,
    *,
    arm: str,
    family: str,
    subset: str,
    proxy: float,
    parent_proxy: float | None,
    kept: bool,
    parent: str | None,
    overrides: dict | None = None,
    rationale: str = "test",
) -> None:
    entry = {
        "arm": arm,
        "subset": subset,
        "family": family,
        "parent": parent,
        "overrides": overrides or {},
        "proxy": proxy,
        "parent_proxy": parent_proxy,
        "delta": None if parent_proxy is None else proxy - parent_proxy,
        "kept": kept,
        "rationale": rationale,
    }
    (tune / f"{arm}_result.json").write_text(json.dumps(entry, indent=2) + "\n")
    (tune / arm).mkdir(parents=True, exist_ok=True)
    (tune / arm / "marker.txt").write_text("stage\n")
    (tune / "params" / arm).mkdir(parents=True, exist_ok=True)
    (tune / "params" / arm / "parameters_sam.json").write_text("{}\n")
    (tune / f"{arm}_stages.log").write_text("log\n")


class RefinementClosePlanTests(unittest.TestCase):
    def _fixture(self, root: Path) -> Path:
        wisdom = root / "dikw" / "wisdom"
        wisdom.mkdir(parents=True)
        (wisdom / "best.md").write_text(
            "# Best\n\n## staggered\n\n- best: 0.922\n- arm: `keep_me`\n"
        )
        (wisdom / "staggered_tune_experience.md").write_text(
            "# Staggered tune experience\n\n## keep_me\n\nMean IoU: **0.922**.\n"
        )
        tune = root / "data" / "refinement" / "opus" / "1-3"
        tune.mkdir(parents=True)
        _write_result(
            tune,
            arm="baseline",
            family="staggered",
            subset="1-3",
            proxy=0.80,
            parent_proxy=None,
            kept=True,
            parent=None,
            rationale="deployment baseline",
        )
        _write_result(
            tune,
            arm="gain_arm",
            family="staggered",
            subset="1-3",
            proxy=0.85,
            parent_proxy=0.80,
            kept=True,
            parent="baseline",
            overrides={"parameters_sam.json": {"proud_residual_mm": 8.0}},
            rationale="kept proxy rise",
        )
        _write_result(
            tune,
            arm="miss_arm",
            family="staggered",
            subset="1-3",
            proxy=0.84,
            parent_proxy=0.85,
            kept=False,
            parent="gain_arm",
            overrides={"parameters_sam.json": {"proud_residual_mm": 10.0}},
            rationale="no proxy rise",
        )
        return tune

    def test_close_plan_writes_proxy_wisdom_and_prunes_miss(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            tune = self._fixture(root)
            best_before = (root / "dikw" / "wisdom" / "best.md").read_text()

            summary = close_plan(root, family="staggered", dry_run=False)
            self.assertEqual(summary["family"], "staggered")
            self.assertTrue(summary.get("architecture_ok", True))

            proxy_best = proxy_best_path(root).read_text()
            self.assertIn("## staggered", proxy_best)
            self.assertIn("### Gain", proxy_best)
            self.assertIn("0.800 -> 0.850", proxy_best)
            self.assertIn("arm=`gain_arm`", proxy_best)
            self.assertIn("### Pain", proxy_best)
            self.assertIn("arm=`miss_arm`", proxy_best)

            experience = proxy_experience_path(root, "staggered").read_text()
            self.assertIn("## gain_arm", experience)
            self.assertIn("## Pain: miss_arm", experience)

            self.assertTrue((tune / "gain_arm").is_dir())
            self.assertTrue((tune / "baseline").is_dir())
            self.assertFalse((tune / "miss_arm").exists())
            self.assertFalse((tune / "params" / "miss_arm").exists())
            self.assertFalse((tune / "miss_arm_stages.log").exists())
            self.assertTrue((tune / "miss_arm_result.json").is_file())
            self.assertEqual(
                (root / "dikw" / "wisdom" / "best.md").read_text(), best_before
            )

    def test_propose_loads_proxy_wisdom_by_family(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            wisdom = root / "dikw" / "wisdom"
            wisdom.mkdir(parents=True)
            (wisdom / "proxy_best.md").write_text(
                "# Proxy best\n\n"
                "## staggered\n\n"
                "- best: 0.850\n\n"
                "### Gain\n\n"
                "- 0.800 -> 0.850 | proud_residual_mm=8.0 | kept | arm=`gain_arm`\n\n"
                "### Pain\n\n"
                "- 0.850 -> 0.840 | do not repeat | arm=`miss_arm`\n\n"
                "## continuous\n\n"
                "- best: 0.700\n\n"
                "### Gain\n\n"
                "- 0.600 -> 0.700 | template_scale=1.1 | kept | arm=`cont_gain`\n\n"
                "### Pain\n\n"
                "- none yet\n"
            )
            (wisdom / "proxy_staggered_tune_experience.md").write_text(
                "# Proxy staggered tune experience\n\n"
                "## gain_arm\n\n"
                "Mean proxy: **0.850**.\n"
            )
            (wisdom / "proxy_continuous_tune_experience.md").write_text(
                "# Proxy continuous tune experience\n\n"
                "## cont_gain\n\n"
                "Mean proxy: **0.700**.\n"
            )

            staggered_best = read_family_proxy_best_section(root, "staggered")
            continuous_best = read_family_proxy_best_section(root, "continuous")
            self.assertIn("gain_arm", staggered_best)
            self.assertNotIn("cont_gain", staggered_best)
            self.assertIn("cont_gain", continuous_best)
            self.assertNotIn("gain_arm", continuous_best)

            staggered_prompt = build_prompt(
                family="staggered",
                subset_id="1-3",
                experience_text="gt staggered",
                best_section="## staggered\n- best: 0.922\n",
                parent_params={},
                parent_proxy=0.8,
                parent_features={"sc_edge": 0.9},
                tried=[],
                k_layout="repeating_pattern",
                proxy_best_section=staggered_best,
                proxy_experience_text=read_proxy_experience(root, "staggered"),
            )
            continuous_prompt = build_prompt(
                family="continuous",
                subset_id="3-2",
                experience_text="gt continuous",
                best_section="## continuous\n- best: 0.902\n",
                parent_params={},
                parent_proxy=0.6,
                parent_features={"sc_edge": 0.9},
                tried=[],
                k_layout="fixed_order",
                proxy_best_section=continuous_best,
                proxy_experience_text=read_proxy_experience(root, "continuous"),
            )
            self.assertIn("## Proxy gain and pain", staggered_prompt)
            self.assertIn("## Proxy tune experience", staggered_prompt)
            self.assertIn("gain_arm", staggered_prompt)
            self.assertIn("miss_arm", staggered_prompt)
            self.assertNotIn("cont_gain", staggered_prompt)
            self.assertIn("cont_gain", continuous_prompt)
            self.assertNotIn("gain_arm", continuous_prompt)


if __name__ == "__main__":
    unittest.main()
