from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "agents"))

from ga_agent.close_plan import close_plan
from ga_agent.experience import ga_best_path, ga_experience_path, ga_traps_path
from ga_agent.propose import GENE_LOCI, propose_try
from prior_agent.runner import filter_overrides
from refinement_agent.episode import run_subset_episode
from refinement_agent.proxy import load_formula, predict_proxy


def _write_tunnel_meta(root: Path, subset: str, *, k_layout: str = "repeating_pattern") -> None:
    path = root / "configs" / "meta" / "tunnel_meta.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(
            {
                subset: {
                    "inner_diameter_m": 5.5,
                    "ring_length_m": 1.2,
                    "ring_count": 10,
                    "orientation_xy": [1.0, 0.0],
                    "segment_count": 6,
                    "k_layout": k_layout,
                }
            }
        )
        + "\n",
        encoding="utf-8",
    )


def _write_arm(path: Path, *, pq_ret: float, sc_fill: float) -> None:
    path.mkdir(parents=True, exist_ok=True)
    h, w = 20, 30
    label = np.zeros((h, w), dtype=np.int32)
    label[2:10, 2:14] = 1
    label[2:10, 14:26] = 2
    depth = np.full((h, w), 0.01, dtype=np.float32)
    depth[2:10, 13:15] = 0.05
    np.save(path / "label_map.npy", label)
    np.save(path / "depth_map.npy", depth)
    n = 100
    n_ret = int(round(pq_ret * n))
    pred = np.array([1] * n_ret + [0] * (n - n_ret), dtype=int)
    pd.DataFrame({"pred": pred}).to_csv(path / "denoised.csv", index=False)
    n_fill = int(round(sc_fill * n))
    labels = np.array([1] * n_fill + [0] * (n - n_fill), dtype=int)
    pd.DataFrame({"pred_labels": labels, "pred_rings": np.zeros(n, dtype=int)}).to_csv(
        path / "only_label.csv", index=False
    )
    (path / "state.pkl").write_bytes(b"stub")


def _materialize(name: str, tune_root: Path, proxies: list[float]) -> Path:
    # Unused proxies list kept for signature parity with refinement tests.
    del proxies
    arm = Path(tune_root) / name
    _write_arm(arm, pq_ret=0.65, sc_fill=0.60)
    return arm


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


class GaProposeTests(unittest.TestCase):
    def test_proposals_pass_filter_overrides(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "dikw" / "wisdom").mkdir(parents=True)
            parent_params = {
                "parameters_sam.json": {
                    "dark_lining_below": -1380,
                    "proud_residual_mm": 6.0,
                    "angle": 7.55,
                },
                "parameters_denoising.json": {
                    "mask_r_low": 2.70,
                    "mask_r_high": 2.79,
                    "smoothing_window_size": 3,
                },
                "parameters_enhancing.json": {
                    "depth_threshold_high": 0.015,
                    "depth_threshold_low": 0.005,
                    "window_size": 5,
                },
                "parameters_detecting.json": {
                    "binary_threshold": 40,
                    "hough_threshold_oblique": 50,
                    "minLineLength_oblique": 80,
                    "maxLineGap_oblique": 20,
                    "K_height": 900,
                    "AB_height": 900,
                },
            }
            tried: list[dict] = []
            for i in range(12):
                proposal = propose_try(
                    root,
                    family="staggered",
                    subset_id="1-3",
                    model="ga",
                    parent_params=parent_params,
                    parent_proxy=0.80 + 0.001 * i,
                    parent_features={"pq_ret": 0.7, "sc_fill": 0.6, "sc_edge": 0.8},
                    tried=tried,
                )
                cleaned = filter_overrides(proposal["overrides"], family="staggered")
                self.assertEqual(cleaned, proposal["overrides"])
                self.assertTrue(cleaned)
                self.assertTrue(str(proposal["name"]).startswith("ga_"))
                tried.append(
                    {
                        "arm": proposal["name"],
                        "proxy": 0.80 + 0.001 * i,
                        "kept": False,
                        "overrides": proposal["overrides"],
                    }
                )


