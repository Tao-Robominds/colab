"""Continuous 3-1 GT push. Uses shared plan_rules."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "agents"))

from prior_agent.close_plan import close_plan
from prior_agent.gt_push import rebuild_gt_shelves, run_gt_arm
from prior_agent.plan_rules import (
    MAX_NO_RISE,
    apply_try_result,
    plan_stopped,
    target_for_family,
)

TARGET = target_for_family("continuous")
SEED_PARENT = "baseline_continuous_pack"
SEED_MIOU = 0.850

BANNED_ARMS = {
    "full_theta_low_1p20_from_baseline",
    "full_band_2p85_2p97_from_baseline",
    "full_band_2p82_3p00_from_baseline",
}


def _slug(parent_arm: str) -> str:
    return parent_arm.replace("/", "_")


def propose_tries(parent_arm: str, done: set[str]) -> list[dict]:
    tag = _slug(parent_arm)
    specs = [
        {
            "name": f"replay_mirror_toggle_on_{tag}",
            "action": "replay",
            "overrides": {"parameters_sam.json": {"mirror_k_geometry": True}},
            "rationale": "Toggle mirror_k_geometry on the current parent.",
        },
        {
            "name": f"replay_mirror_off_on_{tag}",
            "action": "replay",
            "overrides": {"parameters_sam.json": {"mirror_k_geometry": False}},
            "rationale": "Force mirror_k_geometry off on the current parent.",
        },
        {
            "name": f"replay_angle_m0p12_on_{tag}",
            "action": "replay",
            "overrides": {"parameters_sam.json": {"angle": 6.0}},
            "rationale": "Angle micro-step below pack 6.12.",
        },
        {
            "name": f"replay_angle_p0p13_on_{tag}",
            "action": "replay",
            "overrides": {"parameters_sam.json": {"angle": 6.25}},
            "rationale": "Angle micro-step above pack 6.12.",
        },
        {
            "name": f"replay_angle_p0p28_on_{tag}",
            "action": "replay",
            "overrides": {"parameters_sam.json": {"angle": 6.4}},
            "rationale": "Larger angle step on the current parent.",
        },
        {
            "name": f"replay_segwidth_1180_on_{tag}",
            "action": "replay",
            "overrides": {"parameters_sam.json": {"segment_width": 1180}},
            "rationale": "Narrow segment width for pred_ring -1 misses.",
        },
        {
            "name": f"replay_segwidth_1220_on_{tag}",
            "action": "replay",
            "overrides": {"parameters_sam.json": {"segment_width": 1220}},
            "rationale": "Widen segment width for pred_ring -1 misses.",
        },
        {
            "name": f"replay_segwidth_1150_on_{tag}",
            "action": "replay",
            "overrides": {"parameters_sam.json": {"segment_width": 1150}},
            "rationale": "Further narrow segment width on the current parent.",
        },
        {
            "name": f"replay_extra_rings_2_on_{tag}",
            "action": "replay",
            "overrides": {"parameters_sam.json": {"extra_ring_segments": 2}},
            "rationale": "Extra ring segment for pred_ring -1 coverage.",
        },
        {
            "name": f"replay_template_scale_0p98_on_{tag}",
            "action": "replay",
            "overrides": {"parameters_sam.json": {"template_scale": 0.98}},
            "rationale": "Shrink block templates on the current parent.",
        },
        {
            "name": f"replay_template_scale_1p02_on_{tag}",
            "action": "replay",
            "overrides": {"parameters_sam.json": {"template_scale": 1.02}},
            "rationale": "Grow block templates on the current parent.",
        },
        {
            "name": f"replay_crop_taper_600_on_{tag}",
            "action": "replay",
            "overrides": {"parameters_sam.json": {"crop_taper_mm": 600}},
            "rationale": "Reduce crop taper on the current parent.",
        },
        {
            "name": f"replay_crop_taper_800_on_{tag}",
            "action": "replay",
            "overrides": {"parameters_sam.json": {"crop_taper_mm": 800}},
            "rationale": "Increase crop taper on the current parent.",
        },
        {
            "name": f"replay_k_height_810_on_{tag}",
            "action": "replay",
            "overrides": {"parameters_sam.json": {"K_height": 810.0}},
            "rationale": "K height micro-step below 823.8.",
        },
        {
            "name": f"replay_k_height_840_on_{tag}",
            "action": "replay",
            "overrides": {"parameters_sam.json": {"K_height": 840.0}},
            "rationale": "K height micro-step above 823.8.",
        },
        {
            "name": f"full_theta_low_1p45_on_{tag}",
            "action": "full_run",
            "overrides": {"parameters_denoising.json": {"mask_theta_low": 1.45}},
            "rationale": "Mild theta_low open for A2 FN in [1.0, 1.5).",
        },
    ]
    return [
        spec
        for spec in specs
        if spec["name"] not in done and spec["name"] not in BANNED_ARMS
    ]


def _load_rows(tune: Path) -> list[dict]:
    rows = []
    for path in tune.glob("*_result.json"):
        entry = json.loads(path.read_text())
        if "mIoU" not in entry:
            continue
        entry["_mtime"] = path.stat().st_mtime
        if not entry.get("arm"):
            entry["arm"] = path.name[: -len("_result.json")]
        rows.append(entry)
    return rows


def resume_state(tune: Path) -> tuple[str, float, int, set[str]]:
    rows = _load_rows(tune)
    done = {str(row["arm"]) for row in rows}
    kept = [row for row in rows if row.get("kept")]
    if kept:
        best = max(kept, key=lambda row: float(row["mIoU"]))
        parent_arm = str(best["arm"])
        parent_miou = float(best["mIoU"])
    else:
        parent_arm = SEED_PARENT
        parent_miou = SEED_MIOU
    ordered = sorted(rows, key=lambda row: float(row["_mtime"]))
    no_rise = 0
    for row in reversed(ordered):
        if row.get("kept") and float(row["mIoU"]) + 1e-12 >= parent_miou:
            break
        no_rise += 1
    return parent_arm, parent_miou, no_rise, done


def main() -> int:
    tune = ROOT / "data/development/3-1/grok/tune"
    parent_arm, parent_miou, no_rise, done = resume_state(tune)
    history: list[dict] = []
    print(
        f"RESUME parent={parent_arm} mIoU={parent_miou:.3f} "
        f"no_rise={no_rise}/{MAX_NO_RISE}",
        flush=True,
    )

    while not plan_stopped(parent_miou, no_rise, target=TARGET):
        queue = propose_tries(parent_arm, done)
        if not queue:
            raise RuntimeError(
                f"no_residual_tries_for_parent:{parent_arm} "
                f"no_rise={no_rise}/{MAX_NO_RISE} mIoU={parent_miou:.3f}"
            )
        spec = queue[0]
        print(
            f"TRY {spec['name']} no_rise={no_rise}/{MAX_NO_RISE} "
            f"parent={parent_arm} mIoU={parent_miou:.3f}",
            flush=True,
        )
        entry = run_gt_arm(
            ROOT,
            tunnel_id="3-1",
            model_id="grok",
            name=spec["name"],
            overrides=spec["overrides"],
            source_arm=parent_arm,
            action=spec["action"],
            family="continuous",
            rationale=spec["rationale"],
        )
        child_miou = float(entry["mIoU"])
        kept = child_miou > parent_miou
        entry["kept"] = kept
        entry["parent"] = parent_arm
        entry["parent_miou"] = parent_miou
        (tune / f"{spec['name']}_result.json").write_text(
            json.dumps(entry, indent=2) + "\n"
        )
        history.append(entry)
        done.add(spec["name"])
        print(
            f"RESULT {entry['arm']} mIoU={child_miou:.3f} kept={kept} "
            f"no_rise_before={no_rise}",
            flush=True,
        )
        parent_arm, parent_miou, no_rise = apply_try_result(
            parent_arm=parent_arm,
            parent_miou=parent_miou,
            no_rise=no_rise,
            child_arm=entry["arm"],
            child_miou=child_miou,
        )

    rebuild_gt_shelves(ROOT, tunnel_id="3-1", model_id="grok")
    close_summary = close_plan(ROOT, "continuous")
    if not close_summary.get("architecture_ok", True):
        raise RuntimeError(
            "architecture_audit_open:"
            + ",".join(item["id"] for item in close_summary.get("architecture_audit") or [])
        )
    summary = {
        "parent_arm": parent_arm,
        "best_miou": parent_miou,
        "no_rise": no_rise,
        "stopped": True,
        "close_plan": close_summary,
        "history": [
            {"arm": row["arm"], "mIoU": row["mIoU"], "kept": row["kept"]}
            for row in history
        ],
    }
    print(json.dumps(summary, indent=2), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
