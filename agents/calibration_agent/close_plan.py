from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

import pandas as pd

from calibration_agent.metrics import PQ_METRICS, RATE_METRICS, SC_METRICS
from calibration_agent.selection import (
    ACCEPTANCE_BASELINES,
    compact_beats_baselines,
    compact_proxy_metrics,
)


def architecture_audit_path(root: Path) -> Path:
    """Historic ledger for calibration architecture contracts."""
    return Path(root) / "data" / "calibration" / "architecture_audit.md"


def calibration_table_path(root: Path) -> Path:
    return Path(root) / "data" / "calibration" / "calibration_table.csv"


def proxy_selection_json_path(root: Path) -> Path:
    return Path(root) / "data" / "calibration" / "proxy_selection.json"


def _conflict(
    conflict_id: str,
    inconsistency: str,
    trying_to_do: list[str],
    stops_making_sense: list[str],
    *,
    status: str = "open",
) -> dict:
    return {
        "id": conflict_id,
        "status": status,
        "inconsistency": inconsistency.strip(),
        "trying_to_do": [line.strip() for line in trying_to_do if line.strip()],
        "stops_making_sense": [line.strip() for line in stops_making_sense if line.strip()],
    }


def _read(path: Path) -> str:
    return path.read_text(encoding="utf-8") if path.is_file() else ""


def scan_static_contracts(root: Path) -> list[dict]:
    """Architecture contracts in calibration modules. No auto-repair."""
    root = Path(root)
    findings: list[dict] = []
    metrics = _read(root / "agents" / "calibration_agent" / "metrics.py")
    selection = _read(root / "agents" / "calibration_agent" / "selection.py")
    campaign = _read(root / "agents" / "calibration_agent" / "campaign.py")

    if "pq_retention(denoise_pred)" not in metrics:
        findings.append(
            _conflict(
                "pq_ret_not_nonzero_pred_share",
                "`extract_features` does not call `pq_retention(denoise_pred)` for `pq_ret`.",
                ["Measure retention as the share of non-zero denoised predictions."],
                [
                    "Row-count retention is constantly 1.0 and cannot guard preprocessing.",
                    "A constant PQ column can act as a family identifier in LOFO.",
                ],
            )
        )

    if "RATE_METRICS" not in selection or "sc_pool" not in selection:
        findings.append(
            _conflict(
                "compact_sc_pool_not_rates",
                "`compact_proxy_metrics` does not select SC metrics from `RATE_METRICS`.",
                ["Keep only unit-interval SC rates in the compact proxy."],
                [
                    "`sc_assume` is a raw count and must stay out of compact.",
                    "`sc_dist` is a free-scale distance and must stay out of compact.",
                ],
            )
        )
    else:
        if "sc_assume" in RATE_METRICS or "sc_dist" in RATE_METRICS:
            findings.append(
                _conflict(
                    "rate_metrics_include_non_rates",
                    "`RATE_METRICS` includes a count or free-scale distance.",
                    ["RATE_METRICS must be unit-interval SC rates only."],
                    ["`sc_assume` and `sc_dist` must stay outside the compact SC pool."],
                )
            )

    if "ensure_pq_guard" not in selection or "ensure_pq_guard(frame" not in selection:
        findings.append(
            _conflict(
                "compact_missing_pq_guard",
                "`compact_proxy_metrics` does not call `ensure_pq_guard`.",
                ["Keep at least one PQ metric so preprocessing can be gated early."],
                ["Without a PQ guard the proxy can only wait for detection/SAM stages."],
            )
        )

    expected = ("pq_only", "sc_only", "full")
    if ACCEPTANCE_BASELINES != expected:
        findings.append(
            _conflict(
                "acceptance_baselines_incomplete",
                f"`ACCEPTANCE_BASELINES` is {ACCEPTANCE_BASELINES!r}, expected {expected!r}.",
                ["Score compact against PQ-only, SC-only, and usable-full."],
                ["Dropping SC-only lets a PQ+SC set pass while losing to SC alone."],
            )
        )

    if "missing_pq_preprocess_guard" not in selection or "missing_sc_stage_signal" not in selection:
        findings.append(
            _conflict(
                "compact_beats_skips_group_guards",
                "`compact_beats_baselines` does not reject a compact missing PQ or SC.",
                ["Require at least one PQ and one SC in the accepted compact."],
                ["A PQ-only or SC-only compact cannot cover both preprocess and later stages."],
            )
        )

    if (
        "_pq_names(use)" not in selection
        or "_sc_names(use)" not in selection
        or "interactions" not in selection
        or "column_stack" not in selection
    ):
        findings.append(
            _conflict(
                "design_matrix_missing_pq_sc_interactions",
                "`design_matrix` does not build PQ×SC interaction terms.",
                ["When PQ and SC are both present, add every pq_i * sc_j term."],
                ["Additive PQ alone does not beat SC-only on this calibration table."],
            )
        )

    if "design_matrix(train, cols)" not in selection or "design_matrix(test, cols)" not in selection:
        findings.append(
            _conflict(
                "lofo_skips_design_matrix",
                "`leave_one_family_out` does not fit `design_matrix` on train and test.",
                ["Score every proxy set through the shared design matrix."],
                ["Bypassing interactions reopens the additive PQ loss to SC-only."],
            )
        )

    if "clip(pred, 0.0, 1.0)" not in selection and "clip(pred, 0, 1)" not in selection:
        findings.append(
            _conflict(
                "lofo_mae_unclipped",
                "`leave_one_family_out` does not clip predictions to [0, 1] before MAE.",
                ["Report MAE after clipping predictions to the mIoU range."],
                ["Unclipped MAE rewards family-ID constants that leave [0, 1]."],
            )
        )

    if "from calibration_agent.close_plan import close_plan" not in campaign or "close_plan(root)" not in campaign:
        findings.append(
            _conflict(
                "write_analysis_skips_close_plan",
                "`write_analysis` does not call `close_plan` after writing the proxy.",
                ["Run the calibration architecture audit every time a proxy is established."],
                ["Without the hook, a broken contract can ship with a new compact set."],
            )
        )

    return findings


