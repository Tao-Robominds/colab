from __future__ import annotations

from pathlib import Path

FAMILIES = ("staggered", "continuous", "complex")

FAMILY_SPECS = {
    "staggered": {
        "scan": "1-1",
        "best": 0.922,
        "pack_rel": (
            "data/development/1-1/gemini-3.5-flash/tune/params/"
            "replay_angle_7p55_on_best_dark_m1380"
        ),
    },
    "continuous": {
        "scan": "3-1",
        "best": 0.880,
        "pack_rel": (
            "data/development/3-1/grok/tune/params/"
            "replay_crop_taper_800_on_replay_k_height_860_on_"
            "replay_k_height_840_on_replay_template_scale_1p02_on_best"
        ),
    },
    "complex": {
        "scan": "5-1",
        "best": 0.869,
        "pack_rel": (
            "data/development/5-1/grok/tune/params/"
            "replay_proud_r010_6mm_on_parent_band_3p72_3p85"
        ),
    },
}

PARAM_FILES = (
    "parameters_unfolding.json",
    "parameters_denoising.json",
    "parameters_enhancing.json",
    "parameters_detecting.json",
    "parameters_sam.json",
    "parameters_family.json",
)

N0 = 32
N1 = 8
SOBOL_ATTEMPT_CAP = 128
PHASE2_ATTEMPT_CAP = 32
CANDIDATE_POOL = 2048
MIN_CHEBYSHEV = 0.02
N_EXP = 10
SOBOL_SEED = 42
PHASE2_SEED = 43
ANCHOR_TOLERANCE = 0.01

HEAVY_ARTIFACTS = (
    "unwrapped.csv",
    "enhanced.csv",
    "state.pkl",
    "pixel_to_point.pkl",
    "results.pkl",
    "depth_map.png",
    "depth_map_viridis.png",
    "depth_map_outlier.npy",
    "detected_lines.png",
    "initial_prompt_points.png",
    "sam_depth_input.png",
    "sam_sample_block.png",
    "segmentation_results.png",
    "projected_point_cloud_bbox.png",
    "slice_point_cloud_2d.png",
    "ellipse_centres_3d.png",
    "tunnel_centre_curve_3d.png",
)


def pack_dir(root: Path, family: str) -> Path:
    return Path(root) / FAMILY_SPECS[family]["pack_rel"]


def scan_path(root: Path, family: str) -> Path:
    scan = FAMILY_SPECS[family]["scan"]
    return Path(root) / "data" / "scans" / f"{scan}.txt"


def calibration_root(root: Path, family: str) -> Path:
    return Path(root) / "data" / "calibration" / family


def trials_path(root: Path, family: str) -> Path:
    return calibration_root(root, family) / "trials.jsonl"
