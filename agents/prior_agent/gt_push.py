from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path

import numpy as np
import pandas as pd

from prior_agent.runner import (
    _run_stage_scripts,
    clone_params,
    filter_overrides,
    model_slug,
    parse_performance,
    replay_pipeline,
    run_full_pipeline,
    spill_count,
    start_stage_from_overrides,
)

FAMILY_TUNNEL = {
    "continuous": "3-1",
    "complex": "5-1",
}
FAMILY_SEED = {
    "continuous": {"arm": "baseline_continuous_pack", "miou": 0.850},
    "complex": {
        "arm": "replay_proud_r010_6mm_on_parent_band_3p72_3p85",
        "miou": 0.869,
    },
}
CONTINUOUS_BANNED = {
    "full_theta_low_1p20_from_baseline",
    "full_band_2p85_2p97_from_baseline",
    "full_band_2p82_3p00_from_baseline",
}

CLASS_NAMES_6 = {
    0: "Background",
    1: "K-block",
    2: "B1-block",
    3: "A1-block",
    4: "A2-block",
    5: "A3-block",
    6: "B2-block",
}

CLASS_NAMES_7 = {
    0: "Background",
    1: "K-block",
    2: "B1-block",
    3: "A1-block",
    4: "A2-block",
    5: "A3-block",
    6: "A4-block",
    7: "B2-block",
}

FAMILY_CLASS_NAMES = {
    "staggered": CLASS_NAMES_6,
    "continuous": CLASS_NAMES_6,
    "sample": CLASS_NAMES_6,
    "complex": CLASS_NAMES_7,
}

THETA_BAND = 0.5
PARENT_ARM = "parent_band_3p72_3p85"


def class_names_for_family(family: str) -> dict[int, str]:
    key = (family or "").strip().lower()
    if key not in FAMILY_CLASS_NAMES:
        raise ValueError(f"unknown_family:{family}")
    return FAMILY_CLASS_NAMES[key]


def class_names_for_labels(labels) -> dict[int, str]:
    """Pick 6-class or 7-class names from observed label ids."""
    ids = [int(x) for x in labels]
    if ids and max(ids) >= 7:
        return CLASS_NAMES_7
    return CLASS_NAMES_6


def schema_label(class_names: dict[int, str]) -> str:
    if 7 in class_names:
        return "7-class (A4=6, B2=7)"
    return "6-class (B2=6)"


def keep_miou(parent_miou: float | None, child_miou: float) -> bool:
    if parent_miou is None:
        return True
    return float(child_miou) > float(parent_miou)


def summarize_k_confusion(
    gt_labels: np.ndarray,
    pred_labels: np.ndarray,
    pred_rings: np.ndarray,
    theta: np.ndarray,
    *,
    class_id: int = 1,
    class_names: dict[int, str] | None = None,
) -> dict:
    gt = np.asarray(gt_labels).astype(int)
    pred = np.asarray(pred_labels).astype(int)
    rings = np.asarray(pred_rings).astype(int)
    th = np.asarray(theta, dtype=np.float64)
    names = class_names or class_names_for_labels(gt.tolist() + pred.tolist())
    name = names.get(class_id, f"class_{class_id}")
    fn = (gt == class_id) & (pred != class_id)
    fp = (pred == class_id) & (gt != class_id)
    tp = int(((gt == class_id) & (pred == class_id)).sum())
    fn_n = int(fn.sum())
    fp_n = int(fp.sum())
    union = tp + fn_n + fp_n
    iou = float(tp / union) if union else 0.0

    def _top(counter: Counter):
        if not counter:
            return None, 0
        key, count = counter.most_common(1)[0]
        return key, count

    fn_partner, fn_partner_n = _top(Counter(pred[fn].tolist()))
    fp_partner, fp_partner_n = _top(Counter(gt[fp].tolist()))
    miss = fn | fp
    ring_key, ring_n = _top(Counter(rings[miss].tolist()))
    if miss.any():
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
        "fn_partner_id": fn_partner,
        "fn_partner_name": names.get(fn_partner, str(fn_partner)),
        "fn_partner_count": fn_partner_n,
        "fp_partner_id": fp_partner,
        "fp_partner_name": names.get(fp_partner, str(fp_partner)),
        "fp_partner_count": fp_partner_n,
        "miss_ring": ring_key,
        "miss_ring_count": ring_n,
        "miss_theta_low": band_lo,
        "miss_theta_high": band_hi,
        "miss_theta_count": band_n,
    }


