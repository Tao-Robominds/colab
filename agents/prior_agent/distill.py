from __future__ import annotations

import json
from pathlib import Path

from prior_agent.coscientist import is_falsified, proximity_key
from prior_agent.experience import (
    PROSE_KEYS,
    PROSE_LABELS,
    _evidence_block,
    _fallback_prose,
    distilled_experience_path,
    experience_dir,
    experience_path,
    experience_stem,
)
TUNNEL = "1-1"
BEST_MIOU = 0.922
MODEL_DIRS = (
    ("grok", "grok"),
    ("opus", "opus"),
    ("gpt-5.6-sol", "gpt"),
    ("gemini-3.5-flash", "gemini"),
)


def _load_entry(path: Path) -> dict:
    entry = json.loads(path.read_text())
    if not entry.get("name"):
        entry["name"] = path.name[: -len("_result.json")]
    return entry


def _diff_for(tune_root: Path, entry: dict) -> dict:
    diff_path = tune_root / f"{entry['name']}_diff.json"
    if diff_path.is_file():
        return json.loads(diff_path.read_text())
    return {
        "first_changed_stage": None,
        "stages": {},
        "parent": entry.get("source_arm"),
        "child": entry["name"],
    }


def _normalize_overrides(entry: dict) -> dict:
    overrides = entry.get("overrides")
    if isinstance(overrides, dict) and overrides:
        return overrides
    # Older grok rows stored knobs at the top level.
    knobs = {}
    sam = {}
    denoise = {}
    for key in (
        "mirror_k_geometry",
        "proud_radius_m",
        "proud_residual_mm",
        "dark_lining_below",
        "ring_label_shifts",
        "ring_theta_split",
        "angle",
        "segment_width",
        "wrap_theta",
        "AB_height",
        "K_height",
        "template_scale",
    ):
        if key in entry:
            sam[key] = entry[key]
    for key in ("mask_r_low", "mask_r_high", "mask_theta_low", "mask_theta_high"):
        if key in entry:
            denoise[key] = entry[key]
    if sam:
        knobs["parameters_sam.json"] = sam
    if denoise:
        knobs["parameters_denoising.json"] = denoise
    return knobs


def _closed_kind(overrides: dict, miou: float | None) -> bool:
    if is_falsified(overrides):
        return True
    sam = overrides.get("parameters_sam.json") or {}
    if sam.get("wrap_theta"):
        return True
    splits = sam.get("ring_theta_split")
    entries = []
    if isinstance(splits, dict):
        entries = [splits]
    elif isinstance(splits, list):
        entries = [s for s in splits if isinstance(s, dict)]
    has_ring5 = any(int(s.get("ring", -1)) == 5 for s in entries)
    if has_ring5 and miou is not None and float(miou) <= BEST_MIOU:
        # A ring-5 cut that does not raise mean IoU above the plateau is closed.
        return True
    return False


def extract_model_experience(
    root: Path,
    model_dir_name: str,
    *,
    display_name: str | None = None,
    tunnel_id: str = TUNNEL,
    kept_only: bool = False,
) -> Path:
    root = Path(root)
    stem = experience_stem(display_name or model_dir_name)
    tune_root = root / "data/development" / tunnel_id / model_dir_name / "tune"
    sections = [
        f"# Staggered tune experience ({stem})",
        "",
        f"Model: `{display_name or model_dir_name}`.",
        f"Scan: `data/scans/{tunnel_id}.txt`.",
        f"Arms: `data/development/{tunnel_id}/{model_dir_name}/tune`.",
        "",
        "Extracted from result files with no model call.",
        "",
    ]
    if not tune_root.is_dir():
        raise ValueError(f"missing_tune:{tune_root}")
    for path in sorted(tune_root.glob("*_result.json")):
        entry = _load_entry(path)
        if entry.get("action") == "stop":
            continue
        if "mIoU" not in entry:
            continue
        if kept_only and entry.get("kept") is False:
            continue
        overrides = _normalize_overrides(entry)
        entry = dict(entry)
        entry["overrides"] = overrides
        diff = _diff_for(tune_root, entry)
        prose = _fallback_prose(entry, diff)
        sections.append(f"## {entry['name']}")
        sections.append("")
        if entry.get("kept") is False:
            sections.append("Kept: false.")
            sections.append("")
        quality = entry.get("quality")
        if quality:
            sections.append(
                f"Quality measurement: {json.dumps(quality, sort_keys=True)}."
            )
            sections.append("")
        for key in PROSE_KEYS:
            sections.append(f"{PROSE_LABELS[key]}: {prose.get(key, '')}")
            sections.append("")
    out = experience_path(root, stem)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(sections).rstrip() + "\n")
    return out


def _load_kept_arms(root: Path, tunnel_id: str = TUNNEL) -> list[dict]:
    arms: list[dict] = []
    for model_dir_name, short in MODEL_DIRS:
        tune_root = root / "data/development" / tunnel_id / model_dir_name / "tune"
        if not tune_root.is_dir():
            continue
        for path in sorted(tune_root.glob("*_result.json")):
            entry = _load_entry(path)
            if entry.get("action") == "stop":
                continue
            if "mIoU" not in entry:
                continue
            if entry.get("kept") is False:
                continue
            overrides = _normalize_overrides(entry)
            arms.append(
                {
                    "model": short,
                    "model_dir": model_dir_name,
                    "name": entry["name"],
                    "mIoU": float(entry["mIoU"]),
                    "classes": entry.get("classes") or {},
                    "overrides": overrides,
                    "quality": entry.get("quality") or {},
                    "diff": _diff_for(tune_root, entry),
                    "rationale": entry.get("rationale") or "",
                    "stop_note": entry.get("stop_note") or "",
                    "proximity": proximity_key(overrides),
                }
            )
    return arms


