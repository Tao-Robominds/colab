from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd

STAGE_FILES = {
    1: "parameters_unfolding.json",
    2: "parameters_denoising.json",
    3: "parameters_enhancing.json",
    4: "parameters_detecting.json",
    5: "parameters_sam.json",
}

REJECTED_KEYS = frozenset({"batch_size", "n_jobs"})

ALLOWED_UNFOLDING = {
    "delta",
    "vertical_filter_window",
    "ransac_threshold",
    "ransac_probability",
    "ransac_inlier_ratio",
    "ransac_sample_size",
    "ransac_initial_iterations",
    "ransac_inlier_threshold_multiplier",
    "polynomial_degree",
    "num_samples_factor",
    "t_extrapolation_start",
    "t_extrapolation_end",
    "diameter",
    "canonical_orientation",
    "theta_sign",
    "swap_tunnel_centers",
    "residual_recentre",
    "recentre_bin_size",
    "recentre_r_tolerance",
    "recentre_min_bin_points",
    "deterministic_theta_orientation",
    "top_tube_radius",
    "top_tube_top_n",
    "slice_spacing_factor",
    "random_seed",
}
ALLOWED_DENOISE = {
    "mask_r_low",
    "mask_r_high",
    "mask_theta_low",
    "mask_theta_high",
    "mask_theta_high_column",
    "y_step",
    "z_step",
    "grad_threshold",
    "smoothing_window_size",
    "smoothing_offset",
    "default_cutoff_z",
}
ALLOWED_ENHANCE = {
    "window_size",
    "enable_outlier_interpolation",
    "upsampling_stage1_target_distance",
    "upsampling_stage2_target_distance",
    "upsampling_stage3_target_distance",
    "curvature_threshold",
    "depth_threshold_low",
    "depth_threshold_high",
    "inter_radius",
    "duplicate_threshold",
    "n_segment_start",
    "n_segment_end",
    "num_neighbors",
    "num_interpolations",
    "resolution",
    "ring_spacing_factor",
    "coverage_mode",
    "use_upsampled_surface",
    "curvature_outlier_min",
}
ALLOWED_DETECT = {
    "binary_threshold",
    "morphological_kernel_size",
    "dilation_iterations",
    "hough_threshold_oblique",
    "minLineLength_oblique",
    "maxLineGap_oblique",
    "hough_threshold_horizontal",
    "minLineLength_horizontal",
    "maxLineGap_horizontal",
    "hough_threshold_vertical",
    "angle_range_oblique_positive",
    "angle_range_oblique_negative",
    "merge_distance",
    "ring_spacing_constant",
    "resolution",
    "K_height",
    "AB_height",
    "pattern_tolerance",
    "vertical_rho_mode",
    "vertical_rho_spacing_mm",
    "vertical_rho_min_factor",
    "vertical_rho_max_factor",
    "prompt_extrapolate_px",
    "key_pair_max_sep_px",
    "k_row_pattern",
    "k_row_tolerance",
    "k_row_action",
    "prefer_designed_spacing",
    "uniform_k_snap",
}
ALLOWED_SAM = {
    "mirror_k_geometry",
    "angle",
    "template_scale",
    "proud_residual_mm",
    "proud_radius_m",
    "K_height",
    "AB_height",
    "wrap_theta",
    "ring_label_shifts",
    "ring_theta_split",
    "dark_lining_below",
    "segment_per_ring",
    "segment_width",
    "extra_ring_segments",
    "block_template_scale",
    "multimask_output",
    "min_forward_blocks",
    "crop_taper_mm",
    "use_template_mask_input",
    "a1_wrap_negative_prompts",
    "circumferential_block_order",
    "reverse_circumferential",
    "processing",
}
ALLOWED_FILES = {
    "parameters_unfolding.json": ALLOWED_UNFOLDING,
    "parameters_denoising.json": ALLOWED_DENOISE,
    "parameters_enhancing.json": ALLOWED_ENHANCE,
    "parameters_detecting.json": ALLOWED_DETECT,
    "parameters_sam.json": ALLOWED_SAM,
}
STAGE_SCRIPTS = {
    1: "1_unfolding.py",
    2: "2_denoising.py",
    3: "3_enhancing.py",
    4: "4_detection.py",
    5: "5_sam.py",
    6: "6_evaluation.py",
}
STAGE_OUTPUTS = {
    1: ("unwrapped.csv",),
    2: ("denoised.csv",),
    3: (
        "enhanced.csv",
        "depth_map.npy",
        "depth_map.png",
        "depth_map_outlier.npy",
        "depth_map_viridis.png",
        "pixel_to_point.pkl",
    ),
    4: ("initial_points.csv", "detected_lines.png", "initial_prompt_points.png", "k_row_gate.json"),
    5: (
        "results.pkl",
        "final.csv",
        "only_label.csv",
        "segmentation_results.png",
        "sam_depth_input.png",
        "sam_sample_block.png",
    ),
    6: ("evaluation",),
}
LINING_NAMES = (
    "K-block",
    "B1-block",
    "A1-block",
    "A2-block",
    "A3-block",
    "B2-block",
)