def diagnose_arm(
    arm_dir: Path,
    scan_path: Path,
    *,
    family: str | None = None,
    class_names: dict[int, str] | None = None,
) -> dict:
    arm_dir = Path(arm_dir)
    ol = pd.read_csv(arm_dir / "only_label.csv")
    final = pd.read_csv(arm_dir / "final.csv", usecols=["theta"])
    gt = np.loadtxt(scan_path, usecols=(4,)).astype(int)
    pred = ol["pred_labels"].to_numpy(dtype=int)
    rings = ol["pred_rings"].to_numpy(dtype=int)
    theta = final["theta"].to_numpy(dtype=float)
    if not (len(gt) == len(pred) == len(rings) == len(theta)):
        raise ValueError("aligned_length_mismatch")
    if class_names is not None:
        names = class_names
    elif family is not None:
        names = class_names_for_family(family)
    else:
        names = class_names_for_labels(gt.tolist() + pred.tolist())
    classes = sorted(set(gt.tolist()) | set(pred.tolist()))
    ious = {}
    for c in classes:
        tp = int(((gt == c) & (pred == c)).sum())
        fp = int(((pred == c) & (gt != c)).sum())
        fn = int(((gt == c) & (pred != c)).sum())
        denom = tp + fp + fn
        ious[names.get(c, str(c))] = float(tp / denom) if denom else 0.0
    k = summarize_k_confusion(gt, pred, rings, theta, class_names=names)
    return {
        "mIoU": float(np.mean(list(ious.values()))) if ious else 0.0,
        "classes": ious,
        "weakest": k,
        "schema": schema_label(names),
    }


def _diagnosis_markdown(diagnosis: dict, arm: str, tunnel_id: str) -> str:
    w = diagnosis["weakest"]
    schema = diagnosis.get("schema") or schema_label(CLASS_NAMES_7)
    lines = [
        f"# {tunnel_id} GT push diagnosis",
        "",
        f"Parent arm: `{arm}`. Schema: {schema}.",
        "",
        f"- Mean IoU: **{diagnosis['mIoU']:.3f}**",
        f"- Weakest: **{w['class_name']} {w['iou']:.3f}**",
        f"- FN partner: {w['fn_partner_name']} ({w['fn_partner_count']})",
        f"- FP partner: {w['fp_partner_name']} ({w['fp_partner_count']})",
        f"- Miss ring: {w['miss_ring']} ({w['miss_ring_count']})",
        (
            f"- Miss theta: [{w['miss_theta_low']}, {w['miss_theta_high']}) "
            f"({w['miss_theta_count']})"
            if w.get("miss_theta_low") is not None
            else "- Miss theta: n/a"
        ),
        "",
        "Next knobs must match this band. Do not copy 1-1 radii or ring-2 ids.",
        "",
    ]
    lines.append("## Class IoU")
    for name, value in sorted(diagnosis["classes"].items(), key=lambda item: item[1]):
        lines.append(f"- {name}: {value:.3f}")
    lines.append("")
    return "\n".join(lines)


def run_gt_arm(
    root: Path,
    *,
    tunnel_id: str,
    model_id: str,
    name: str,
    overrides: dict | None = None,
    source_arm: str | None = None,
    action: str = "full_run",
    family: str = "complex",
    rationale: str = "",
) -> dict:
    root = Path(root)
    slug = model_slug(model_id)
    tune_root = root / "data/development" / tunnel_id / slug / "tune"
    tune_root.mkdir(parents=True, exist_ok=True)
    family_dir = root / "configs/families" / family
    scan_path = root / "data/scans" / f"{tunnel_id}.txt"
    overrides = filter_overrides(overrides or {}, family=family)
    source_arm = (source_arm or "").strip() or None

    parent_entry = None
    if source_arm:
        parent_path = tune_root / f"{source_arm}_result.json"
        if parent_path.is_file():
            parent_entry = json.loads(parent_path.read_text())

    if action == "full_run":
        base = family_dir
        if source_arm:
            source_params = tune_root / "params" / source_arm
            if source_params.is_dir():
                base = source_params
        params_dir = clone_params(
            base, tune_root / "params" / name, overrides, family=family
        )
        run_dir = run_full_pipeline(
            root,
            tune_root,
            name,
            params_dir,
            scan_path,
            tunnel_id,
            family=family,
        )
    elif action == "replay":
        if not source_arm:
            raise ValueError("replay_requires_source_arm")
        start_stage = start_stage_from_overrides(overrides, family=family)
        if start_stage == 1:
            raise ValueError("unfolding_requires_full_run")
        source_params = tune_root / "params" / source_arm
        base = source_params if source_params.is_dir() else family_dir
        params_dir = clone_params(
            base, tune_root / "params" / name, overrides, family=family
        )
        run_dir = replay_pipeline(
            root,
            tune_root,
            name,
            source_arm,
            params_dir,
            scan_path,
            tunnel_id,
            start_stage,
            family=family,
        )
    else:
        raise ValueError(f"unsupported_action:{action}")

    metrics = parse_performance(run_dir / "evaluation" / "performance.md")
    spill = spill_count(run_dir, scan_path)
    parent_miou = None if parent_entry is None else parent_entry.get("mIoU")
    kept = keep_miou(parent_miou, metrics["mIoU"])
    entry = {
        "arm": name,
        "model": slug,
        "action": action,
        "parent": source_arm,
        "overrides": overrides,
        "mIoU": metrics["mIoU"],
        "parent_miou": parent_miou,
        "classes": metrics.get("classes") or {},
        "spill": spill,
        "kept": kept,
        "family": family,
        "rationale": rationale,
    }
    (tune_root / f"{name}_result.json").write_text(json.dumps(entry, indent=2) + "\n")
    return entry


