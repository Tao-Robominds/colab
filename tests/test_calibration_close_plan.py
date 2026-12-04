from __future__ import annotations

import sys
import tempfile
import textwrap
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "agents"))

from calibration_agent.close_plan import (
    architecture_audit_path,
    close_plan,
    load_architecture_audit,
    scan_static_contracts,
    write_architecture_audit,
)


def _write_module_tree(root: Path, *, acceptance: str = '("pq_only", "sc_only", "full")') -> None:
    agents = root / "agents" / "calibration_agent"
    agents.mkdir(parents=True)
    (agents / "metrics.py").write_text(
        textwrap.dedent(
            """\
            RATE_METRICS = frozenset({"sc_edge", "sc_corr", "sc_fill", "sc_phase"})

            def extract_features(...):
                return {
                    "pq_ret": pq_retention(denoise_pred),
                }
            """
        ),
        encoding="utf-8",
    )
    (agents / "selection.py").write_text(
        textwrap.dedent(
            f"""\
            ACCEPTANCE_BASELINES = {acceptance}

            def ensure_pq_guard(frame, pq):
                return pq

            def compact_proxy_metrics(frame):
                sc_pool = [metric for metric in SC_METRICS if metric in RATE_METRICS]
                return ensure_pq_guard(frame, ["pq_ret"]) + select_group(frame, sc_pool)

            def design_matrix(frame, cols):
                use = cols
                base = frame[use].to_numpy()
                pq = _pq_names(use)
                sc = _sc_names(use)
                interactions = [frame[p] * frame[s] for p in pq for s in sc]
                return column_stack([base, *interactions])

            def leave_one_family_out(frame):
                x_train = design_matrix(train, cols)
                x_test = design_matrix(test, cols)
                mae = float(np.mean(np.abs(np.clip(pred, 0.0, 1.0) - y_test)))

            def compact_beats_baselines(...):
                if missing_pq_preprocess_guard:
                    pass
                if missing_sc_stage_signal:
                    pass
            """
        ),
        encoding="utf-8",
    )
    (agents / "campaign.py").write_text(
        textwrap.dedent(
            """\
            from calibration_agent.close_plan import close_plan

            def write_analysis(root):
                close_plan(root)
                return {}
            """
        ),
        encoding="utf-8",
    )


class CalibrationClosePlanTests(unittest.TestCase):
    def test_architecture_audit_keeps_history_and_marks_solved(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            path = write_architecture_audit(
                root,
                [
                    {
                        "id": "demo_bug",
                        "status": "open",
                        "inconsistency": "Example calibration architecture bug.",
                        "trying_to_do": ["Keep one contract."],
                        "stops_making_sense": ["Two contracts disagree."],
                    }
                ],
            )
            self.assertEqual(path, architecture_audit_path(root))
            self.assertIn("status: open", path.read_text(encoding="utf-8"))

            path2 = write_architecture_audit(root, [])
            self.assertEqual(path2, path)
            loaded = load_architecture_audit(root)
            self.assertEqual(len(loaded), 1)
            self.assertEqual(loaded[0]["id"], "demo_bug")
            self.assertEqual(loaded[0]["status"], "solved")

    def test_planted_acceptance_break_stays_open(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _write_module_tree(root, acceptance='("pq_only", "full")')
            with mock.patch(
                "calibration_agent.close_plan.ACCEPTANCE_BASELINES",
                ("pq_only", "full"),
            ):
                findings = scan_static_contracts(root)
            ids = {row["id"] for row in findings}
            self.assertIn("acceptance_baselines_incomplete", ids)

    def test_clean_module_tree_has_no_static_findings(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _write_module_tree(root)
            findings = scan_static_contracts(root)
            self.assertEqual(findings, [])

    def test_close_plan_main_fails_when_architecture_open(self) -> None:
        from calibration_agent import close_plan as cp

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            real_scan = cp.scan_architecture_audit

            def fake_scan(_root: Path) -> list[dict]:
                return [
                    {
                        "id": "planted_open",
                        "status": "open",
                        "inconsistency": "Planted.",
                        "trying_to_do": ["Fail the close."],
                        "stops_making_sense": ["Open architecture bug."],
                    }
                ]

            cp.scan_architecture_audit = fake_scan  # type: ignore[assignment]
            try:
                code = cp.main(["--root", str(root)])
            finally:
                cp.scan_architecture_audit = real_scan  # type: ignore[assignment]
            self.assertEqual(code, 2)
            loaded = load_architecture_audit(root)
            self.assertEqual(loaded[0]["id"], "planted_open")
            self.assertEqual(loaded[0]["status"], "open")

    def test_repo_static_contracts_clean(self) -> None:
        findings = scan_static_contracts(ROOT)
        self.assertEqual(findings, [], findings)

    def test_repo_close_plan_dry_run_with_artifacts(self) -> None:
        table = ROOT / "data" / "calibration" / "calibration_table.csv"
        summary = ROOT / "data" / "calibration" / "proxy_selection.json"
        if not table.is_file() or not summary.is_file():
            self.skipTest("calibration artifacts missing")
        result = close_plan(ROOT, dry_run=True)
        self.assertTrue(
            result["architecture_ok"],
            [row["id"] for row in result["architecture_audit"]],
        )


if __name__ == "__main__":
    unittest.main()