def scan_artifact_contracts(root: Path) -> list[dict]:
    """Contracts on the written calibration table and proxy selection summary."""
    root = Path(root)
    findings: list[dict] = []
    table = calibration_table_path(root)
    summary_path = proxy_selection_json_path(root)
    if not table.is_file() or not summary_path.is_file():
        return findings

    frame = pd.read_csv(table)
    summary = json.loads(summary_path.read_text(encoding="utf-8"))

    if len(frame) != 120:
        findings.append(
            _conflict(
                "calibration_table_row_count",
                f"`calibration_table.csv` has {len(frame)} rows; expected 120.",
                ["Keep 40 successful sobol/explore arms per family."],
                ["A short table changes LOFO means and can fake an accepted compact."],
            )
        )

    families = sorted(str(name) for name in frame["family"].unique())
    if families != ["complex", "continuous", "staggered"]:
        findings.append(
            _conflict(
                "calibration_table_families",
                f"`calibration_table.csv` families are {families!r}.",
                ["Require staggered, continuous, and complex."],
                ["Missing a family breaks leave-one-family-out."],
            )
        )

    written = list(summary.get("compact_proxy") or [])
    recomputed = compact_proxy_metrics(frame)
    if written != recomputed:
        findings.append(
            _conflict(
                "compact_proxy_mismatch",
                f"Written compact {written!r} does not match recomputed {recomputed!r}.",
                ["Persist the compact set that `compact_proxy_metrics` returns."],
                ["A stale report can accept a proxy the current rule no longer selects."],
            )
        )

    pq = [name for name in written if name in PQ_METRICS]
    sc = [name for name in written if name in SC_METRICS]
    if not pq:
        findings.append(
            _conflict(
                "compact_missing_pq",
                f"Written compact {written!r} has no PQ metric.",
                ["Keep at least one PQ metric to guard preprocessing."],
                ["Without PQ the proxy waits until detection/SAM."],
            )
        )
    if not sc or any(name not in RATE_METRICS for name in sc):
        findings.append(
            _conflict(
                "compact_sc_not_rates",
                f"Written compact SC metrics {sc!r} are missing or not all rates.",
                ["Compact SC must be drawn from RATE_METRICS."],
                ["`sc_assume` and `sc_dist` must stay out of the compact proxy."],
            )
        )
    if "sc_assume" in written or "sc_dist" in written:
        findings.append(
            _conflict(
                "compact_includes_excluded_sc",
                f"Written compact {written!r} includes `sc_assume` or `sc_dist`.",
                ["Exclude counts and free-scale distances from compact."],
                ["Those metrics break the scale-free PQ+SC compact contract."],
            )
        )

    if "pq_ret" in frame.columns and float(frame["pq_ret"].std(ddof=0)) <= 1e-12:
        findings.append(
            _conflict(
                "pq_ret_constant_on_table",
                "`pq_ret` is constant on `calibration_table.csv`.",
                ["Retention must vary inside families after the non-zero-pred definition."],
                ["A constant PQ column cannot guard preprocessing and inflates LOFO MAE."],
            )
        )

    lofo_means = summary.get("lofo_means") or {}
    required = ("pq_only", "sc_only", "full", "compact")
    if any(name not in lofo_means for name in required):
        findings.append(
            _conflict(
                "proxy_selection_missing_lofo_means",
                "`proxy_selection.json` is missing complete `lofo_means` for pq_only/sc_only/full/compact.",
                ["Persist LOFO Spearman and MAE for every acceptance condition."],
                ["Without those means the compact acceptance flag cannot be rechecked."],
            )
        )
    else:
        accepted = bool(summary.get("compact_accepted"))
        ok, failures = compact_beats_baselines(
            {
                name: {
                    "spearman": float(row["spearman"]),
                    "mae": float(row["mae"]),
                }
                for name, row in lofo_means.items()
            },
            compact_metrics=written,
        )
        if accepted != ok:
            findings.append(
                _conflict(
                    "compact_accepted_flag_mismatch",
                    f"`compact_accepted` is {accepted} but recomputed acceptance is {ok} ({failures}).",
                    ["Write `compact_accepted` from `compact_beats_baselines` on the saved LOFO means."],
                    ["A stale flag can ship a rejected proxy or hide a regression vs SC-only."],
                )
            )
    if "sc_only" not in (summary.get("acceptance_baselines") or []):
        findings.append(
            _conflict(
                "written_acceptance_skips_sc_only",
                "`proxy_selection.json` acceptance baselines omit `sc_only`.",
                ["Keep SC-only on the acceptance bar for every established proxy."],
                ["PQ+SC must beat SC-only, not only PQ-only and usable-full."],
            )
        )

    return findings


