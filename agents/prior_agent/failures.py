from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

import numpy as np

CLASS_NAMES = {
    0: "Background",
    1: "K-block",
    2: "B1-block",
    3: "A1-block",
    4: "A2-block",
    5: "A3-block",
    6: "B2-block",
}

WEAK_LABELS = (4, 1)  # A2 then K
THETA_BAND = 0.5


def _top(counter: Counter) -> tuple[str | int | float | None, int]:
    if not counter:
        return None, 0
    key, count = counter.most_common(1)[0]
    return key, count


def summarize_class_failures(
    gt_labels: np.ndarray,
    pred_labels: np.ndarray,
    pred_rings: np.ndarray,
    theta: np.ndarray,
    class_id: int,
) -> dict:
    gt = np.asarray(gt_labels).astype(int)
    pred = np.asarray(pred_labels).astype(int)
    rings = np.asarray(pred_rings).astype(int)
    th = np.asarray(theta, dtype=np.float64)
    if not (len(gt) == len(pred) == len(rings) == len(th)):
        raise ValueError("aligned_length_mismatch")

    name = CLASS_NAMES.get(class_id, f"class_{class_id}")
    fn = (gt == class_id) & (pred != class_id)
    fp = (pred == class_id) & (gt != class_id)
    tp = int(((gt == class_id) & (pred == class_id)).sum())
    fn_n = int(fn.sum())
    fp_n = int(fp.sum())
    union = tp + fn_n + fp_n
    iou = float(tp / union) if union else 0.0

    fn_partner, fn_partner_n = _top(Counter(pred[fn].tolist()))
    fp_partner, fp_partner_n = _top(Counter(gt[fp].tolist()))

    miss = fn | fp
    miss_n = int(miss.sum())
    ring_key, ring_n = _top(Counter(rings[miss].tolist()))
    if miss_n and th[miss].size:
        bands = np.floor(th[miss] / THETA_BAND).astype(int)
        band_i, band_n = _top(Counter(bands.tolist()))
        band_lo = float(band_i * THETA_BAND) if band_i is not None else None
        band_hi = float((band_i + 1) * THETA_BAND) if band_i is not None else None
    else:
        band_lo = band_hi = None
        band_n = 0

    return {
        "class_id": class_id,
        "class_name": name,
        "iou": iou,
        "true_positive": tp,
        "false_negative": fn_n,
        "false_positive": fp_n,
        "fn_partner_id": fn_partner,
        "fn_partner_name": CLASS_NAMES.get(fn_partner, str(fn_partner)),
        "fn_partner_count": fn_partner_n,
        "fp_partner_id": fp_partner,
        "fp_partner_name": CLASS_NAMES.get(fp_partner, str(fp_partner)),
        "fp_partner_count": fp_partner_n,
        "miss_ring": ring_key,
        "miss_ring_count": ring_n,
        "miss_theta_low": band_lo,
        "miss_theta_high": band_hi,
        "miss_theta_count": band_n,
        "miss_count": miss_n,
    }


