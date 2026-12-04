from __future__ import annotations

import os
from pathlib import Path

_HELPERS = Path(__file__).resolve().parent
_CASE_ROOT = _HELPERS.parent
_SAM4TUN_ROOT = _CASE_ROOT.parent
_REPO_ROOT = _SAM4TUN_ROOT.parent
CASE_ROOT = str(_CASE_ROOT)
SAM4TUN_ROOT = str(_SAM4TUN_ROOT)
REPO_ROOT = str(_REPO_ROOT)
PROTECTED_OUT_NAMES = frozenset({"baseline", "bo"})


class OutputPathError(RuntimeError):
    pass


def _out_root() -> str:
    override = (os.environ.get("RSI4TUN_OUT_ROOT") or os.environ.get("PROXY4TUN_OUT_ROOT") or "").strip()
    if override:
        return os.path.abspath(override)
    return os.path.join(CASE_ROOT, "data")


def pipeline_dir(tunnel_id: str) -> str:
    return os.path.join(_out_root(), tunnel_id)


def _is_protected_path(path: str | Path) -> bool:
    resolved = Path(path).resolve()
    parts = resolved.parts
    for name in PROTECTED_OUT_NAMES:
        if name in parts:
            try:
                data_idx = parts.index("data")
            except ValueError:
                continue
            if data_idx + 1 < len(parts) and parts[data_idx + 1] == name:
                return True
    return False


def prepare_output_dir(tunnel_id: str, *, overwrite: bool = False, resume: bool = False) -> str:
    out = pipeline_dir(tunnel_id)
    if _is_protected_path(out):
        raise OutputPathError(f"Refusing to write under protected experiment path: {out}")
    if os.path.isdir(out) and os.listdir(out):
        if not (overwrite or resume):
            raise OutputPathError(
                f"Output directory already exists and is not empty: {out}. "
                "Pass overwrite=True or resume=True."
            )
    os.makedirs(out, exist_ok=True)
    return out


def artifact_paths(tunnel_id: str) -> dict[str, str]:
    d = pipeline_dir(tunnel_id)
    input_override = (os.environ.get("RSI4TUN_INPUT_TXT") or os.environ.get("PROXY4TUN_INPUT_TXT") or "").strip()
    input_txt = input_override or os.path.join(REPO_ROOT, "data", "scans", f"{tunnel_id}.txt")
    sam_pkg = os.path.join(SAM4TUN_ROOT, "segment-anything")
    return {
        "input_txt": input_txt,
        "state": os.path.join(d, "state.pkl"),
        "unwrapped_csv": os.path.join(d, "unwrapped.csv"),
        "denoised_csv": os.path.join(d, "denoised.csv"),
        "enhanced_csv": os.path.join(d, "enhanced.csv"),
        "pixel_to_point": os.path.join(d, "pixel_to_point.pkl"),
        "depth_map": os.path.join(d, "depth_map.png"),
        "depth_map_outlier": os.path.join(d, "depth_map_outlier.npy"),
        "detected_lines": os.path.join(d, "detected_lines.png"),
        "initial_points": os.path.join(d, "initial_points.csv"),
        "results_pkl": os.path.join(d, "results.pkl"),
        "final_csv": os.path.join(d, "final.csv"),
        "only_label": os.path.join(d, "only_label.csv"),
        "evaluation_dir": os.path.join(d, "evaluation"),
        "monolith_dir": os.path.join(CASE_ROOT, "data", "monolith"),
        "sam_checkpoint": os.path.join(sam_pkg, "sam_vit_h_4b8939.pth"),
        "segment_anything": sam_pkg,
    }


def ensure_dir(
    tunnel_id: str,
    *,
    overwrite: bool = False,
    resume: bool = False,
    allow_existing: bool | None = None,
) -> dict[str, str]:
    out = pipeline_dir(tunnel_id)
    if _is_protected_path(out):
        raise OutputPathError(f"Refusing to write under protected experiment path: {out}")
    if allow_existing is False:
        prepare_output_dir(tunnel_id, overwrite=overwrite, resume=resume)
    else:
        os.makedirs(out, exist_ok=True)
    paths = artifact_paths(tunnel_id)
    os.makedirs(paths["evaluation_dir"], exist_ok=True)
    return paths


def monolith_data_dir() -> str:
    path = os.path.join(CASE_ROOT, "data", "monolith")
    os.makedirs(path, exist_ok=True)
    return path
