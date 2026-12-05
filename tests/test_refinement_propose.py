from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "agents"))

from refinement_agent.propose import build_prompt, parse_proposal


class ProposeTests(unittest.TestCase):
    def test_prompt_includes_experience_omits_deployment_miou(self):
        prompt = build_prompt(
            family="staggered",
            subset_id="1-3",
            experience_text="# Staggered tune experience\nPrefer dark_lining_below.\n",
            best_section="## staggered\n\n- best: 0.922\n\n### Gain\n\n- none\n\n### Pain\n\n- none yet\n",
            parent_params={"parameters_sam.json": {"dark_lining_below": -1380}},
            parent_proxy=0.71,
            parent_features={"pq_ret": 0.7, "sc_fill": 0.6, "sc_edge": 0.8},
            tried=[],
            k_layout="repeating_pattern",
        )
        self.assertIn("dikw/wisdom/staggered_tune_experience.md".split("/")[-1].replace(
            "staggered_tune_experience.md", "Staggered tune experience"
        ), prompt)
        self.assertIn("Prefer dark_lining_below", prompt)
        self.assertIn("proxy=0.710000", prompt)
        self.assertIn("repeating_pattern", prompt)
        self.assertIn("Do not propose another dark_lining_below", prompt)
        self.assertNotIn("Mean IoU", prompt)
        self.assertNotIn("mIoU: 0.653", prompt)
        self.assertNotIn("0.653", prompt)

    def test_prompt_forbids_fill_ladder_on_weak_repeating_pattern(self):
        prompt = build_prompt(
            family="staggered",
            subset_id="1-4",
            experience_text="# Staggered tune experience\n",
            best_section="## staggered\n\n- best: 0.922\n",
            parent_params={"parameters_sam.json": {"dark_lining_below": -1380}},
            parent_proxy=0.85,
            parent_features={"pq_ret": 0.75, "sc_fill": 0.72, "sc_edge": 0.77},
            tried=[],
            k_layout="repeating_pattern",
        )
        self.assertIn("k_layout=repeating_pattern", prompt)
        self.assertIn("Do not propose another dark_lining_below", prompt)
        self.assertIn("proud_radius_m", prompt)
        self.assertIn("ring_theta_split", prompt)

    def test_parse_rejects_disallowed_key(self):
        with self.assertRaises(ValueError):
            parse_proposal(
                '{"name":"bad","overrides":{"parameters_sam.json":{"batch_size":4}},'
                '"rationale":"no"}',
                family="staggered",
            )

    def test_parse_accepts_legal_override(self):
        proposal = parse_proposal(
            '{"name":"dark_up","overrides":{"parameters_sam.json":{"dark_lining_below":-1350}},'
            '"rationale":"raise dark cut"}',
            family="staggered",
        )
        self.assertEqual(proposal["name"], "dark_up")
        self.assertEqual(
            proposal["overrides"]["parameters_sam.json"]["dark_lining_below"],
            -1350,
        )


if __name__ == "__main__":
    unittest.main()