def candidate_fixes(summary: dict, *, family: str = "staggered") -> list[dict]:
    """Legal prior-agent moves that match the observed swap pattern."""
    from prior_agent.plan_rules import CONTINUOUS_UNSUPPORTED_SAM

    name = summary["class_name"]
    fn_partner = summary["fn_partner_name"]
    fp_partner = summary["fp_partner_name"]
    ring = summary["miss_ring"]
    lo = summary["miss_theta_low"]
    hi = summary["miss_theta_high"]
    band = (
        f"pred_ring {ring}, theta [{lo:.1f}, {hi:.1f})"
        if ring is not None and lo is not None and hi is not None
        else "the miss band"
    )
    out: list[dict] = []

    if name == "A2-block" and fn_partner == "Background":
        out.append(
            {
                "move": "dark_lining_below",
                "why": (
                    f"Most missed {name} points are predicted Background on {band}; "
                    "raise the dark cut so those lining points stay labelled."
                ),
                "falsifier": (
                    f"{name} IoU does not rise, or Background IoU falls by as much "
                    f"as {name} rises."
                ),
            }
        )
        out.append(
            {
                "move": "ring_theta_split",
                "why": (
                    f"Misses concentrate on {band}; adjust ring_theta_split so "
                    f"source lining on that ring is assigned to {name}."
                ),
                "falsifier": (
                    f"{name} IoU does not rise, or the neighbour class that gains "
                    f"from the split falls by as much as {name} rises."
                ),
            }
        )
        if ring is not None:
            out.append(
                {
                    "move": "ring_label_shifts",
                    "why": (
                        f"Misses concentrate on pred_ring {ring}; shift that ring's "
                        f"labels so {name} lands on the ground-truth band."
                    ),
                    "falsifier": (
                        f"{name} IoU does not rise, or an adjacent lining class "
                        f"falls by as much as {name} rises."
                    ),
                }
            )
    elif name == "A2-block":
        out.append(
            {
                "move": "ring_theta_split",
                "why": (
                    f"Missed {name} is mostly predicted {fn_partner} on {band}; "
                    "split or reassign that ring at the observed theta."
                ),
                "falsifier": (
                    f"{name} IoU does not rise, or {fn_partner} falls by as much "
                    f"as {name} rises."
                ),
            }
        )

    if name == "K-block" and fn_partner in {"B1-block", "B2-block", "A1-block", "Background"}:
        out.append(
            {
                "move": "mirror_k_geometry",
                "why": (
                    f"Missed {name} is mostly predicted {fn_partner} on {band}; "
                    "mirror_k_geometry changes K placement versus its neighbour."
                ),
                "falsifier": (
                    f"{name} IoU does not rise, or {fn_partner} falls by as much "
                    f"as {name} rises."
                ),
            }
        )
        out.append(
            {
                "move": "ring_label_shifts",
                "why": (
                    f"K misses concentrate on {band}; a ring assignment change "
                    "repositions K without another mask-width tweak."
                ),
                "falsifier": (
                    f"{name} IoU does not rise, or the partner class {fn_partner} "
                    f"falls by as much as {name} rises."
                ),
            }
        )
    elif name == "K-block":
        out.append(
            {
                "move": "mirror_k_geometry",
                "why": (
                    f"Missed {name} is mostly predicted {fn_partner}; "
                    "try the opposite mirror_k_geometry setting before mask width."
                ),
                "falsifier": (
                    f"{name} IoU does not rise, or {fn_partner} falls by as much "
                    f"as {name} rises."
                ),
            }
        )

    if fp_partner and fp_partner != fn_partner and summary["fp_partner_count"]:
        # record for prose; candidates already cover primary miss pattern
        pass
    if family == "continuous":
        out = [c for c in out if c["move"] not in CONTINUOUS_UNSUPPORTED_SAM]
    return out


def measure_arm_failures(
    scan_path: Path,
    final_csv: Path,
    class_ids: tuple[int, ...] = WEAK_LABELS,
) -> list[dict]:
    scan_path = Path(scan_path)
    final_csv = Path(final_csv)
    gt = np.loadtxt(scan_path, usecols=(4, 5))
    gt_labels = gt[:, 0].astype(int)
    # gt rings available as gt[:, 1] if needed later
    pred_table = np.loadtxt(
        final_csv,
        delimiter=",",
        skiprows=1,
        usecols=(7, 8, 5),  # pred, pred_ring, theta
    )
    if len(gt_labels) != len(pred_table):
        raise ValueError(
            f"row_count_mismatch:gt={len(gt_labels)} pred={len(pred_table)}"
        )
    pred_labels = pred_table[:, 0].astype(int)
    pred_rings = pred_table[:, 1].astype(int)
    theta = pred_table[:, 2].astype(np.float64)
    return [
        summarize_class_failures(gt_labels, pred_labels, pred_rings, theta, cid)
        for cid in class_ids
    ]


