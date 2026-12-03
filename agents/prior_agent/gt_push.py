from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
from collections import Counter
from pathlib import Path

import numpy as np
import pandas as pd

from prior_agent.deploy import _delete_from_stage, _pipeline_env, _python, case_root_for_family
from prior_agent.runner import (
    STAGE_OUTPUTS,
    clone_params,
    filter_overrides,
    model_slug,
    parse_performance,
    relay_output,
    spill_count,
    start_stage_from_overrides,
)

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
DEPLOY_PARENT = "complex_band_3p72_3p85_from_best_3p75_3p85"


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


def run_complex_stages_gt(
    root: Path,
    tune_root: Path,
    arm_name: str,
    params_dir: Path,
    scan_path: Path,
    subset_id: str,
    *,
    family: str = "complex",
    through_stage: int = 6,
    start_stage: int = 1,
) -> Path:
    if not 1 <= start_stage <= through_stage <= 6:
        raise ValueError(f"stage_range_invalid:{start_stage}:{through_stage}")
    root = Path(root)
    tune_root = Path(tune_root)
    dest = tune_root / arm_name
    case_root = case_root_for_family(root, family)
    env = _pipeline_env(root, tune_root, params_dir, scan_path, subset_id, family)
    exe = _python(root)
    stage_log = tune_root / f"{arm_name}_stages.log"

    if start_stage == 1:
        if dest.exists():
            shutil.rmtree(dest)
        command = [
            exe,
            "-u",
            str(case_root / "run_stages.py"),
            arm_name,
            "--through-stage",
            str(through_stage),
            "--out-root",
            str(tune_root),
            "--input",
            str(scan_path),
        ]
        proc = subprocess.Popen(
            command,
            cwd=str(root),
            env=env,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
        )
        assert proc.stdout is not None
        with stage_log.open("wb") as log_fp:
            relay_output(proc.stdout, log_fp)
        code = proc.wait()
        if code != 0:
            raise subprocess.CalledProcessError(code, command)
        return dest

    scripts = {
        1: "1_unfolding.py",
        2: "2_denoising.py",
        3: "3_enhancing.py",
        4: "4_detection.py",
        5: "5_sam.py",
        6: "6_evaluation.py",
    }
    mode = "ab" if stage_log.exists() else "wb"
    with stage_log.open(mode) as log_fp:
        for stage in range(start_stage, through_stage + 1):
            script = case_root / scripts[stage]
            command = [exe, "-u", str(script), arm_name]
            proc = subprocess.Popen(
                command,
                cwd=str(root),
                env=env,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
            )
            assert proc.stdout is not None
            relay_output(proc.stdout, log_fp)
            code = proc.wait()
            if code != 0:
                raise subprocess.CalledProcessError(code, command)
    return dest