def scan_architecture_audit(root: Path) -> list[dict]:
    """Currently open calibration architecture findings."""
    return scan_static_contracts(root) + scan_artifact_contracts(root)


_SECTION_RE = re.compile(r"^##\s+(\S+)\s*$", re.M)
_STATUS_RE = re.compile(r"^- status:\s*(open|solved)\s*$", re.M)
_INCONSISTENCY_RE = re.compile(r"^- inconsistency:\s*(.+)\s*$", re.M)


def _parse_bullet_block(text: str, heading: str) -> list[str]:
    pattern = re.compile(
        rf"^###\s+{re.escape(heading)}\s*$([\s\S]*?)(?=^###\s+|^##\s+|\Z)",
        re.M,
    )
    match = pattern.search(text)
    if not match:
        return []
    bullets = []
    for line in match.group(1).splitlines():
        line = line.strip()
        if line.startswith("- "):
            bullets.append(line[2:].strip())
    return bullets


def _load_status_ledger(path: Path) -> list[dict]:
    if not path.is_file():
        return []
    text = path.read_text(encoding="utf-8")
    matches = list(_SECTION_RE.finditer(text))
    rows: list[dict] = []
    for index, match in enumerate(matches):
        start = match.start()
        end = matches[index + 1].start() if index + 1 < len(matches) else len(text)
        block = text[start:end]
        conflict_id = match.group(1).strip()
        status_match = _STATUS_RE.search(block)
        inconsistency_match = _INCONSISTENCY_RE.search(block)
        rows.append(
            {
                "id": conflict_id,
                "status": status_match.group(1) if status_match else "open",
                "inconsistency": (
                    inconsistency_match.group(1).strip() if inconsistency_match else ""
                ),
                "trying_to_do": _parse_bullet_block(block, "What it is trying to do"),
                "stops_making_sense": _parse_bullet_block(
                    block, "Where it stops making sense"
                ),
            }
        )
    return rows