def _cluster_arms(arms: list[dict]) -> list[dict]:
    clusters: dict[str, dict] = {}
    for arm in arms:
        if _closed_kind(arm["overrides"], arm["mIoU"]):
            continue
        key = arm["proximity"] or json.dumps(arm["overrides"], sort_keys=True)
        cluster = clusters.get(key)
        if cluster is None:
            clusters[key] = {
                "key": key,
                "overrides": arm["overrides"],
                "models": {arm["model"]},
                "arms": [arm],
                "best": arm,
            }
        else:
            cluster["models"].add(arm["model"])
            cluster["arms"].append(arm)
            if arm["mIoU"] > cluster["best"]["mIoU"]:
                cluster["best"] = arm
    ordered = sorted(
        clusters.values(),
        key=lambda c: (-c["best"]["mIoU"], sorted(c["models"])[0], c["best"]["name"]),
    )
    return ordered


def _gt_free_block(cluster: dict) -> list[str]:
    best = cluster["best"]
    quality = best.get("quality") or {}
    features = quality.get("features") or {}
    safeguards = quality.get("safeguards") or {}
    lines = [
        f"### {best['name']}",
        "",
        f"Models: {', '.join(sorted(cluster['models']))}.",
        "",
        f"Observable signature: {_evidence_block(best['diff'])}",
        "",
        "Cloud features: "
        + json.dumps(
            {
                "lining_frac": features.get("lining_frac"),
                "proud_frac": features.get("proud_frac"),
                "low_intensity_frac": features.get("low_intensity_frac"),
                "ring_coverage_min": safeguards.get("ring_coverage_min"),
                "intensity_floor": quality.get("intensity_floor"),
                "surface_support": safeguards.get("surface_support"),
                "joint_agreement": safeguards.get("joint_agreement"),
            },
            sort_keys=True,
        )
        + ".",
        "",
        f"Intervention: overrides `{json.dumps(best['overrides'], sort_keys=True)}`.",
        "",
        "Applicability: Kept arm on this scan. GT scores are omitted in this section.",
        "",
        f"Predicted response: {best.get('rationale') or 'Recorded cloud response.'}",
        "",
        f"Falsifier: {best.get('stop_note') or 'Cloud signature stays after the intervention.'}",
        "",
    ]
    return lines


def _load_failures_text(root: Path) -> str:
    path = experience_dir(root) / "staggered_tune_experience_failures.md"
    if path.is_file():
        return path.read_text().strip()
    return ""


def _gt_required_block(cluster: dict, failures_text: str) -> list[str]:
    best = cluster["best"]
    lines = [
        f"### {best['name']}",
        "",
        f"Models: {', '.join(sorted(cluster['models']))}.",
        "",
        f"Mean IoU: **{best['mIoU']:.3f}**.",
        f"Class IoUs: {json.dumps(best.get('classes') or {}, sort_keys=True)}.",
        "",
        f"Intervention: overrides `{json.dumps(best['overrides'], sort_keys=True)}`.",
        "",
        f"Rationale: {best.get('rationale') or 'Scored arm.'}",
        "",
        f"Falsifier: {best.get('stop_note') or 'Mean IoU does not rise.'}",
        "",
    ]
    return lines


def distill_tune_experience(root: Path, tunnel_id: str = TUNNEL) -> Path:
    root = Path(root)
    arms = _load_kept_arms(root, tunnel_id=tunnel_id)
    clusters = _cluster_arms(arms)
    failures_text = _load_failures_text(root)
    lines = [
        "# Staggered tune experience",
        "",
        "Status: one distilled experience file. Per-model archives live under "
        "`dikw/wisdom/experience/`. Quality proxy stays in wisdom.",
        "",
        f"Scan: `data/scans/{tunnel_id}.txt`.",
        f"Clusters: {len(clusters)} kept treatments after dropping closed kinds.",
        "",
        "## GT-free",
        "",
        "Cloud measurements only. No mean IoU and no class IoU.",
        "",
    ]
    for cluster in clusters:
        lines.extend(_gt_free_block(cluster))
    lines.extend(
        [
            "## GT-required",
            "",
            "Mean IoU, class IoUs, and the plateau diagnosis that needs ground truth.",
            "",
        ]
    )
    if failures_text:
        lines.append("### Failures diagnosis")
        lines.append("")
        # Skip the failures title line if present.
        body = failures_text
        if body.startswith("#"):
            body = "\n".join(body.splitlines()[1:]).strip()
        lines.append(body)
        lines.append("")
    for cluster in clusters:
        lines.extend(_gt_required_block(cluster, failures_text))
    out = distilled_experience_path(root)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(lines).rstrip() + "\n")
    return out


def main(argv: list[str] | None = None) -> int:
    root = Path.cwd().resolve()
    gemini = extract_model_experience(
        root,
        "gemini-3.5-flash",
        display_name="gemini",
    )
    distilled = distill_tune_experience(root)
    print(
        json.dumps(
            {
                "gemini": str(gemini),
                "distilled": str(distilled),
                "archive": str(experience_dir(root)),
            },
            indent=2,
        ),
        flush=True,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