def load_gt_arms(root: Path, tunnel_id: str, model_id: str) -> list[dict]:
    tune_root = Path(root) / "data/development" / tunnel_id / model_slug(model_id) / "tune"
    rows = []
    if not tune_root.is_dir():
        return rows
    for path in sorted(tune_root.glob("*_result.json")):
        entry = json.loads(path.read_text())
        if "mIoU" not in entry:
            continue
        if not entry.get("arm"):
            entry["arm"] = path.name[: -len("_result.json")]
        entry["_mtime"] = path.stat().st_mtime
        rows.append(entry)
    rows.sort(key=lambda row: (-float(row.get("mIoU") or 0.0), str(row.get("arm") or "")))
    return rows


# Experience-closed on the 0.869 proud pack. Do not reopen.
COMPLEX_CLOSED_MECHANISMS = frozenset(
    {
        "mirror",
        "angle",
        "ring_shift",
        "proud_radius",
        "proud_residual",
        "dark",
        "angle_on_proud",
        "band_inner",
        "band_outer",
        "band_inner_on_proud",
        "band_outer_on_proud",
    }
)


def _slug(parent_arm: str) -> str:
    return parent_arm.replace("/", "_")


def propose_tries(
    family: str, parent_arm: str, done: set[str]
) -> list[dict]:
    """Residual knobs for one family. Skip banned and experience-closed names."""
    tag = _slug(parent_arm)
    if family == "continuous":
        specs = [
            {
                "action": "replay",
                "name": f"replay_dark_m1200_on_{tag}",
                "overrides": {"parameters_sam.json": {"dark_lining_below": -1200}},
                "rationale": "Stage-5 dark lining drop; continuous finds its own threshold.",
                "mechanism": "dark",
            },
            {
                "action": "replay",
                "name": f"replay_dark_m1380_on_{tag}",
                "overrides": {"parameters_sam.json": {"dark_lining_below": -1380}},
                "rationale": "Stage-5 dark lining drop one step below -1200.",
                "mechanism": "dark",
            },
            {
                "action": "replay",
                "name": f"replay_dark_m1500_on_{tag}",
                "overrides": {"parameters_sam.json": {"dark_lining_below": -1500}},
                "rationale": "Stage-5 dark lining drop one step below -1380.",
                "mechanism": "dark",
            },
            {
                "action": "replay",
                "name": f"replay_dark_m1600_on_{tag}",
                "overrides": {"parameters_sam.json": {"dark_lining_below": -1600}},
                "rationale": "Stage-5 dark lining drop one step below -1500.",
                "mechanism": "dark",
            },
            {
                "action": "replay",
                "name": f"replay_proud_r010_4mm_on_{tag}",
                "overrides": {
                    "parameters_sam.json": {
                        "proud_radius_m": 0.10,
                        "proud_residual_mm": 4.0,
                    }
                },
                "rationale": "Stage-5 proud lining drop; continuous finds its own residual.",
                "mechanism": "proud_residual",
            },
            {
                "action": "replay",
                "name": f"replay_proud_r010_6mm_on_{tag}",
                "overrides": {
                    "parameters_sam.json": {
                        "proud_radius_m": 0.10,
                        "proud_residual_mm": 6.0,
                    }
                },
                "rationale": "Stage-5 proud lining drop residual 6mm at radius 0.10.",
                "mechanism": "proud_residual",
            },
            {
                "action": "replay",
                "name": f"replay_proud_r010_8mm_on_{tag}",
                "overrides": {
                    "parameters_sam.json": {
                        "proud_radius_m": 0.10,
                        "proud_residual_mm": 8.0,
                    }
                },
                "rationale": "Stage-5 proud lining drop residual 8mm at radius 0.10.",
                "mechanism": "proud_residual",
            },
            {
                "action": "replay",
                "name": f"replay_proud_r008_6mm_on_{tag}",
                "overrides": {
                    "parameters_sam.json": {
                        "proud_radius_m": 0.08,
                        "proud_residual_mm": 6.0,
                    }
                },
                "rationale": "Stage-5 proud lining drop radius 0.08 at residual 6mm.",
                "mechanism": "proud_radius",
            },
            {
                "action": "replay",
                "name": f"replay_proud_r012_6mm_on_{tag}",
                "overrides": {
                    "parameters_sam.json": {
                        "proud_radius_m": 0.12,
                        "proud_residual_mm": 6.0,
                    }
                },
                "rationale": "Stage-5 proud lining drop radius 0.12 at residual 6mm.",
                "mechanism": "proud_radius",
            },
            {
                "action": "replay",
                "name": f"replay_template_scale_1p04_on_{tag}",
                "overrides": {"parameters_sam.json": {"template_scale": 1.04}},
                "rationale": "Grow templates further; residual K/A2 FN is Background.",
                "mechanism": "template_scale",
            },
            {
                "action": "replay",
                "name": f"replay_template_scale_1p06_on_{tag}",
                "overrides": {"parameters_sam.json": {"template_scale": 1.06}},
                "rationale": "Grow templates one more step after 1.04.",
                "mechanism": "template_scale",
            },
            {
                "action": "replay",
                "name": f"replay_k_height_810_on_{tag}",
                "overrides": {"parameters_sam.json": {"K_height": 810.0}},
                "rationale": "K height micro-step below 823.8 for residual K FN.",
                "mechanism": "k_height",
            },
            {
                "action": "replay",
                "name": f"replay_k_height_840_on_{tag}",
                "overrides": {"parameters_sam.json": {"K_height": 840.0}},
                "rationale": "K height micro-step above 823.8 for residual K FN.",
                "mechanism": "k_height",
            },
            {
                "action": "replay",
                "name": f"replay_crop_taper_600_on_{tag}",
                "overrides": {"parameters_sam.json": {"crop_taper_mm": 600}},
                "rationale": "Reduce crop taper on the current parent.",
                "mechanism": "crop_taper",
            },
            {
                "action": "replay",
                "name": f"replay_crop_taper_800_on_{tag}",
                "overrides": {"parameters_sam.json": {"crop_taper_mm": 800}},
                "rationale": "Increase crop taper on the current parent.",
                "mechanism": "crop_taper",
            },
            {
                "action": "full_run",
                "name": f"full_theta_low_1p45_on_{tag}",
                "overrides": {"parameters_denoising.json": {"mask_theta_low": 1.45}},
                "rationale": "Mild theta_low open for A2 FN in [1.0, 1.5).",
                "mechanism": "theta_low",
            },
            {
                "action": "replay",
                "name": f"replay_ab_height_3280_on_{tag}",
                "overrides": {"parameters_sam.json": {"AB_height": 3280.0}},
                "rationale": "AB height step below 3346.8.",
                "mechanism": "ab_height",
            },
            {
                "action": "replay",
                "name": f"replay_ab_height_3410_on_{tag}",
                "overrides": {"parameters_sam.json": {"AB_height": 3410.0}},
                "rationale": "AB height step above 3346.8.",
                "mechanism": "ab_height",
            },
            {
                "action": "replay",
                "name": f"replay_template_scale_1p00_on_{tag}",
                "overrides": {"parameters_sam.json": {"template_scale": 1.00}},
                "rationale": "Reset templates to 1.00 on the current parent.",
                "mechanism": "template_scale",
            },
            {
                "action": "replay",
                "name": f"replay_template_scale_1p08_on_{tag}",
                "overrides": {"parameters_sam.json": {"template_scale": 1.08}},
                "rationale": "Grow templates past 1.06 on the current parent.",
                "mechanism": "template_scale",
            },
            {
                "action": "replay",
                "name": f"replay_k_height_820_on_{tag}",
                "overrides": {"parameters_sam.json": {"K_height": 820.0}},
                "rationale": "K height step between 810 and 840.",
                "mechanism": "k_height",
            },
            {
                "action": "replay",
                "name": f"replay_k_height_860_on_{tag}",
                "overrides": {"parameters_sam.json": {"K_height": 860.0}},
                "rationale": "K height step above 840 on the current parent.",
                "mechanism": "k_height",
            },
            {
                "action": "replay",
                "name": f"replay_segwidth_1150_on_{tag}",
                "overrides": {"parameters_sam.json": {"segment_width": 1150}},
                "rationale": "Narrow segment width one step from 1200.",
                "mechanism": "segment_width",
            },
            {
                "action": "replay",
                "name": f"replay_segwidth_1250_on_{tag}",
                "overrides": {"parameters_sam.json": {"segment_width": 1250}},
                "rationale": "Widen segment width one step from 1200.",
                "mechanism": "segment_width",
            },
            {
                "action": "replay",
                "name": f"replay_angle_6p00_on_{tag}",
                "overrides": {"parameters_sam.json": {"angle": 6.00}},
                "rationale": "Angle step below 6.12 on the current parent.",
                "mechanism": "angle",
            },
            {
                "action": "replay",
                "name": f"replay_angle_6p24_on_{tag}",
                "overrides": {"parameters_sam.json": {"angle": 6.24}},
                "rationale": "Angle step above 6.12 on the current parent.",
                "mechanism": "angle",
            },
            {
                "action": "replay",
                "name": f"replay_crop_taper_500_on_{tag}",
                "overrides": {"parameters_sam.json": {"crop_taper_mm": 500}},
                "rationale": "Reduce crop taper below 600 on the current parent.",
                "mechanism": "crop_taper",
            },
            {
                "action": "replay",
                "name": f"replay_crop_taper_1000_on_{tag}",
                "overrides": {"parameters_sam.json": {"crop_taper_mm": 1000}},
                "rationale": "Increase crop taper above 800 on the current parent.",
                "mechanism": "crop_taper",
            },
        ]
        return [
            spec
            for spec in specs
            if spec["name"] not in done and spec["name"] not in CONTINUOUS_BANNED
        ]

    if family == "complex":
        specs = [
            {
                "action": "replay",
                "name": f"replay_template_scale_1p02_on_{tag}",
                "overrides": {"parameters_sam.json": {"template_scale": 1.02}},
                "rationale": "Grow K/A templates; residual K FN is the bottleneck.",
                "mechanism": "template_scale",
            },
            {
                "action": "replay",
                "name": f"replay_template_scale_0p98_on_{tag}",
                "overrides": {"parameters_sam.json": {"template_scale": 0.98}},
                "rationale": "Shrink templates one step the other side of 1.0.",
                "mechanism": "template_scale",
            },
            {
                "action": "replay",
                "name": f"replay_k_height_1200_on_{tag}",
                "overrides": {"parameters_sam.json": {"K_height": 1200.0}},
                "rationale": "K height step below 1226.97 for residual K FN.",
                "mechanism": "k_height",
            },
            {
                "action": "replay",
                "name": f"replay_k_height_1255_on_{tag}",
                "overrides": {"parameters_sam.json": {"K_height": 1255.0}},
                "rationale": "K height step above 1226.97 for residual K FN.",
                "mechanism": "k_height",
            },
            {
                "action": "replay",
                "name": f"replay_segwidth_1750_on_{tag}",
                "overrides": {"parameters_sam.json": {"segment_width": 1750}},
                "rationale": "Narrow segment width one step from 1800.",
                "mechanism": "segment_width",
            },
            {
                "action": "replay",
                "name": f"replay_segwidth_1850_on_{tag}",
                "overrides": {"parameters_sam.json": {"segment_width": 1850}},
                "rationale": "Widen segment width one step from 1800.",
                "mechanism": "segment_width",
            },
            {
                "action": "replay",
                "name": f"replay_crop_taper_900_on_{tag}",
                "overrides": {"parameters_sam.json": {"crop_taper_mm": 900}},
                "rationale": "Reduce crop taper one step from 1000.",
                "mechanism": "crop_taper",
            },
            {
                "action": "replay",
                "name": f"replay_crop_taper_1100_on_{tag}",
                "overrides": {"parameters_sam.json": {"crop_taper_mm": 1100}},
                "rationale": "Increase crop taper one step from 1000.",
                "mechanism": "crop_taper",
            },
            {
                "action": "replay",
                "name": f"replay_ab_height_3650_on_{tag}",
                "overrides": {"parameters_sam.json": {"AB_height": 3650.0}},
                "rationale": "AB height step below 3726.88.",
                "mechanism": "ab_height",
            },
            {
                "action": "replay",
                "name": f"replay_ab_height_3800_on_{tag}",
                "overrides": {"parameters_sam.json": {"AB_height": 3800.0}},
                "rationale": "AB height step above 3726.88.",
                "mechanism": "ab_height",
            },
            {
                "action": "replay",
                "name": f"replay_template_scale_1p04_on_{tag}",
                "overrides": {"parameters_sam.json": {"template_scale": 1.04}},
                "rationale": "Grow templates past 1.02 on the current parent.",
                "mechanism": "template_scale",
            },
            {
                "action": "replay",
                "name": f"replay_template_scale_0p96_on_{tag}",
                "overrides": {"parameters_sam.json": {"template_scale": 0.96}},
                "rationale": "Shrink templates past 0.98 on the current parent.",
                "mechanism": "template_scale",
            },
            {
                "action": "replay",
                "name": f"replay_k_height_1180_on_{tag}",
                "overrides": {"parameters_sam.json": {"K_height": 1180.0}},
                "rationale": "K height step below 1200 on the current parent.",
                "mechanism": "k_height",
            },
            {
                "action": "replay",
                "name": f"replay_k_height_1280_on_{tag}",
                "overrides": {"parameters_sam.json": {"K_height": 1280.0}},
                "rationale": "K height step above 1255 on the current parent.",
                "mechanism": "k_height",
            },
            {
                "action": "replay",
                "name": f"replay_segwidth_1700_on_{tag}",
                "overrides": {"parameters_sam.json": {"segment_width": 1700}},
                "rationale": "Narrow segment width past 1750.",
                "mechanism": "segment_width",
            },
            {
                "action": "replay",
                "name": f"replay_segwidth_1900_on_{tag}",
                "overrides": {"parameters_sam.json": {"segment_width": 1900}},
                "rationale": "Widen segment width past 1850.",
                "mechanism": "segment_width",
            },
            {
                "action": "replay",
                "name": f"replay_crop_taper_800_on_{tag}",
                "overrides": {"parameters_sam.json": {"crop_taper_mm": 800}},
                "rationale": "Reduce crop taper past 900.",
                "mechanism": "crop_taper",
            },
            {
                "action": "replay",
                "name": f"replay_crop_taper_1200_on_{tag}",
                "overrides": {"parameters_sam.json": {"crop_taper_mm": 1200}},
                "rationale": "Increase crop taper past 1100.",
                "mechanism": "crop_taper",
            },
            {
                "action": "replay",
                "name": f"replay_ab_height_3550_on_{tag}",
                "overrides": {"parameters_sam.json": {"AB_height": 3550.0}},
                "rationale": "AB height step below 3650.",
                "mechanism": "ab_height",
            },
            {
                "action": "replay",
                "name": f"replay_ab_height_3900_on_{tag}",
                "overrides": {"parameters_sam.json": {"AB_height": 3900.0}},
                "rationale": "AB height step above 3800.",
                "mechanism": "ab_height",
            },
        ]
        return [
            spec
            for spec in specs
            if spec["name"] not in done
            and spec["mechanism"] not in COMPLEX_CLOSED_MECHANISMS
        ]

    raise ValueError(f"no_residual_queue:{family}")