class GaEpisodeLoopTests(unittest.TestCase):
    def test_max_no_rise_stop_and_reset_on_keep(self) -> None:
        formula = load_formula(ROOT)
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            subset = "1-3"
            family = "staggered"
            pack = root / "data/development/1-1/gemini-3.5-flash/tune/params/fake_pack"
            pack.mkdir(parents=True)
            for fname in (
                "parameters_unfolding.json",
                "parameters_denoising.json",
                "parameters_enhancing.json",
                "parameters_detecting.json",
                "parameters_sam.json",
            ):
                payload = {}
                if fname == "parameters_sam.json":
                    payload = {
                        "dark_lining_below": -1380,
                        "proud_residual_mm": 6.0,
                        "angle": 7.55,
                    }
                elif fname == "parameters_denoising.json":
                    payload = {
                        "mask_r_low": 2.70,
                        "mask_r_high": 2.79,
                        "smoothing_window_size": 3,
                    }
                (pack / fname).write_text(json.dumps(payload) + "\n", encoding="utf-8")
            dep = root / "data/deployment" / subset
            _write_arm(dep, pq_ret=0.60, sc_fill=0.55)
            _write_tunnel_meta(root, subset)
            scan = root / "data/deployment/subsets" / f"{subset}.txt"
            scan.parent.mkdir(parents=True)
            scan.write_text("0 0 0 0 0 0\n", encoding="utf-8")
            (root / "dikw/wisdom").mkdir(parents=True)
            cal = root / "data/calibration"
            cal.mkdir(parents=True)
            (cal / "proxy_selection.json").write_text(
                (ROOT / "data/calibration/proxy_selection.json").read_text(
                    encoding="utf-8"
                ),
                encoding="utf-8",
            )

            # Sequence: rise, miss, miss, rise, then 5 misses -> stop.
            # Baseline uses first score call.
            proxies = [
                predict_proxy(
                    {"pq_ret": 0.60, "sc_fill": 0.55, "sc_edge": 0.5}, formula
                ),  # baseline
                predict_proxy(
                    {"pq_ret": 0.70, "sc_fill": 0.65, "sc_edge": 0.8}, formula
                ),  # keep
                predict_proxy(
                    {"pq_ret": 0.61, "sc_fill": 0.56, "sc_edge": 0.5}, formula
                ),  # miss
                predict_proxy(
                    {"pq_ret": 0.62, "sc_fill": 0.57, "sc_edge": 0.5}, formula
                ),  # miss
                predict_proxy(
                    {"pq_ret": 0.75, "sc_fill": 0.70, "sc_edge": 0.85}, formula
                ),  # keep -> streak reset
            ]
            # five misses after the second keep
            for i in range(5):
                proxies.append(
                    predict_proxy(
                        {
                            "pq_ret": 0.63 + 0.001 * i,
                            "sc_fill": 0.58,
                            "sc_edge": 0.5,
                        },
                        formula,
                    )
                )
            call_i = {"n": 0}

            def fake_score(arm_dir, formula_arg, *, depth_threshold_high=0.015):
                idx = min(call_i["n"], len(proxies) - 1)
                call_i["n"] += 1
                return {
                    "proxy": proxies[idx],
                    "features": {
                        "pq_ret": 0.6 + 0.01 * idx,
                        "sc_fill": 0.55 + 0.01 * idx,
                        "sc_edge": 0.88,
                    },
                }

            with mock.patch(
                "refinement_agent.episode.pack_dir", return_value=pack
            ), mock.patch(
                "refinement_agent.episode.score_arm", side_effect=fake_score
            ), mock.patch(
                "refinement_agent.episode.replay_pipeline",
                side_effect=lambda *a, **k: _materialize(a[2], a[1], proxies),
            ), mock.patch(
                "refinement_agent.episode.run_full_pipeline",
                side_effect=lambda *a, **k: _materialize(a[2], a[1], proxies),
            ):
                summary = run_subset_episode(
                    root,
                    subset_id=subset,
                    family=family,
                    model="ga",
                    budget=None,
                    max_no_rise=5,
                    min_delta=0.001,
                    formula=formula,
                    propose_fn=propose_try,
                    eval_best=False,
                    tune_root=root / "data" / "ga" / subset,
                )

            history = summary["history"]
            # baseline + rise + 2 miss + rise + 5 miss = 10
            self.assertEqual(len(history), 10)
            self.assertEqual(summary["n_evals"], 9)
            self.assertEqual(summary["no_rise"], 5)
            self.assertTrue(history[1]["kept"])
            self.assertFalse(history[2]["kept"])
            self.assertFalse(history[3]["kept"])
            self.assertTrue(history[4]["kept"])
            self.assertTrue(all(not row["kept"] for row in history[5:]))
            # Fitness recorded on each try is the mocked proxy from run_try/score_arm.
            self.assertAlmostEqual(float(history[1]["proxy"]), proxies[1], places=6)
            self.assertTrue(str(summary["tune_root"]).endswith(f"data/ga/{subset}"))
            # Gene set itself is inside filter_overrides key space.
            for fname, key, *_rest in GENE_LOCI:
                filter_overrides({fname: {key: 1}}, family="staggered")


