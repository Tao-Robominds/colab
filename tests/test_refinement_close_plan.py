from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "agents"))

from refinement_agent.close_plan import (
    close_plan,
    proxy_audit_dir,
    proxy_best_path,
    traps_path,
)
from refinement_agent.propose import build_prompt, read_family_traps_section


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
    rationale: str = "long rationale text that must not appear in traps",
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


def _write_stage6(tune: Path, arm: str, miou: float) -> None:
    perf = tune / arm / "evaluation" / "performance.md"
    perf.parent.mkdir(parents=True, exist_ok=True)
    perf.write_text(
        f"# Performance\n\n## Overall Metrics\n- Mean IoU (mIoU): {miou:.3f}\n"
    )


def _write_deployment(root: Path, subset: str, miou: float) -> None:
    perf = root / "data" / "deployment" / subset / "evaluation" / "performance.md"
    perf.parent.mkdir(parents=True, exist_ok=True)
    perf.write_text(
        f"# Performance\n\n## Overall Metrics\n- Mean IoU (mIoU): {miou:.3f}\n"
    )


class DreamedCloseMemoryTests(unittest.TestCase):
    def _ladder(
        self,
        root: Path,
        *,
        subset: str,
        family: str,
        tip_miou: float,
        dep_miou: float,
    ) -> Path:
        wisdom = root / "dikw" / "wisdom"
        wisdom.mkdir(parents=True)
        (wisdom / "best.md").write_text(
            f"# Best\n\n## {family}\n\n- best: 0.900\n- arm: `donor`\n"
        )
        (wisdom / f"{family}_tune_experience.md").write_text(
            f"# {family.capitalize()} tune experience\n\n## donor\n\nMean IoU: **0.900**.\n"
        )
        # leftover root-level proxy files to relocate
        (wisdom / "proxy_best.md").write_text("# old proxy best\n")
        (wisdom / f"proxy_{family}_tune_experience.md").write_text("# old proxy exp\n")

        tune = root / "data" / "refinement" / "opus" / subset
        tune.mkdir(parents=True)
        _write_result(
            tune,
            arm="baseline",
            family=family,
            subset=subset,
            proxy=0.80,
            parent_proxy=None,
            kept=True,
            parent=None,
            overrides={},
            rationale="baseline",
        )
        _write_result(
            tune,
            arm="dark_m1600",
            family=family,
            subset=subset,
            proxy=0.82,
            parent_proxy=0.80,
            kept=True,
            parent="baseline",
            overrides={"parameters_sam.json": {"dark_lining_below": -1600}},
        )
        _write_result(
            tune,
            arm="dark_m1800",
            family=family,
            subset=subset,
            proxy=0.84,
            parent_proxy=0.82,
            kept=True,
            parent="dark_m1600",
            overrides={"parameters_sam.json": {"dark_lining_below": -1800}},
        )
        _write_result(
            tune,
            arm="dark_m1900",
            family=family,
            subset=subset,
            proxy=0.8405,
            parent_proxy=0.84,
            kept=False,
            parent="dark_m1800",
            overrides={"parameters_sam.json": {"dark_lining_below": -1900}},
            rationale="near tie miss",
        )
        _write_stage6(tune, "dark_m1800", tip_miou)
        _write_deployment(root, subset, dep_miou)
        return tune

    def test_proxy_rise_without_miou_writes_trap_only(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            tune = self._ladder(
                root, subset="3-2", family="continuous", tip_miou=0.66, dep_miou=0.68
            )
            best_before = (root / "dikw" / "wisdom" / "best.md").read_text()
            exp_before = (
                root / "dikw" / "wisdom" / "continuous_tune_experience.md"
            ).read_text()

            summary = close_plan(root, dry_run=False)
            self.assertTrue(summary.get("architecture_ok", True))

            traps = traps_path(root).read_text()
            self.assertIn("## continuous", traps)
            self.assertIn("`3-2`", traps)
            self.assertIn("dark_lining_below", traps)
            self.assertNotIn("long rationale text", traps)
            self.assertNotIn("near tie miss", traps)

            # audit lives under proxy/
            self.assertTrue(proxy_audit_dir(root).is_dir())
            self.assertTrue(proxy_best_path(root).is_file())
            self.assertFalse((root / "dikw" / "wisdom" / "proxy_best.md").exists())
            self.assertFalse(
                (root / "dikw" / "wisdom" / "proxy_continuous_tune_experience.md").exists()
            )

            self.assertEqual(
                (root / "dikw" / "wisdom" / "best.md").read_text(), best_before
            )
            self.assertEqual(
                (root / "dikw" / "wisdom" / "continuous_tune_experience.md").read_text(),
                exp_before,
            )
            self.assertFalse((tune / "dark_m1900").exists())
            self.assertTrue((tune / "dark_m1900_result.json").is_file())

    def test_miou_rise_appends_short_family_rule(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._ladder(
                root, subset="1-3", family="staggered", tip_miou=0.86, dep_miou=0.65
            )

            summary = close_plan(root, dry_run=False)
            self.assertTrue(summary.get("architecture_ok", True))

            traps = traps_path(root).read_text()
            self.assertNotIn("`1-3`", traps)

            exp = (root / "dikw" / "wisdom" / "staggered_tune_experience.md").read_text()
            self.assertIn("## dark_m1800", exp)
            self.assertIn("Mean IoU: **0.860**", exp)
            self.assertIn("dark_lining_below", exp)
            self.assertNotIn("long rationale text", exp)

            best = (root / "dikw" / "wisdom" / "best.md").read_text()
            self.assertIn("0.860", best)
            self.assertIn("dark_m1800", best)

    def test_propose_loads_traps_not_proxy_experience(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            proxy = root / "dikw" / "wisdom" / "proxy"
            proxy.mkdir(parents=True)
            (proxy / "traps.md").write_text(
                "# Proxy traps\n\n"
                "## staggered\n\n"
                "- `1-4` dark_lining_below: proxy rose, mIoU did not beat deployment\n\n"
                "## continuous\n\n"
                "- `3-2` template_scale: proxy rose, mIoU did not beat deployment\n"
            )
            stag = read_family_traps_section(root, "staggered")
            cont = read_family_traps_section(root, "continuous")
            self.assertIn("1-4", stag)
            self.assertNotIn("3-2", stag)
            self.assertIn("3-2", cont)

            prompt = build_prompt(
                family="staggered",
                subset_id="1-3",
                experience_text="gt staggered",
                best_section="## staggered\n- best: 0.922\n",
                parent_params={},
                parent_proxy=0.8,
                parent_features={"sc_edge": 0.9},
                tried=[],
                k_layout="repeating_pattern",
                traps_section=stag,
            )
            self.assertIn("## Proxy traps", prompt)
            self.assertIn("1-4", prompt)
            self.assertNotIn("## Proxy gain and pain", prompt)
            self.assertNotIn("## Proxy tune experience", prompt)


if __name__ == "__main__":
    unittest.main()