def proposed_tries(parent_arm: str = PARENT_ARM) -> list[dict]:
    """Compatibility wrapper for complex residual tries."""
    return propose_tries("complex", parent_arm, set())


def resume_state(
    root: Path,
    *,
    family: str,
    model_id: str = "grok",
    fresh: bool = False,
) -> tuple[str, float, int, set[str], list[dict]]:
    tunnel_id = FAMILY_TUNNEL[family]
    rows = load_gt_arms(root, tunnel_id, model_id)
    done = {str(row["arm"]) for row in rows}
    kept = [row for row in rows if row.get("kept")]
    seed = FAMILY_SEED[family]
    if kept:
        best = max(kept, key=lambda row: float(row["mIoU"]))
        parent_arm = str(best["arm"])
        parent_miou = float(best["mIoU"])
    else:
        parent_arm = str(seed["arm"])
        parent_miou = float(seed["miou"])
    if fresh:
        return parent_arm, parent_miou, 0, done, rows
    ordered = sorted(rows, key=lambda row: float(row.get("_mtime") or 0.0))
    no_rise = 0
    for row in reversed(ordered):
        if row.get("kept") and float(row["mIoU"]) + 1e-12 >= parent_miou:
            break
        no_rise += 1
    return parent_arm, parent_miou, no_rise, done, rows