def load_architecture_audit(root: Path) -> list[dict]:
    return _load_status_ledger(architecture_audit_path(root))


def merge_conflicts(existing: list[dict], detected: list[dict]) -> list[dict]:
    detected_by_id = {row["id"]: row for row in detected}
    merged: list[dict] = []
    seen: set[str] = set()
    for row in existing:
        conflict_id = row["id"]
        seen.add(conflict_id)
        if conflict_id in detected_by_id:
            fresh = dict(detected_by_id[conflict_id])
            fresh["status"] = "open"
            merged.append(fresh)
        else:
            kept = dict(row)
            if kept.get("status") != "solved":
                kept["status"] = "solved"
            merged.append(kept)
    for row in detected:
        if row["id"] in seen:
            continue
        fresh = dict(row)
        fresh["status"] = "open"
        merged.append(fresh)
    return merged


def render_architecture_audit(findings: list[dict]) -> str:
    lines = [
        "# Calibration architecture audit",
        "",
        "Architecture contracts for the calibration proxy process.",
        "Historic entries stay. Set status to `solved` when the bug is fixed.",
        "`calibration_agent.close_plan` records findings; it does not auto-repair selection code.",
        "Remaining open findings must be fixed at once, then re-run close_plan.",
        "",
    ]
    for row in findings:
        lines.extend(
            [
                f"## {row['id']}",
                "",
                f"- status: {row.get('status') or 'open'}",
                f"- inconsistency: {row.get('inconsistency') or ''}",
                "",
                "### What it is trying to do",
                "",
            ]
        )
        trying = row.get("trying_to_do") or []
        if trying:
            lines.extend(f"- {item}" for item in trying)
        else:
            lines.append("- (none)")
        lines.extend(["", "### Where it stops making sense", ""])
        stops = row.get("stops_making_sense") or []
        if stops:
            lines.extend(f"- {item}" for item in stops)
        else:
            lines.append("- (none)")
        lines.append("")
    return "\n".join(lines)


def write_architecture_audit(root: Path, findings: list[dict]) -> Path | None:
    """Write the current architecture status only (no historic leftover trail)."""
    path = architecture_audit_path(root)
    path.parent.mkdir(parents=True, exist_ok=True)
    open_findings = [row for row in findings if (row.get("status") or "open") == "open"]
    if not open_findings:
        path.write_text(
            "# Calibration architecture audit\n"
            "\n"
            "No open findings.\n"
            "\n"
            "This file is current status only. Re-run `calibration_agent.close_plan` after changing the proxy.\n",
            encoding="utf-8",
        )
        return path
    path.write_text(render_architecture_audit(open_findings), encoding="utf-8")
    return path


def close_plan(root: Path, *, dry_run: bool = False) -> dict:
    """Audit calibration architecture after a proxy is established.

    Detect open findings, merge the historic ledger, and report. No auto-repair.
    """
    root = Path(root).resolve()
    architecture_open = scan_architecture_audit(root)
    architecture_file = None
    if not dry_run:
        architecture_file = write_architecture_audit(root, architecture_open)
    return {
        "architecture_audit": architecture_open,
        "architecture_audit_path": str(architecture_file) if architecture_file else None,
        "architecture_ok": not architecture_open,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="calibration_agent.close_plan")
    parser.add_argument(
        "--root",
        type=Path,
        default=Path(__file__).resolve().parents[2],
    )
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)
    summary = close_plan(args.root, dry_run=args.dry_run)
    print(json.dumps(summary, indent=2), flush=True)
    if not summary.get("architecture_ok", True):
        print(
            "CALIBRATION_ARCHITECTURE_AUDIT_OPEN: "
            "fix every remaining open finding now, then re-run close_plan.",
            flush=True,
        )
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