def model_slug(model_id: str) -> str:
    text = (model_id or "model").strip()
    kept = []
    for ch in text:
        if ch.isalnum() or ch in "._-":
            kept.append(ch)
        else:
            kept.append("_")
    slug = "".join(kept).strip("._-") or "model"
    return slug.lower()


def deep_set(data: dict, patch: dict) -> None:
    for key, value in patch.items():
        if isinstance(value, dict) and isinstance(data.get(key), dict):
            deep_set(data[key], value)
        else:
            data[key] = value


def filter_overrides(overrides: dict, *, family: str | None = None) -> dict:
    from prior_agent.plan_rules import CONTINUOUS_UNSUPPORTED_SAM

    clean: dict = {}
    for fname, patch in (overrides or {}).items():
        if fname not in ALLOWED_FILES:
            raise ValueError(f"disallowed_param_file:{fname}")
        allowed = ALLOWED_FILES[fname]
        kept = {}
        for key, value in patch.items():
            if key in REJECTED_KEYS:
                raise ValueError(f"rejected_param_key:{fname}:{key}")
            if key not in allowed:
                raise ValueError(f"disallowed_param_key:{fname}:{key}")
            if (
                family == "continuous"
                and fname == "parameters_sam.json"
                and key in CONTINUOUS_UNSUPPORTED_SAM
            ):
                raise ValueError(f"unsupported_continuous_sam_key:{key}")
            kept[key] = value
        if kept:
            clean[fname] = kept
    return clean


def start_stage_from_overrides(overrides: dict, *, family: str | None = None) -> int:
    cleaned = filter_overrides(overrides, family=family)
    earliest = 6
    for stage, fname in STAGE_FILES.items():
        if fname in cleaned:
            earliest = min(earliest, stage)
    if earliest == 6 and cleaned:
        raise ValueError("override_stage_unresolved")
    return 1 if not cleaned else earliest


def clone_params(
    family_dir: Path,
    dest: Path,
    overrides: dict,
    *,
    family: str | None = None,
) -> Path:
    if dest.exists():
        shutil.rmtree(dest)
    shutil.copytree(family_dir, dest)
    for fname, patch in filter_overrides(overrides, family=family).items():
        path = dest / fname
        data = json.loads(path.read_text()) if path.is_file() else {}
        deep_set(data, patch)
        path.write_text(json.dumps(data, indent=2) + "\n")
    return dest


def parse_performance(perf_path: Path) -> dict:
    text = perf_path.read_text()
    out: dict = {"classes": {}}
    in_cls = False
    for line in text.splitlines():
        if "Mean IoU (mIoU):" in line:
            out["mIoU"] = float(line.split(":")[-1].strip())
        elif line.startswith("## Per-class"):
            in_cls = True
        elif in_cls and line.startswith("##"):
            break
        elif in_cls and line.startswith("- "):
            name, val = line[2:].split(":")
            out["classes"][name.strip()] = float(val.strip())
    if "mIoU" not in out:
        raise ValueError(f"miou_missing:{perf_path}")
    return out


def load_gt_labels(scan_path: Path) -> np.ndarray:
    frame = pd.read_csv(
        scan_path,
        sep=r"\s+",
        header=None,
        usecols=[4],
        dtype=np.int32,
        engine="c",
    )
    return frame.iloc[:, 0].to_numpy()


def spill_count(run_dir: Path, scan_path: Path) -> int:
    pred = (
        pd.read_csv(run_dir / "only_label.csv", usecols=["pred_labels"])["pred_labels"]
        .to_numpy()
        .astype(int)
    )
    gt = load_gt_labels(scan_path)
    return int(((gt == 0) & (pred >= 1) & (pred <= 6)).sum())


STAGE_LOG_BYTES = 64 * 1024


def relay_output(stream, dest, max_bytes: int = STAGE_LOG_BYTES) -> None:
    kept = bytearray()
    dropped = False
    while True:
        block = stream.read(8192)
        if not block:
            break
        kept.extend(block)
        if len(kept) > max_bytes:
            dropped = True
            del kept[:-max_bytes]
    if dropped:
        dest.write(b"... earlier log dropped ...\n")
    dest.write(kept)


def lining_guard(classes: dict, baseline_classes: dict, margin: float = 0.02) -> tuple[bool, list[str]]:
    fails = []
    for name in LINING_NAMES:
        base = baseline_classes.get(name)
        got = classes.get(name)
        if base is None or got is None:
            fails.append(f"{name}: missing")
            continue
        if got < base - margin:
            fails.append(f"{name}: {got:.3f} < {base - margin:.3f}")
    return (len(fails) == 0), fails


