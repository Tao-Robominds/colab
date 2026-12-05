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

from refinement_agent.episode import (
    proxy_kept,
    resume_parent,
    run_subset_episode,
    should_keep_try,
    write_ledger,
)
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


def _write_arm(path: Path, *, pq_ret: float, sc_fill: float, sc_edge_support: float = 0.8) -> None:
    path.mkdir(parents=True, exist_ok=True)
    h, w = 20, 30
    label = np.zeros((h, w), dtype=np.int32)
    label[2:10, 2:14] = 1
    label[2:10, 14:26] = 2
    depth = np.full((h, w), 0.01, dtype=np.float32)
    if sc_edge_support >= 0.5:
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


class EpisodeTests(unittest.TestCase):
    def test_strict_proxy_rise_promotes_and_budget_stops(self):
        formula = load_formula(ROOT)
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            # Minimal repo pieces used by the episode.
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
                (pack / fname).write_text("{}\n", encoding="utf-8")
            # Point PACK_REL through monkeypatch instead of recreating deep trees.
            dep = root / "data/deployment" / subset
            _write_arm(dep, pq_ret=0.60, sc_fill=0.55)
            _write_tunnel_meta(root, subset)
            scan = root / "data/deployment/subsets" / f"{subset}.txt"
            scan.parent.mkdir(parents=True)
            scan.write_text("0 0 0 0 0 0\n", encoding="utf-8")
            (root / "dikw/wisdom").mkdir(parents=True)
            (root / "dikw/wisdom/staggered_tune_experience.md").write_text(
                "# Staggered tune experience\n", encoding="utf-8"
            )
            (root / "dikw/wisdom/best.md").write_text(
                "## staggered\n\n- best: 0.922\n\n### Gain\n\n- none\n\n### Pain\n\n- none\n",
                encoding="utf-8",
            )
            # Frozen formula file for load_formula inside episode if needed.
            cal = root / "data/calibration"
            cal.mkdir(parents=True)
            (cal / "proxy_selection.json").write_text(
                (ROOT / "data/calibration/proxy_selection.json").read_text(
                    encoding="utf-8"
                ),
                encoding="utf-8",
            )

            proxies = [
                predict_proxy(
                    {"pq_ret": 0.60, "sc_fill": 0.55, "sc_edge": 0.5}, formula
                ),
                predict_proxy(
                    {"pq_ret": 0.70, "sc_fill": 0.65, "sc_edge": 0.8}, formula
                ),
                predict_proxy(
                    {"pq_ret": 0.61, "sc_fill": 0.56, "sc_edge": 0.5}, formula
                ),
                predict_proxy(
                    {"pq_ret": 0.75, "sc_fill": 0.70, "sc_edge": 0.85}, formula
                ),
                predict_proxy(
                    {"pq_ret": 0.62, "sc_fill": 0.57, "sc_edge": 0.5}, formula
                ),
                predict_proxy(
                    {"pq_ret": 0.63, "sc_fill": 0.58, "sc_edge": 0.5}, formula
                ),
            ]
            call_i = {"n": 0}

            def fake_score(arm_dir, formula_arg, *, depth_threshold_high=0.015):
                idx = min(call_i["n"], len(proxies) - 1)
                call_i["n"] += 1
                proxy = proxies[idx]
                # Invert published formula roughly for feature echo.
                return {
                    "proxy": proxy,
                    "features": {
                        "pq_ret": 0.6 + 0.02 * idx,
                        "sc_fill": 0.55 + 0.02 * idx,
                        "sc_edge": 0.88,
                    },
                }

            proposals = [
                {
                    "name": f"try_{i}",
                    "overrides": {"parameters_sam.json": {"dark_lining_below": -1400 + i}},
                    "rationale": f"step {i}",
                }
                for i in range(1, 6)
            ]
            prop_i = {"n": 0}

            def fake_propose(*args, **kwargs):
                idx = prop_i["n"]
                prop_i["n"] += 1
                return proposals[idx]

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
                # prepare_baseline copies deployment; score_arm mocked.
                # run_try needs parent state for replay — deployment has state.pkl.
                summary = run_subset_episode(
                    root,
                    subset_id=subset,
                    family=family,
                    model="opus",
                    budget=5,
                    formula=formula,
                    propose_fn=fake_propose,
                )
            self.assertEqual(len(summary["history"]), 6)  # baseline + 5
            self.assertEqual(prop_i["n"], 5)
            # First try rises over baseline -> parent becomes try_1.
            self.assertTrue(summary["history"][1]["kept"])
            self.assertEqual(summary["history"][1]["parent"], "baseline")
            # Second try uses try_1 as parent and does not rise.
            self.assertEqual(summary["history"][2]["parent"], "try_1")
            self.assertFalse(summary["history"][2]["kept"])
            # Third try rises again from try_1.
            self.assertTrue(summary["history"][3]["kept"])
            self.assertEqual(summary["best_arm"], "try_3")
            ledger = Path(summary["ledger"])
            self.assertTrue(ledger.is_file())
            text = ledger.read_text(encoding="utf-8")
            self.assertIn("try_3", text)
            self.assertIn("compact proxy", text.lower())

    def test_resume_parent_counts_trailing_no_rise(self):
        history = [
            {"arm": "baseline", "proxy": 0.80, "kept": True, "features": {}},
            {"arm": "a", "proxy": 0.85, "kept": True, "features": {"pq_ret": 0.7}},
            {"arm": "b", "proxy": 0.84, "kept": False, "features": {}},
            {"arm": "c", "proxy": 0.83, "kept": False, "features": {}},
        ]
        parent, proxy, features, tried, no_rise = resume_parent(history)
        self.assertEqual(parent, "a")
        self.assertEqual(proxy, 0.85)
        self.assertEqual(features["pq_ret"], 0.7)
        self.assertEqual(len(tried), 3)
        self.assertEqual(no_rise, 2)

    def test_proxy_kept_requires_min_delta(self):
        self.assertTrue(proxy_kept(0.902, 0.900, min_delta=0.001))
        self.assertFalse(proxy_kept(0.9005, 0.900, min_delta=0.001))
        self.assertFalse(proxy_kept(0.901, 0.900, min_delta=0.001))
        self.assertTrue(proxy_kept(0.9010001, 0.900, min_delta=0.001))
        self.assertFalse(proxy_kept(0.900, 0.900, min_delta=0.0))
        self.assertTrue(proxy_kept(0.9001, 0.900, min_delta=0.0))

    def test_layout_gate_refuses_fill_only_on_weak_repeating_pattern(self):
        fill = {"parameters_sam.json": {"proud_residual_mm": 8.0}}
        identity = {
            "parameters_sam.json": {
                "ring_theta_split": {
                    "ring": 2,
                    "source_label": 6,
                    "theta": 12.6,
                    "below_label": 2,
                    "at_or_above_label": 1,
                }
            }
        }
        kept, reason = should_keep_try(
            0.86,
            0.85,
            min_delta=0.001,
            k_layout="repeating_pattern",
            parent_features={"sc_edge": 0.77},
            overrides=fill,
        )
        self.assertFalse(kept)
        self.assertEqual(reason, "fill_only_layout_gate")

        kept_ok, reason_ok = should_keep_try(
            0.86,
            0.85,
            min_delta=0.001,
            k_layout="repeating_pattern",
            parent_features={"sc_edge": 0.88},
            overrides=fill,
        )
        self.assertTrue(kept_ok)
        self.assertIsNone(reason_ok)

        kept_id, reason_id = should_keep_try(
            0.86,
            0.85,
            min_delta=0.001,
            k_layout="repeating_pattern",
            parent_features={"sc_edge": 0.77},
            overrides=identity,
        )
        self.assertTrue(kept_id)
        self.assertIsNone(reason_id)

    def test_max_no_rise_stops_after_streak(self):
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
                (pack / fname).write_text("{}\n", encoding="utf-8")
            dep = root / "data/deployment" / subset
            _write_arm(dep, pq_ret=0.60, sc_fill=0.55)
            _write_tunnel_meta(root, subset)
            scan = root / "data/deployment/subsets" / f"{subset}.txt"
            scan.parent.mkdir(parents=True)
            scan.write_text("0 0 0 0 0 0\n", encoding="utf-8")
            (root / "dikw/wisdom").mkdir(parents=True)
            (root / "dikw/wisdom/staggered_tune_experience.md").write_text(
                "# Staggered tune experience\n", encoding="utf-8"
            )
            (root / "dikw/wisdom/best.md").write_text(
                "## staggered\n\n- best: 0.922\n\n### Gain\n\n- none\n\n### Pain\n\n- none\n",
                encoding="utf-8",
            )
            cal = root / "data/calibration"
            cal.mkdir(parents=True)
            (cal / "proxy_selection.json").write_text(
                (ROOT / "data/calibration/proxy_selection.json").read_text(
                    encoding="utf-8"
                ),
                encoding="utf-8",
            )
            # baseline high, then five strictly lower scores -> stop at no_rise=5
            base = predict_proxy(
                {"pq_ret": 0.75, "sc_fill": 0.70, "sc_edge": 0.85}, formula
            )
            low = predict_proxy(
                {"pq_ret": 0.60, "sc_fill": 0.55, "sc_edge": 0.50}, formula
            )
            scores = [base] + [low] * 8
            call_i = {"n": 0}

            def fake_score(arm_dir, formula_arg, *, depth_threshold_high=0.015):
                idx = min(call_i["n"], len(scores) - 1)
                call_i["n"] += 1
                return {
                    "proxy": scores[idx],
                    "features": {"pq_ret": 0.6, "sc_fill": 0.55, "sc_edge": 0.88},
                }

            prop_i = {"n": 0}

            def fake_propose(*args, **kwargs):
                prop_i["n"] += 1
                return {
                    "name": f"fail_{prop_i['n']}",
                    "overrides": {
                        "parameters_sam.json": {"dark_lining_below": -1500}
                    },
                    "rationale": "no rise",
                }

            with mock.patch(
                "refinement_agent.episode.pack_dir", return_value=pack
            ), mock.patch(
                "refinement_agent.episode.score_arm", side_effect=fake_score
            ), mock.patch(
                "refinement_agent.episode.replay_pipeline",
                side_effect=lambda *a, **k: _materialize(a[2], a[1], scores),
            ), mock.patch(
                "refinement_agent.episode.run_full_pipeline",
                side_effect=lambda *a, **k: _materialize(a[2], a[1], scores),
            ):
                summary = run_subset_episode(
                    root,
                    subset_id=subset,
                    family=family,
                    model="opus",
                    budget=None,
                    max_no_rise=5,
                    formula=formula,
                    propose_fn=fake_propose,
                )
            self.assertEqual(summary["no_rise"], 5)
            self.assertEqual(prop_i["n"], 5)
            self.assertEqual(len(summary["history"]), 6)
            self.assertEqual(summary["best_arm"], "baseline")

    def test_min_delta_treats_tiny_rise_as_no_rise(self):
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
                (pack / fname).write_text("{}\n", encoding="utf-8")
            dep = root / "data/deployment" / subset
            _write_arm(dep, pq_ret=0.60, sc_fill=0.55)
            _write_tunnel_meta(root, subset)
            scan = root / "data/deployment/subsets" / f"{subset}.txt"
            scan.parent.mkdir(parents=True)
            scan.write_text("0 0 0 0 0 0\n", encoding="utf-8")
            (root / "dikw/wisdom").mkdir(parents=True)
            (root / "dikw/wisdom/staggered_tune_experience.md").write_text(
                "# Staggered tune experience\n", encoding="utf-8"
            )
            (root / "dikw/wisdom/best.md").write_text(
                "## staggered\n\n- best: 0.922\n\n### Gain\n\n- none\n\n### Pain\n\n- none\n",
                encoding="utf-8",
            )
            cal = root / "data/calibration"
            cal.mkdir(parents=True)
            (cal / "proxy_selection.json").write_text(
                (ROOT / "data/calibration/proxy_selection.json").read_text(
                    encoding="utf-8"
                ),
                encoding="utf-8",
            )
            base = 0.900
            # Five tiny rises below 0.001 — all no-rises under min_delta.
            scores = [base] + [base + 0.0005] * 8
            call_i = {"n": 0}

            def fake_score(arm_dir, formula_arg, *, depth_threshold_high=0.015):
                idx = min(call_i["n"], len(scores) - 1)
                call_i["n"] += 1
                return {
                    "proxy": scores[idx],
                    "features": {"pq_ret": 0.6, "sc_fill": 0.55, "sc_edge": 0.88},
                }

            prop_i = {"n": 0}

            def fake_propose(*args, **kwargs):
                prop_i["n"] += 1
                return {
                    "name": f"tiny_{prop_i['n']}",
                    "overrides": {
                        "parameters_sam.json": {"dark_lining_below": -1500}
                    },
                    "rationale": "tiny rise",
                }

            with mock.patch(
                "refinement_agent.episode.pack_dir", return_value=pack
            ), mock.patch(
                "refinement_agent.episode.score_arm", side_effect=fake_score
            ), mock.patch(
                "refinement_agent.episode.replay_pipeline",
                side_effect=lambda *a, **k: _materialize(a[2], a[1], scores),
            ), mock.patch(
                "refinement_agent.episode.run_full_pipeline",
                side_effect=lambda *a, **k: _materialize(a[2], a[1], scores),
            ):
                summary = run_subset_episode(
                    root,
                    subset_id=subset,
                    family=family,
                    model="opus",
                    budget=None,
                    max_no_rise=5,
                    min_delta=0.001,
                    formula=formula,
                    propose_fn=fake_propose,
                )
            self.assertEqual(summary["no_rise"], 5)
            self.assertEqual(prop_i["n"], 5)
            # Stage-6 / best arm is the highest kept arm.
            self.assertEqual(summary["best_arm"], "baseline")
            self.assertFalse(any(row.get("kept") for row in summary["history"][1:]))

    def test_until_proxy_ignores_no_rise_streak_and_stops_above_target(self):
        formula = load_formula(ROOT)
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            subset = "1-4"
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
                (pack / fname).write_text("{}\n", encoding="utf-8")
            dep = root / "data/deployment" / subset
            _write_arm(dep, pq_ret=0.60, sc_fill=0.55)
            _write_tunnel_meta(root, subset)
            scan = root / "data/deployment/subsets" / f"{subset}.txt"
            scan.parent.mkdir(parents=True)
            scan.write_text("0 0 0 0 0 0\n", encoding="utf-8")
            (root / "dikw/wisdom").mkdir(parents=True)
            (root / "dikw/wisdom/staggered_tune_experience.md").write_text(
                "# Staggered tune experience\n", encoding="utf-8"
            )
            (root / "dikw/wisdom/best.md").write_text(
                "## staggered\n\n- best: 0.922\n\n### Gain\n\n- none\n\n### Pain\n\n- none\n",
                encoding="utf-8",
            )
            cal = root / "data/calibration"
            cal.mkdir(parents=True)
            (cal / "proxy_selection.json").write_text(
                (ROOT / "data/calibration/proxy_selection.json").read_text(
                    encoding="utf-8"
                ),
                encoding="utf-8",
            )
            # Seed a finished no-rise=5 ledger under 0.9.
            tune = root / "data/refinement/opus" / subset
            tune.mkdir(parents=True)
            (tune / "params" / "baseline").mkdir(parents=True)
            for fname in (
                "parameters_unfolding.json",
                "parameters_denoising.json",
                "parameters_enhancing.json",
                "parameters_detecting.json",
                "parameters_sam.json",
            ):
                (tune / "params" / "baseline" / fname).write_text("{}\n", encoding="utf-8")
            _write_arm(tune / "baseline", pq_ret=0.70, sc_fill=0.65)
            (tune / "baseline_result.json").write_text(
                json.dumps(
                    {
                        "arm": "baseline",
                        "proxy": 0.85,
                        "kept": True,
                        "features": {
                            "pq_ret": 0.7,
                            "sc_fill": 0.65,
                            "sc_edge": 0.88,
                        },
                        "parent": None,
                        "overrides": {},
                    }
                )
                + "\n",
                encoding="utf-8",
            )
            for i in range(1, 6):
                arm = f"fail_{i}"
                _write_arm(tune / arm, pq_ret=0.6, sc_fill=0.55)
                (tune / "params" / arm).mkdir(parents=True)
                for fname in (
                    "parameters_unfolding.json",
                    "parameters_denoising.json",
                    "parameters_enhancing.json",
                    "parameters_detecting.json",
                    "parameters_sam.json",
                ):
                    (tune / "params" / arm / fname).write_text("{}\n", encoding="utf-8")
                (tune / f"{arm}_result.json").write_text(
                    json.dumps(
                        {
                            "arm": arm,
                            "proxy": 0.84,
                            "parent_proxy": 0.85,
                            "kept": False,
                            "features": {
                                "pq_ret": 0.6,
                                "sc_fill": 0.55,
                                "sc_edge": 0.88,
                            },
                            "parent": "baseline",
                            "overrides": {},
                        }
                    )
                    + "\n",
                    encoding="utf-8",
                )

            # Resume: more flat fails, then a climb past 0.9.
            scores = [0.84, 0.84, 0.8515, 0.905]
            call_i = {"n": 0}

            def fake_score(arm_dir, formula_arg, *, depth_threshold_high=0.015):
                idx = min(call_i["n"], len(scores) - 1)
                call_i["n"] += 1
                return {
                    "proxy": scores[idx],
                    "features": {"pq_ret": 0.7, "sc_fill": 0.65, "sc_edge": 0.88},
                }

            prop_i = {"n": 0}

            def fake_propose(*args, **kwargs):
                prop_i["n"] += 1
                return {
                    "name": f"cont_{prop_i['n']}",
                    "overrides": {
                        "parameters_sam.json": {"dark_lining_below": -1600}
                    },
                    "rationale": "continue",
                }

            with mock.patch(
                "refinement_agent.episode.pack_dir", return_value=pack
            ), mock.patch(
                "refinement_agent.episode.score_arm", side_effect=fake_score
            ), mock.patch(
                "refinement_agent.episode.replay_pipeline",
                side_effect=lambda *a, **k: _materialize(a[2], a[1], scores),
            ), mock.patch(
                "refinement_agent.episode.run_full_pipeline",
                side_effect=lambda *a, **k: _materialize(a[2], a[1], scores),
            ):
                summary = run_subset_episode(
                    root,
                    subset_id=subset,
                    family=family,
                    model="opus",
                    budget=None,
                    max_no_rise=None,
                    until_proxy=0.9,
                    min_delta=0.001,
                    formula=formula,
                    propose_fn=fake_propose,
                )
            # Stored streak of 5 would have stopped max-no-rise; until-proxy continues.
            self.assertGreaterEqual(prop_i["n"], 3)
            self.assertGreater(summary["best_proxy"], 0.9)
            self.assertEqual(summary["best_arm"], "cont_4")
            text = Path(summary["ledger"]).read_text(encoding="utf-8")
            self.assertIn("target > 0.900000", text)


def _materialize(arm_name: str, tune_root: Path, _proxies) -> Path:
    dest = Path(tune_root) / arm_name
    dest.mkdir(parents=True, exist_ok=True)
    (dest / "state.pkl").write_bytes(b"stub")
    # Minimal files so score_arm would work if not mocked.
    _write_arm(dest, pq_ret=0.7, sc_fill=0.65)
    return dest


if __name__ == "__main__":
    unittest.main()
