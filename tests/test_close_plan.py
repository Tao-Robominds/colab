from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "agents"))

from prior_agent.close_plan import (
    architecture_audit_path,
    close_plan,
    load_architecture_audit,
    load_tune_conflicts,
    render_tune_conflicts,
    scan_architecture_audit,
    scan_tune_conflicts,
    stored_best_path,
    tune_conflicts_path,
    write_architecture_audit,
    write_tune_conflicts,
)


class ClosePlanTests(unittest.TestCase):
    def test_scan_tune_conflicts_reports_dual_use_radius(self) -> None:
        conflicts = scan_tune_conflicts(ROOT)
        by_id = {row["id"]: row for row in conflicts}
        self.assertIn("mask_r_depth_scale", by_id)
        dual = by_id["mask_r_depth_scale"]
        self.assertEqual(dual["status"], "open")
        self.assertIn("denoise", dual["inconsistency"].lower())
        self.assertTrue(dual.get("trying_to_do"))
        self.assertTrue(dual.get("stops_making_sense"))
        self.assertNotIn("diagnose_arm_class6", by_id)

    def test_architecture_audit_keeps_history_and_marks_solved(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            path = write_architecture_audit(
                root,
                [
                    {
                        "id": "demo_bug",
                        "status": "open",
                        "inconsistency": "Example architecture bug.",
                        "trying_to_do": ["Keep one contract."],
                        "stops_making_sense": ["Two contracts disagree."],
                    }
                ],
            )
            self.assertEqual(path, architecture_audit_path(root))
            self.assertIn("status: open", path.read_text())

            # Fixed: no longer detected. History stays; status becomes solved.
            path2 = write_architecture_audit(root, [])
            self.assertEqual(path2, path)
            loaded = load_architecture_audit(root)
            self.assertEqual(len(loaded), 1)
            self.assertEqual(loaded[0]["id"], "demo_bug")
            self.assertEqual(loaded[0]["status"], "solved")
            self.assertTrue(path.exists())

    def test_write_tune_conflicts_keeps_history_and_marks_solved(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            first = [
                {
                    "id": "old_conflict",
                    "status": "open",
                    "inconsistency": "Old logic disagrees.",
                    "trying_to_do": ["Keep one meaning."],
                    "stops_making_sense": ["Two writers disagree."],
                }
            ]
            path = write_tune_conflicts(root, first)
            self.assertEqual(path, tune_conflicts_path(root))
            self.assertIn("## old_conflict", path.read_text())
            self.assertIn("status: open", path.read_text())

            path2 = write_tune_conflicts(root, [])
            self.assertEqual(path2, path)
            loaded = load_tune_conflicts(root)
            self.assertEqual(len(loaded), 1)
            self.assertEqual(loaded[0]["id"], "old_conflict")
            self.assertEqual(loaded[0]["status"], "solved")

            write_tune_conflicts(
                root,
                [
                    {
                        "id": "new_conflict",
                        "status": "open",
                        "inconsistency": "New disagreement.",
                        "trying_to_do": ["One meaning."],
                        "stops_making_sense": ["Two meanings remain."],
                    }
                ],
            )
            loaded = load_tune_conflicts(root)
            by_id = {row["id"]: row for row in loaded}
            self.assertEqual(by_id["old_conflict"]["status"], "solved")
            self.assertEqual(by_id["new_conflict"]["status"], "open")
            rendered = render_tune_conflicts(loaded)
            self.assertIn("# Tune conflicts", rendered)
            self.assertIn("### What it is trying to do", rendered)

    def test_close_plan_dry_run_runs_both_checks(self) -> None:
        summary = close_plan(ROOT, "continuous", dry_run=True)
        self.assertEqual(summary["family"], "continuous")
        self.assertEqual(summary["scan"], "3-1")
        self.assertIn("cleaner", summary)
        self.assertTrue(
            any(row["id"] == "mask_r_depth_scale" for row in summary["tune_conflicts"])
        )
        self.assertEqual(summary["architecture_audit"], [])
        self.assertTrue(summary["architecture_ok"])
        # Historic solved architecture fixes remain on disk.
        loaded = {row["id"]: row for row in load_architecture_audit(ROOT)}
        self.assertIn("diagnose_arm_class6", loaded)
        self.assertEqual(loaded["diagnose_arm_class6"]["status"], "solved")

    def test_close_plan_main_fails_when_architecture_open(self) -> None:
        from prior_agent import close_plan as cp

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "dikw/wisdom").mkdir(parents=True)
            (root / "dikw/wisdom/stored_best.md").write_text(
                "## continuous\n- stored best: 0.850\n"
            )
            real_scan = cp.scan_architecture_audit
            real_cleaner = cp.run_cleaner

            def fake_scan(_root: Path):
                return [
                    {
                        "id": "demo_bug",
                        "status": "open",
                        "inconsistency": "Must fix now.",
                        "trying_to_do": ["Keep one contract."],
                        "stops_making_sense": ["Open architecture bug."],
                    }
                ]

            def fake_cleaner(_root: Path, *, dry_run: bool = False):
                return {"returncode": 0, "stdout": "", "stderr": ""}

            cp.scan_architecture_audit = fake_scan  # type: ignore[assignment]
            cp.run_cleaner = fake_cleaner  # type: ignore[assignment]
            try:
                code = cp.main(["--root", str(root), "--family", "continuous", "--dry-run"])
            finally:
                cp.scan_architecture_audit = real_scan  # type: ignore[assignment]
                cp.run_cleaner = real_cleaner  # type: ignore[assignment]
            self.assertEqual(code, 2)

    def _seed_arch_clean_root(self, root: Path) -> None:
        """Minimal tree so only intentional architecture findings fire."""
        (root / "dikw/wisdom").mkdir(parents=True)
        agents = root / "agents/prior_agent"
        agents.mkdir(parents=True)
        (agents / "plan_rules.py").write_text(
            "MAX_NO_RISE = 10\n\ndef apply_try_result(*args, **kwargs):\n    return None\n"
        )
        (agents / "runner.py").write_text("CONTINUOUS_UNSUPPORTED_SAM = ()\n")
        cleaner = root / ".cursor/rules/private"
        cleaner.mkdir(parents=True)
        (cleaner / "clean_below_floor.py").write_text(
            '"""Runs when an improvement plan ends."""\n'
            "def highest_kept_tip(scan, *, family=None):\n    return None\n"
        )

    def test_scan_detects_stored_best_lagging_kept_tip(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._seed_arch_clean_root(root)
            stored_best_path(root).write_text(
                "# Stored best\n\n"
                "## continuous\n\n"
                "- scan: 3-1\n"
                "- stored best: 0.850\n"
                "- arm: `data/development/3-1/baseline`\n"
            )
            arm = "replay_template_scale_1p02_on_best"
            tune = root / "data/development/3-1/grok/tune"
            tune.mkdir(parents=True)
            (tune / f"{arm}_result.json").write_text(
                '{"arm":"%s","mIoU":0.872,"kept":true,'
                '"family":"continuous","parent_miou":0.861,'
                '"overrides":{"parameters_sam.json":{"template_scale":1.02}},'
                '"rationale":"grow templates"}\n' % arm
            )
            (tune / arm).mkdir()
            findings = scan_architecture_audit(root)
            by_id = {row["id"]: row for row in findings}
            self.assertIn("stored_best_lags_kept_tip", by_id)
            self.assertIn("0.872", by_id["stored_best_lags_kept_tip"]["inconsistency"])
            self.assertIn("continuous", by_id["stored_best_lags_kept_tip"]["inconsistency"])

    def test_close_plan_auto_repairs_stored_best_lag(self) -> None:
        from prior_agent import close_plan as cp

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._seed_arch_clean_root(root)
            stored_best_path(root).write_text(
                "# Stored best\n\n"
                "## continuous\n\n"
                "- scan: 3-1\n"
                "- case: continuous\n"
                "- pack: `configs/families/continuous`\n"
                "- floor: 0.850\n"
                "- stored best: 0.850\n"
                "- arm: `data/development/3-1/baseline`\n"
                "\n### Gain\n\n"
                "- 0.850 -> 0.850 | labelled baseline | stored best is the baseline | "
                "arm=`data/development/3-1/baseline`\n"
            )
            arm = "replay_template_scale_1p02_on_best"
            tune = root / "data/development/3-1/grok/tune"
            tune.mkdir(parents=True)
            (tune / f"{arm}_result.json").write_text(
                '{"arm":"%s","mIoU":0.872,"kept":true,'
                '"family":"continuous","parent_miou":0.850,'
                '"overrides":{"parameters_sam.json":{"template_scale":1.02}},'
                '"rationale":"grow templates"}\n' % arm
            )
            (tune / arm).mkdir()

            def fake_cleaner(_root: Path, *, dry_run: bool = False):
                return {"returncode": 0, "stdout": "noop", "stderr": ""}

            real_cleaner = cp.run_cleaner
            cp.run_cleaner = fake_cleaner  # type: ignore[assignment]
            try:
                summary = close_plan(root, "continuous", dry_run=False)
            finally:
                cp.run_cleaner = real_cleaner  # type: ignore[assignment]

            self.assertTrue(summary["architecture_ok"])
            self.assertEqual(summary["architecture_audit"], [])
            self.assertIn("stored_best_lags_kept_tip", summary.get("architecture_repaired") or [])
            text = stored_best_path(root).read_text()
            self.assertIn("stored best: 0.872", text)
            self.assertIn(arm, text)
            loaded = {row["id"]: row for row in load_architecture_audit(root)}
            self.assertEqual(loaded["stored_best_lags_kept_tip"]["status"], "solved")


if __name__ == "__main__":
    unittest.main()
