"""Load GA-only priors (traps / audit). Never LLM or proxy wisdom."""
from __future__ import annotations

import re
from pathlib import Path

FAMILIES = ("staggered", "continuous", "complex")

KEY_TOKEN_RE = re.compile(
    r"\b(dark_lining_below|proud_residual_mm|proud_radius_m|mask_r_low|mask_r_high|"
    r"mask_theta_low|mask_theta_high|smoothing_window_size|angle|template_scale|"
    r"K_height|AB_height|crop_taper_mm|depth_threshold_high|depth_threshold_low|"
    r"grad_threshold|binary_threshold|hough_threshold_oblique|minLineLength_oblique|"
    r"maxLineGap_oblique|window_size|upsampling_stage3_target_distance)\b"
)


def ga_audit_dir(root: Path) -> Path:
    return Path(root) / "dikw" / "wisdom" / "ga"


def ga_best_path(root: Path) -> Path:
    return ga_audit_dir(root) / "ga_best.md"


def ga_experience_path(root: Path, family: str) -> Path:
    return ga_audit_dir(root) / f"ga_{family}_tune_experience.md"


def ga_traps_path(root: Path) -> Path:
    return ga_audit_dir(root) / "traps.md"


def _read_family_section(path: Path, family: str) -> str:
    if not path.is_file():
        return ""
    text = path.read_text(encoding="utf-8")
    marker = f"## {family}"
    start = text.find(marker)
    if start < 0:
        return ""
    rest = text[start + len(marker) :]
    nxt = rest.find("\n## ")
    section = rest if nxt < 0 else rest[:nxt]
    return marker + section.strip("\n") + "\n"


def read_ga_best_section(root: Path, family: str) -> str:
    """Family section of ga_best.md audit (optional; missing → empty)."""
    return _read_family_section(ga_best_path(root), family)


def read_ga_traps_section(root: Path, family: str) -> str:
    """Family section of ga traps.md. Missing → empty."""
    return _read_family_section(ga_traps_path(root), family)


def read_ga_experience(root: Path, family: str) -> str:
    """Whole ga_<family>_tune_experience.md audit, or empty when missing."""
    path = ga_experience_path(root, family)
    if not path.is_file():
        return ""
    return path.read_text(encoding="utf-8")


def extract_key_bias(traps_section: str, experience_text: str = "") -> dict[str, float]:
    """Weight keys from GA traps/rules. Trap mentions lower eligibility."""
    weights: dict[str, float] = {}

    def _add(blob: str, delta: float) -> None:
        for key in KEY_TOKEN_RE.findall(blob or ""):
            weights[key] = max(0.05, weights.get(key, 1.0) + delta)

    if traps_section:
        _add(traps_section, -0.75)
    if experience_text:
        # Rules / tip lines still bias toward mentioned keys lightly.
        for line in experience_text.splitlines():
            low = line.strip().lower()
            if low.startswith("- trap") or "did not rise" in low:
                _add(line, -0.5)
            elif low.startswith("- rule") or low.startswith("- confirmed"):
                _add(line, 0.5)
            elif "tip arm=" in low:
                _add(line, 0.25)
    return weights