def run_gt_episode(
    root: Path,
    *,
    family: str | None = None,
    tunnel_id: str | None = None,
    model_id: str = "grok",
    max_full_runs: int = 12,
    max_no_rise: int | None = None,
    resume: bool = False,
    fresh: bool = False,
) -> dict:
    from prior_agent.close_plan import close_plan
    from prior_agent.plan_rules import (
        apply_try_result,
        family_for_tunnel,
        max_no_rise_for_family,
        plan_stopped,
        target_for_family,
    )

    root = Path(root)
    if family is None:
        if tunnel_id is None:
            tunnel_id = "5-1"
        family = family_for_tunnel(tunnel_id)
    family = family.strip().lower()
    if family not in FAMILY_TUNNEL:
        raise ValueError(f"unsupported_family:{family}")
    tunnel_id = FAMILY_TUNNEL[family]
    target = target_for_family(family)
    if max_no_rise is None:
        max_no_rise = max_no_rise_for_family(family)
    else:
        max_no_rise = int(max_no_rise)

    existing = load_gt_arms(root, tunnel_id, model_id)
    if existing:
        parent_arm, parent_miou, no_rise, done_names, history = resume_state(
            root, family=family, model_id=model_id, fresh=fresh
        )
    else:
        seed = FAMILY_SEED[family]
        parent_arm = str(seed["arm"])
        parent_miou = float(seed["miou"])
        no_rise = 0
        done_names = set()
        history = []

    full_runs = sum(1 for row in history if row.get("action") == "full_run")
    stop_reason = "target_or_budget"

    while not plan_stopped(
        parent_miou, no_rise, target=target, max_no_rise=max_no_rise
    ):
        queue = propose_tries(family, parent_arm, done_names)
        if not queue:
            stop_reason = "no_residual_tries"
            print(
                f"STOP no_residual_tries parent={parent_arm} "
                f"no_rise={no_rise}/{max_no_rise} mIoU={parent_miou:.3f}",
                flush=True,
            )
            break
        try_spec = queue[0]
        action = try_spec["action"]
        if action == "full_run" and full_runs >= max_full_runs:
            done_names.add(try_spec["name"])
            continue
        print(
            f"TRY {try_spec['name']} action={action} source={parent_arm} "
            f"mechanism={try_spec['mechanism']} no_rise={no_rise}/{max_no_rise}",
            flush=True,
        )
        entry = run_gt_arm(
            root,
            tunnel_id=tunnel_id,
            model_id=model_id,
            name=try_spec["name"],
            overrides=try_spec["overrides"],
            source_arm=parent_arm,
            action=action,
            family=family,
            rationale=try_spec["rationale"],
        )
        if action == "full_run":
            full_runs += 1
        history.append(entry)
        done_names.add(entry["arm"])
        child_miou = float(entry["mIoU"])
        kept = child_miou > parent_miou
        entry["kept"] = kept
        entry["parent"] = parent_arm
        entry["parent_miou"] = parent_miou
        print(
            f"RESULT {entry['arm']} mIoU={child_miou:.3f} "
            f"kept={kept} parent={parent_arm}",
            flush=True,
        )
        parent_arm, parent_miou, no_rise = apply_try_result(
            parent_arm=parent_arm,
            parent_miou=parent_miou,
            no_rise=no_rise,
            child_arm=entry["arm"],
            child_miou=child_miou,
        )

    shelves = rebuild_gt_shelves(root, tunnel_id=tunnel_id, model_id=model_id)
    close_summary = close_plan(root, family)
    if not close_summary.get("architecture_ok", True):
        raise RuntimeError(
            "architecture_audit_open:"
            + ",".join(item["id"] for item in close_summary.get("architecture_audit") or [])
        )
    return {
        "family": family,
        "best": {"name": parent_arm, "mIoU": parent_miou},
        "full_runs": full_runs,
        "no_rise": no_rise,
        "stop_reason": stop_reason,
        "completed": len(history),
        "baseline_miou": 0.818 if family == "complex" else 0.850,
        "shelves": {key: str(path) for key, path in shelves.items()},
        "close_plan": close_summary,
        "history": [
            {
                "arm": row["arm"],
                "mIoU": row["mIoU"],
                "kept": row.get("kept"),
                "parent": row.get("parent"),
            }
            for row in history
        ],
    }