def case_root_for_family(root: Path, family: str) -> Path:
    return Path(root) / "sam4tun" / family


def _case_root(root: Path, subset_id: str, family: str | None = None) -> Path:
    if family:
        return case_root_for_family(root, family)
    case = "sample" if subset_id == "sample" else "staggered"
    return root / "sam4tun" / case


def _python(root: Path) -> str:
    python = root / "venv/bin/python"
    return str(python) if python.is_file() else sys.executable


def _pipeline_env(
    root: Path,
    tune_root: Path,
    params_dir: Path,
    scan_path: Path,
    subset_id: str,
    *,
    family: str | None = None,
) -> dict:
    case_root = _case_root(root, subset_id, family)
    env = os.environ.copy()
    for key in list(env):
        if key.startswith("PROXY4TUN_"):
            del env[key]
    env["MPLBACKEND"] = "Agg"
    env["RSI4TUN_OUT_ROOT"] = str(tune_root)
    env["RSI4TUN_INPUT_TXT"] = str(scan_path)
    env["RSI4TUN_PARAMS_DIR"] = str(params_dir)
    env["RSI4TUN_TUNNEL_META"] = str(root / "configs/meta/tunnel_meta.json")
    env["RSI4TUN_SUBSET"] = subset_id
    env["PYTHONPATH"] = os.pathsep.join(
        [
            str(case_root),
            str(root / "sam4tun/segment-anything"),
            env.get("PYTHONPATH", ""),
        ]
    )
    return env


def _run_stage_scripts(
    root: Path,
    tune_root: Path,
    arm_name: str,
    params_dir: Path,
    scan_path: Path,
    subset_id: str,
    start_stage: int,
    end_stage: int = 6,
    *,
    family: str | None = None,
) -> Path:
    case_root = _case_root(root, subset_id, family)
    env = _pipeline_env(
        root, tune_root, params_dir, scan_path, subset_id, family=family
    )
    exe = _python(root)
    stage_log = tune_root / f"{arm_name}_stages.log"
    with stage_log.open("ab") as log_fp:
        for stage in range(start_stage, end_stage + 1):
            script = case_root / STAGE_SCRIPTS[stage]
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
    return tune_root / arm_name


def run_full_pipeline(
    root: Path,
    tune_root: Path,
    arm_name: str,
    params_dir: Path,
    scan_path: Path,
    subset_id: str,
    *,
    family: str | None = None,
    through_stage: int = 6,
) -> Path:
    if not 1 <= int(through_stage) <= 6:
        raise ValueError(f"through_stage_invalid:{through_stage}")
    dest = tune_root / arm_name
    if dest.exists():
        shutil.rmtree(dest)
    tune_root.mkdir(parents=True, exist_ok=True)
    env = _pipeline_env(
        root, tune_root, params_dir, scan_path, subset_id, family=family
    )
    case_root = _case_root(root, subset_id, family)
    exe = _python(root)
    stage_log = tune_root / f"{arm_name}_stages.log"
    command = [
        exe,
        "-u",
        str(case_root / "run_stages.py"),
        arm_name,
        "--through-stage",
        str(int(through_stage)),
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


def _delete_from_stage(dest: Path, start_stage: int) -> None:
    for stage in range(start_stage, 7):
        for name in STAGE_OUTPUTS.get(stage, ()):
            path = dest / name
            if path.is_dir():
                shutil.rmtree(path)
            elif path.is_file():
                path.unlink()


def replay_pipeline(
    root: Path,
    tune_root: Path,
    arm_name: str,
    source_arm: str,
    params_dir: Path,
    scan_path: Path,
    subset_id: str,
    start_stage: int,
    *,
    family: str | None = None,
    through_stage: int = 6,
) -> Path:
    if not 2 <= start_stage <= 6:
        raise ValueError(f"replay_start_invalid:{start_stage}")
    if not 1 <= int(through_stage) <= 6:
        raise ValueError(f"through_stage_invalid:{through_stage}")
    if int(start_stage) > int(through_stage):
        raise ValueError(
            f"replay_stage_order:{start_stage}:{through_stage}"
        )
    source_dir = tune_root / source_arm
    if not source_dir.is_dir():
        raise FileNotFoundError(f"replay_source_missing:{source_arm}")
    if not (source_dir / "state.pkl").is_file():
        raise FileNotFoundError(f"replay_state_missing:{source_arm}")
    dest = tune_root / arm_name
    if dest.exists():
        shutil.rmtree(dest)
    shutil.copytree(source_dir, dest)
    _delete_from_stage(dest, start_stage)
    return _run_stage_scripts(
        root,
        tune_root,
        arm_name,
        params_dir,
        scan_path,
        subset_id,
        start_stage,
        int(through_stage),
        family=family,
    )