class GaClosePlanTests(unittest.TestCase):
    def test_close_plan_writes_ga_audit_like_refinement(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            wisdom = root / "dikw" / "wisdom"
            wisdom.mkdir(parents=True)
            best_text = (
                "# Best\n\n## staggered\n\n- best: 0.922\n\n"
                "### Gain\n\n- none yet\n\n### Pain\n\n- none\n"
            )
            (wisdom / "best.md").write_text(best_text)
            (wisdom / "staggered_tune_experience.md").write_text(
                "# Staggered tune experience\n"
            )
            # Expert anchor floor for classify / confirmed append.
            anch = root / "data" / "anchor" / "1-3" / "evaluation"
            anch.mkdir(parents=True)
            (anch / "performance.md").write_text(
                "# Performance\n\nMean IoU (mIoU): 0.800\n"
            )

            tune = root / "data" / "ga" / "1-3"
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
                rationale="expert anchor baseline",
            )
            _write_result(
                tune,
                arm="ga_gain",
                family="staggered",
                subset="1-3",
                proxy=0.85,
                parent_proxy=0.80,
                kept=True,
                parent="baseline",
                overrides={"parameters_sam.json": {"proud_residual_mm": 8.0}},
                rationale="kept proxy rise",
            )
            # Tip stage-6 beats expert anchor → confirmed mIoU rise.
            tip_eval = tune / "ga_gain" / "evaluation"
            tip_eval.mkdir(parents=True, exist_ok=True)
            (tip_eval / "performance.md").write_text(
                "# Performance\n\nMean IoU (mIoU): 0.860\n"
            )
            _write_result(
                tune,
                arm="ga_miss",
                family="staggered",
                subset="1-3",
                proxy=0.84,
                parent_proxy=0.85,
                kept=False,
                parent="ga_gain",
                overrides={"parameters_sam.json": {"proud_residual_mm": 10.0}},
                rationale="no proxy rise",
            )

            summary = close_plan(root, family="staggered", dry_run=False)
            self.assertTrue(summary.get("architecture_ok", True))
            self.assertIn("1-3:ga_gain", summary.get("miou_appended") or [])

            ga_best = ga_best_path(root).read_text()
            self.assertTrue(str(ga_best_path(root)).endswith("dikw/wisdom/ga/ga_best.md"))
            self.assertIn("## staggered", ga_best)
            self.assertIn("arm: `ga_gain`", ga_best)
            self.assertIn("verdict: mIoU rise", ga_best)
            self.assertIn("proud_residual_mm", ga_best)

            experience = ga_experience_path(root, "staggered").read_text()
            self.assertIn("## subset `1-3`", experience)
            self.assertIn("confirmed: stage-6 mIoU beat expert anchor", experience)

            traps = ga_traps_path(root).read_text()
            self.assertIn("## staggered", traps)
            self.assertIn("- none yet", traps)

            # Confirmed gain appended into GT ledgers.
            best_after = (wisdom / "best.md").read_text()
            self.assertIn("arm=`ga_gain`", best_after)
            fam_exp = (wisdom / "staggered_tune_experience.md").read_text()
            self.assertIn("## ga_gain", fam_exp)

            self.assertTrue((tune / "ga_gain").is_dir())
            self.assertTrue((tune / "baseline").is_dir())
            self.assertFalse((tune / "ga_miss").exists())
            self.assertTrue((tune / "ga_miss_result.json").is_file())


if __name__ == "__main__":
    unittest.main()