def render_failures_experience(
    summaries: list[dict],
    *,
    arm_ref: str,
    scan_ref: str = "data/scans/1-1.txt",
) -> str:
    lines = [
        "# Staggered tune experience (failures)",
        "",
        "Status: plateau diagnosis from development ground truth.",
        f"Arm: `{arm_ref}`.",
        f"Scan: `{scan_ref}`.",
        "Existing model experience pages were not modified.",
        "",
    ]
    for summary in summaries:
        candidates = candidate_fixes(summary)
        name = summary["class_name"]
        fn_p = summary["fn_partner_name"]
        fp_p = summary["fp_partner_name"]
        ring = summary["miss_ring"]
        lo = summary["miss_theta_low"]
        hi = summary["miss_theta_high"]
        lines.append(f"## {name} on {arm_ref.split('/')[-1]}")
        lines.append("")
        mechanism = (
            f"{name} IoU is {summary['iou']:.3f} on this arm. "
            f"Of {summary['false_negative']} false negatives, {summary['fn_partner_count']} "
            f"are predicted {fn_p}. Of {summary['false_positive']} false positives, "
            f"{summary['fp_partner_count']} are ground-truth {fp_p}."
        )
        if candidates:
            mechanism += " Legal moves that match this swap: " + "; ".join(
                f"{c['move']} ({c['why']})" for c in candidates
            )
            mechanism += "."
        lines.append(f"Mechanism: {mechanism}")
        lines.append("")
        signature = (
            f"Misses concentrate on pred_ring {ring} "
            f"({summary['miss_ring_count']} of {summary['miss_count']})."
        )
        if lo is not None and hi is not None:
            signature += (
                f" Largest theta band is [{lo:.1f}, {hi:.1f}) "
                f"with {summary['miss_theta_count']} misses."
            )
        lines.append(f"Observable signature: {signature}")
        lines.append("")
        if candidates:
            intervention = "Prefer these legal keys, not another mask_r_low/mask_r_high width tweak: " + ", ".join(
                c["move"] for c in candidates
            )
            intervention += "."
        else:
            intervention = "No matching legal move was classified for this swap."
        lines.append(f"Intervention: {intervention}")
        lines.append("")
        lines.append(
            "Applicability: Development ground truth on this scan only. "
            "Selection still uses mean IoU. This note does not accept a released prior."
        )
        lines.append("")
        if candidates:
            predicted = " ".join(
                f"After `{c['move']}`, {name} IoU rises while the partner class "
                f"does not fall by the same amount."
                for c in candidates[:1]
            )
        else:
            predicted = f"{name} IoU rises without a matching partner drop."
        lines.append(f"Predicted response: {predicted}")
        lines.append("")
        if candidates:
            falsifier = " ".join(c["falsifier"] for c in candidates[:1])
        else:
            falsifier = f"{name} IoU does not rise."
        lines.append(f"Falsifier: {falsifier}")
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def write_failures_page(
    root: Path,
    *,
    scan_path: Path | None = None,
    final_csv: Path | None = None,
    arm_ref: str | None = None,
) -> Path:
    root = Path(root)
    scan = Path(scan_path or root / "data/scans/1-1.txt")
    final = Path(
        final_csv
        or root
        / "data/development/1-1/gemini-3.5-flash/tune"
        / "replay_dark_m1380_on_sol_pack_mask270_279/final.csv"
    )
    ref = arm_ref or (
        "data/development/1-1/gemini-3.5-flash/tune/"
        "replay_dark_m1380_on_sol_pack_mask270_279"
    )
    summaries = measure_arm_failures(scan, final)
    text = render_failures_experience(summaries, arm_ref=ref)
    from prior_agent.experience import experience_archive_path

    out = experience_archive_path(root, "failures")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(text)
    return out