def seed_parent_from_deployment(
    root: Path,
    *,
    tunnel_id: str = "5-1",
    model_id: str = "grok",
    deploy_arm: str = DEPLOY_PARENT,
    parent_arm: str = PARENT_ARM,
) -> dict:
    root = Path(root)
    slug = model_slug(model_id)
    deploy_tune = root / "data/deployment" / tunnel_id / slug / "tune"
    src = deploy_tune / deploy_arm
    src_params = deploy_tune / "params" / deploy_arm
    if not src.is_dir():
        raise FileNotFoundError(f"deploy_parent_missing:{src}")
    if not src_params.is_dir():
        raise FileNotFoundError(f"deploy_params_missing:{src_params}")

    tune_root = root / "data/development" / tunnel_id / slug / "tune"
    tune_root.mkdir(parents=True, exist_ok=True)
    dest = tune_root / parent_arm
    dest_params = tune_root / "params" / parent_arm
    if dest.exists():
        shutil.rmtree(dest)
    if dest_params.exists():
        shutil.rmtree(dest_params)
    shutil.copytree(src, dest)
    shutil.copytree(src_params, dest_params)

    scan_path = root / "data/scans" / f"{tunnel_id}.txt"
    perf = dest / "evaluation" / "performance.md"
    if not perf.is_file():
        run_complex_stages_gt(
            root,
            tune_root,
            parent_arm,
            dest_params,
            scan_path,
            tunnel_id,
            through_stage=6,
            start_stage=6,
        )
    metrics = parse_performance(perf if perf.is_file() else dest / "evaluation" / "performance.md")
    spill = spill_count(dest, scan_path) if (dest / "only_label.csv").is_file() else 0
    diagnosis = diagnose_arm(dest, scan_path, family="complex")
    (tune_root / "DIAGNOSIS.md").write_text(
        _diagnosis_markdown(diagnosis, parent_arm, tunnel_id)
    )
    entry = {
        "arm": parent_arm,
        "model": slug,
        "action": "seed",
        "parent": None,
        "overrides": {
            "parameters_denoising.json": {"mask_r_low": 3.72, "mask_r_high": 3.85}
        },
        "mIoU": metrics["mIoU"],
        "parent_miou": None,
        "classes": metrics.get("classes") or {},
        "spill": spill,
        "kept": True,
        "family": "complex",
        "rationale": (
            "Seeded from deployment arm that beat the labelled baseline under "
            "post-hoc GT. Denoise band 3.72-3.85 is the only change from the "
            "complex pack."
        ),
        "diagnosis": diagnosis["weakest"],
    }
    (tune_root / f"{parent_arm}_result.json").write_text(json.dumps(entry, indent=2) + "\n")
    return entry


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
        run_dir = run_complex_stages_gt(
            root,
            tune_root,
            name,
            params_dir,
            scan_path,
            tunnel_id,
            family=family,
            through_stage=6,
            start_stage=1,
        )
    elif action == "replay":
        if not source_arm:
            raise ValueError("replay_requires_source_arm")
        source_dir = tune_root / source_arm
        if not source_dir.is_dir():
            raise FileNotFoundError(f"replay_source_missing:{source_arm}")
        start_stage = start_stage_from_overrides(overrides, family=family)
        if start_stage == 1:
            raise ValueError("unfolding_requires_full_run")
        source_params = tune_root / "params" / source_arm
        base = source_params if source_params.is_dir() else family_dir
        params_dir = clone_params(
            base, tune_root / "params" / name, overrides, family=family
        )
        dest = tune_root / name
        if dest.exists():
            shutil.rmtree(dest)
        shutil.copytree(source_dir, dest)
        # Drop evaluation so stage 6 rewrites it; also drop from start_stage.
        _delete_from_stage(dest, start_stage)
        eval_dir = dest / "evaluation"
        if eval_dir.exists():
            shutil.rmtree(eval_dir)
        for name_out in STAGE_OUTPUTS.get(6, ()):
            path = dest / name_out
            if path.is_dir():
                shutil.rmtree(path)
            elif path.is_file():
                path.unlink()
        run_dir = run_complex_stages_gt(
            root,
            tune_root,
            name,
            params_dir,
            scan_path,
            tunnel_id,
            family=family,
            through_stage=6,
            start_stage=start_stage,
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
        rows.append(entry)
    rows.sort(key=lambda row: (-float(row.get("mIoU") or 0.0), str(row.get("arm") or "")))
    return rows


def proposed_tries(parent_arm: str = PARENT_ARM) -> list[dict]:
    """One-knob sequence from the K vs B1/B2 diagnosis on the 0.838 parent."""
    return [
        {
            "action": "replay",
            "name": "replay_mirror_k_on_parent_band_3p72_3p85",
            "source_arm": parent_arm,
            "overrides": {"parameters_sam.json": {"mirror_k_geometry": True}},
            "rationale": "K FN is mostly B1/B2; try mirror alone.",
            "mechanism": "mirror",
        },
        {
            "action": "replay",
            "name": "replay_angle_9p7_on_parent_band_3p72_3p85",
            "source_arm": parent_arm,
            "overrides": {"parameters_sam.json": {"angle": 9.7}},
            "rationale": "Angle micro-step around complex default 9.8.",
            "mechanism": "angle",
        },
        {
            "action": "replay",
            "name": "replay_angle_9p9_on_parent_band_3p72_3p85",
            "source_arm": parent_arm,
            "overrides": {"parameters_sam.json": {"angle": 9.9}},
            "rationale": "Angle micro-step the other side of 9.8.",
            "mechanism": "angle",
        },
        {
            "action": "full_run",
            "name": "full_band_3p70_3p85_from_parent",
            "source_arm": parent_arm,
            "overrides": {"parameters_denoising.json": {"mask_r_low": 3.70}},
            "rationale": "Widen inner denoise edge only.",
            "mechanism": "band_inner",
        },
        {
            "action": "full_run",
            "name": "full_band_3p74_3p85_from_parent",
            "source_arm": parent_arm,
            "overrides": {"parameters_denoising.json": {"mask_r_low": 3.74}},
            "rationale": "Tighten inner denoise edge only.",
            "mechanism": "band_inner",
        },
        {
            "action": "full_run",
            "name": "full_band_3p72_3p87_from_parent",
            "source_arm": parent_arm,
            "overrides": {"parameters_denoising.json": {"mask_r_high": 3.87}},
            "rationale": "Widen outer denoise edge only.",
            "mechanism": "band_outer",
        },
        {
            "action": "full_run",
            "name": "full_band_3p72_3p83_from_parent",
            "source_arm": parent_arm,
            "overrides": {"parameters_denoising.json": {"mask_r_high": 3.83}},
            "rationale": "Tighten outer denoise edge only.",
            "mechanism": "band_outer",
        },
        {
            "action": "replay",
            "name": "replay_proud_r010_6mm_on_parent_band_3p72_3p85",
            "source_arm": parent_arm,
            "overrides": {
                "parameters_sam.json": {
                    "proud_radius_m": 0.10,
                    "proud_residual_mm": 6.0,
                }
            },
            "rationale": "Proud cut alone on the kept denoise band.",
            "mechanism": "proud",
        },
        {
            "action": "replay",
            "name": "replay_ring4_shift_plus1_on_parent_band_3p72_3p85",
            "source_arm": parent_arm,
            "overrides": {"parameters_sam.json": {"ring_label_shifts": {"4": 1}}},
            "rationale": "Ring 4 holds the largest K FN count; one-ring shift.",
            "mechanism": "ring_shift",
        },
        {
            "action": "replay",
            "name": "replay_ring4_shift_minus1_on_parent_band_3p72_3p85",
            "source_arm": parent_arm,
            "overrides": {"parameters_sam.json": {"ring_label_shifts": {"4": -1}}},
            "rationale": "Opposite ring-4 shift.",
            "mechanism": "ring_shift",
        },
        {
            "action": "replay",
            "name": "replay_proud_r008_6mm_on_best",
            "source_arm": parent_arm,
            "overrides": {
                "parameters_sam.json": {
                    "proud_radius_m": 0.08,
                    "proud_residual_mm": 6.0,
                }
            },
            "rationale": "Proud radius micro-step after the kept 0.10 m cut.",
            "mechanism": "proud_radius",
        },
        {
            "action": "replay",
            "name": "replay_proud_r010_5mm_on_best",
            "source_arm": parent_arm,
            "overrides": {
                "parameters_sam.json": {
                    "proud_radius_m": 0.10,
                    "proud_residual_mm": 5.0,
                }
            },
            "rationale": "Proud residual micro-step after the kept 6 mm cut.",
            "mechanism": "proud_residual",
        },
        {
            "action": "replay",
            "name": "replay_proud_r010_7mm_on_best",
            "source_arm": parent_arm,
            "overrides": {
                "parameters_sam.json": {
                    "proud_radius_m": 0.10,
                    "proud_residual_mm": 7.0,
                }
            },
            "rationale": "Proud residual the other side of 6 mm.",
            "mechanism": "proud_residual",
        },
        {
            "action": "replay",
            "name": "replay_dark_m1300_on_best_proud",
            "source_arm": parent_arm,
            "overrides": {"parameters_sam.json": {"dark_lining_below": -1300}},
            "rationale": "Dark cut near K->BG intensity band on the kept proud pack.",
            "mechanism": "dark",
        },
        {
            "action": "replay",
            "name": "replay_angle_9p7_on_best_proud",
            "source_arm": parent_arm,
            "overrides": {"parameters_sam.json": {"angle": 9.7}},
            "rationale": "Re-open angle on the kept proud pack.",
            "mechanism": "angle_on_proud",
        },
        {
            "action": "replay",
            "name": "replay_angle_9p9_on_best_proud",
            "source_arm": parent_arm,
            "overrides": {"parameters_sam.json": {"angle": 9.9}},
            "rationale": "Angle other side on the kept proud pack.",
            "mechanism": "angle_on_proud",
        },
        {
            "action": "full_run",
            "name": "full_band_3p74_3p85_on_best_proud",
            "source_arm": parent_arm,
            "overrides": {"parameters_denoising.json": {"mask_r_low": 3.74}},
            "rationale": "Inner band edge on the kept proud pack.",
            "mechanism": "band_inner_on_proud",
        },
        {
            "action": "full_run",
            "name": "full_band_3p72_3p83_on_best_proud",
            "source_arm": parent_arm,
            "overrides": {"parameters_denoising.json": {"mask_r_high": 3.83}},
            "rationale": "Outer band edge on the kept proud pack.",
            "mechanism": "band_outer_on_proud",
        },
    ]


def run_gt_episode(
    root: Path,
    *,
    tunnel_id: str = "5-1",
    model_id: str = "grok",
    max_full_runs: int = 12,
    resume: bool = False,
) -> dict:
    from prior_agent.close_plan import close_plan
    from prior_agent.plan_rules import (
        MAX_NO_RISE,
        apply_try_result,
        family_for_tunnel,
        plan_stopped,
        target_for_family,
    )

    root = Path(root)
    family = family_for_tunnel(tunnel_id)
    target = target_for_family(family)
    existing = load_gt_arms(root, tunnel_id, model_id) if resume else []
    if resume and existing:
        history = existing
        kept = [row for row in existing if row.get("kept")]
        best_row = max(kept, key=lambda row: float(row["mIoU"])) if kept else existing[0]
        parent_arm = str(best_row["arm"])
        parent_miou = float(best_row["mIoU"])
        parent = next(
            (row for row in existing if row.get("arm") == PARENT_ARM),
            best_row,
        )
        ordered = sorted(
            existing,
            key=lambda row: float(row.get("_mtime") or 0.0),
        )
        no_rise = 0
        for row in reversed(ordered):
            if row.get("kept") and float(row["mIoU"]) + 1e-12 >= parent_miou:
                break
            no_rise += 1
    else:
        parent = seed_parent_from_deployment(
            root, tunnel_id=tunnel_id, model_id=model_id
        )
        parent_arm = parent["arm"]
        parent_miou = float(parent["mIoU"])
        no_rise = 0
        history = [parent]

    done_names = {row["arm"] for row in history}
    closed: set[str] = set()
    full_runs = sum(1 for row in history if row.get("action") == "full_run")

    while not plan_stopped(parent_miou, no_rise, target=target):
        progressed = False
        for try_spec in proposed_tries(parent_arm):
            mechanism = try_spec["mechanism"]
            if mechanism in closed:
                continue
            if try_spec["name"] in done_names:
                continue
            action = try_spec["action"]
            if action == "full_run" and full_runs >= max_full_runs:
                continue
            print(
                f"TRY {try_spec['name']} action={action} source={parent_arm} "
                f"mechanism={mechanism} no_rise={no_rise}/{MAX_NO_RISE}",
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
            old_parent = parent_arm
            parent_arm, parent_miou, no_rise = apply_try_result(
                parent_arm=parent_arm,
                parent_miou=parent_miou,
                no_rise=no_rise,
                child_arm=entry["arm"],
                child_miou=child_miou,
            )
            if parent_arm != old_parent:
                closed.clear()
            else:
                closed.add(mechanism)
            progressed = True
            break
        if not progressed:
            raise RuntimeError(
                f"no_residual_tries_for_parent:{parent_arm} "
                f"no_rise={no_rise}/{MAX_NO_RISE} mIoU={parent_miou:.3f}"
            )

    shelves = rebuild_gt_shelves(root, tunnel_id=tunnel_id, model_id=model_id)
    close_summary = close_plan(root, family)
    if not close_summary.get("architecture_ok", True):
        raise RuntimeError(
            "architecture_audit_open:"
            + ",".join(item["id"] for item in close_summary.get("architecture_audit") or [])
        )
    return {
        "best": {"name": parent_arm, "mIoU": parent_miou},
        "full_runs": full_runs,
        "no_rise": no_rise,
        "completed": len(history),
        "baseline_miou": 0.818 if family == "complex" else None,
        "parent_miou": float(parent["mIoU"]),
        "shelves": {key: str(path) for key, path in shelves.items()},
        "close_plan": close_summary,
        "history": [
            {
                "arm": row["arm"],
                "mIoU": row["mIoU"],
                "kept": row["kept"],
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
        return "Reference scores: family floor and stored best come from stored_best.md."
    return "Reference scores: see stored_best.md for this family."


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
        "above the parent. Deployment proxy shelves are separate.",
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

    parser = argparse.ArgumentParser(description="5-1 GT push episode")
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[2])
    parser.add_argument("--tunnel-id", default="5-1")
    parser.add_argument("--model-id", default="grok")
    parser.add_argument("--max-full-runs", type=int, default=12)
    parser.add_argument("--seed-only", action="store_true")
    parser.add_argument("--resume", action="store_true")
    args = parser.parse_args(argv)
    if args.seed_only:
        entry = seed_parent_from_deployment(
            args.root, tunnel_id=args.tunnel_id, model_id=args.model_id
        )
        print(json.dumps({"seeded": entry["arm"], "mIoU": entry["mIoU"]}, indent=2))
        return 0
    summary = run_gt_episode(
        args.root,
        tunnel_id=args.tunnel_id,
        model_id=args.model_id,
        max_full_runs=args.max_full_runs,
        resume=args.resume,
    )
    print(json.dumps({k: v for k, v in summary.items() if k != "history"}, indent=2))
    print(json.dumps(summary["history"], indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