def _fmt(value: float | None, digits: int = 3) -> str:
    if value is None:
        return ""
    return f"{float(value):.{digits}f}"


def _family_for_tunnel(tunnel_id: str) -> str:
    from prior_agent.plan_rules import family_for_tunnel

    return family_for_tunnel(tunnel_id)


def _shelf_refs(family: str) -> str:
    if family == "complex":
        return (
            "Reference scores: labelled baseline **0.818**; seeded parent denoise "
            "band 3.72–3.85 **0.838**."
        )
    if family == "continuous":
        return "Reference scores: labelled baseline **0.850**; target **0.900**."
    if family == "staggered":
        return "Reference scores: family floor and best come from best.md."
    return "Reference scores: see best.md for this family."


def rebuild_gt_shelves(
    root: Path,
    tunnel_id: str = "5-1",
    model_id: str = "grok",
) -> dict[str, Path]:
    root = Path(root)
    family = _family_for_tunnel(tunnel_id)
    names = class_names_for_family(family if family != "sample" else "staggered")
    rows = load_gt_arms(root, tunnel_id, model_id)
    stem = f"{tunnel_id.replace('-', '_')}_gt_tune.md"
    dikw = root / "dikw"
    written = {
        "data": dikw / "data" / stem,
    }
    for path in written.values():
        path.parent.mkdir(parents=True, exist_ok=True)

    kept = [row for row in rows if row.get("kept")]
    best = max(kept, key=lambda row: float(row["mIoU"])) if kept else None
    class_cols = [names[i] for i in sorted(names) if i != 0]
    short_map = {
        "K-block": "K",
        "B1-block": "B1",
        "A1-block": "A1",
        "A2-block": "A2",
        "A3-block": "A3",
        "A4-block": "A4",
        "B2-block": "B2",
    }
    short = [short_map.get(name, name) for name in class_cols] + ["BG"]
    header = "| model | arm | parent | mIoU | " + " | ".join(short) + " | spill | kept |"
    sep = (
        "| --- | --- | --- | ---: | "
        + " | ".join(["---:"] * len(short))
        + " | ---: | --- |"
    )

    data_lines = [
        f"# {tunnel_id} GT push measurements",
        "",
        "Development episode with ground truth. Keep rule: mean IoU strictly "
        "above the parent.",
        "",
        _shelf_refs(family),
        "",
    ]
    if best is None:
        data_lines.append("No scored arms.")
        data_lines.append("")
    else:
        data_lines.extend(
            [
                f"Best kept mean IoU so far: **{_fmt(best['mIoU'])}** on "
                f"`{best.get('model')}/{best.get('arm')}`.",
                "",
                f"Scan `data/scans/{tunnel_id}.txt`. Family `{family}`. "
                f"Schema: {schema_label(names)}.",
                f"Arms under `data/development/{tunnel_id}/{model_slug(model_id)}/tune`.",
                "",
                header,
                sep,
            ]
        )
        for row in rows:
            classes = row.get("classes") or {}
            parent = row.get("parent") or ""
            parts = [
                f"| {row.get('model')} | `{row.get('arm')}` | `{parent}` | "
                f"{_fmt(row.get('mIoU'))} |"
            ]
            for name in class_cols:
                parts.append(f" {_fmt(classes.get(name))} |")
            parts.append(f" {_fmt(classes.get('Background'))} |")
            parts.append(f" {row.get('spill', '')} | {row.get('kept')} |")
            data_lines.append("".join(parts))
        data_lines.append("")
    written["data"].write_text("\n".join(data_lines))
    return written


def main(argv: list[str] | None = None) -> int:
    import argparse

    parser = argparse.ArgumentParser(description="Family GT push episode")
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[2])
    parser.add_argument(
        "--family",
        choices=sorted(FAMILY_TUNNEL),
        default=None,
        help="continuous or complex. Required unless --tunnel-id is set.",
    )
    parser.add_argument(
        "--tunnel-id",
        default=None,
        help="Legacy tunnel id (3-1 continuous, 5-1 complex).",
    )
    parser.add_argument("--model-id", default="grok")
    parser.add_argument("--max-full-runs", type=int, default=12)
    parser.add_argument(
        "--max-no-rise",
        type=int,
        default=None,
        help="Override the family no-rise budget for this episode only.",
    )
    parser.add_argument("--resume", action="store_true")
    parser.add_argument(
        "--fresh",
        action="store_true",
        help="Start a new plan from the best with no_rise=0.",
    )
    args = parser.parse_args(argv)
    family = args.family
    tunnel_id = args.tunnel_id
    if family is None and tunnel_id is None:
        parser.error("one of --family or --tunnel-id is required")
    if family == "staggered" or tunnel_id == "1-1":
        parser.error("staggered has no residual GT queue in this CLI")
    summary = run_gt_episode(
        args.root,
        family=family,
        tunnel_id=tunnel_id,
        model_id=args.model_id,
        max_full_runs=args.max_full_runs,
        max_no_rise=args.max_no_rise,
        resume=args.resume or args.fresh,
        fresh=args.fresh,
    )
    print(json.dumps({k: v for k, v in summary.items() if k != "history"}, indent=2))
    print(json.dumps(summary["history"], indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
