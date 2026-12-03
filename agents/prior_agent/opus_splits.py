from __future__ import annotations

import json
from pathlib import Path
from typing import Callable

from prior_agent.client import OpusClient, parse_action
from prior_agent.debate import find_best_arm, run_agreed_full
from prior_agent.experience import experience_archive_path, load_all_experience_pages
from prior_agent.loop import api_model_for, seal_prediction
from prior_agent.prompt import TRACKED_INSTRUCTIONS
from prior_agent.runner import filter_overrides


ChatFn = Callable[[list[dict[str, str]]], str]


def normalize_ring_theta_splits(value):
    if value is None or value == {} or value == []:
        return []
    if isinstance(value, dict):
        return [dict(value)]
    if isinstance(value, list):
        return [dict(item) for item in value if isinstance(item, dict)]
    raise ValueError("ring_theta_split_not_object_or_list")

TARGET = 0.95
MAX_FULL_RUNS = 12
RING2_SPLIT = {
    "ring": 2,
    "source_label": 6,
    "theta": 12.4,
    "below_label": 2,
    "at_or_above_label": 1,
}
BASE_PACK = {
    "parameters_denoising.json": {"mask_r_low": 2.7, "mask_r_high": 2.79},
    "parameters_sam.json": {
        "angle": 7.55,
        "dark_lining_below": -1380,
        "mirror_k_geometry": True,
        "proud_radius_m": 0.08,
        "proud_residual_mm": 6.0,
        "ring_label_shifts": {"2": 1},
    },
}


def _split_key(entry: dict) -> str:
    return json.dumps(
        {
            "ring": int(entry["ring"]),
            "source_label": int(entry["source_label"]),
            "theta": float(entry["theta"]),
            "below_label": int(entry["below_label"]),
            "at_or_above_label": int(entry["at_or_above_label"]),
        },
        sort_keys=True,
    )


def validate_second_split(overrides: dict | None) -> str | None:
    try:
        cleaned = filter_overrides(overrides or {})
    except ValueError as exc:
        return str(exc)
    sam = cleaned.get("parameters_sam.json") or {}
    if sam.get("wrap_theta"):
        return "wrap_theta_closed"
    shifts = sam.get("ring_label_shifts") or {}
    if {str(k) for k in shifts} == {"5"}:
        return "ring5_wide_shift_closed"
    if set(sam.keys()) <= {"mirror_k_geometry"} and sam.get("mirror_k_geometry") is False:
        return "mirror_only_k_closed"
    splits = normalize_ring_theta_splits(sam.get("ring_theta_split"))
    if len(splits) < 2:
        return "need_ring2_and_ring5_splits"
    rings = [int(s["ring"]) for s in splits]
    if len(set(rings)) != len(rings):
        return "duplicate_ring_in_splits"
    if 2 not in rings or 5 not in rings:
        return "missing_ring2_or_ring5"
    ring2 = next(s for s in splits if int(s["ring"]) == 2)
    if _split_key(ring2) != _split_key(RING2_SPLIT):
        return "ring2_split_must_stay_unchanged"
    ring5 = next(s for s in splits if int(s["ring"]) == 5)
    try:
        source = int(ring5["source_label"])
        theta = float(ring5["theta"])
        below = int(ring5["below_label"])
        above = int(ring5["at_or_above_label"])
    except (KeyError, TypeError, ValueError):
        return "ring5_fields_invalid"
    for label in (source, below, above):
        if label < 0 or label > 6:
            return "label_outside_0_6"
    if source != 4:
        return "ring5_source_must_be_a2_label_4"
    if not (14.5 <= theta <= 15.5):
        return "ring5_theta_must_be_near_15"
    if {below, above} != {0, 4}:
        return "ring5_sides_must_be_background_0_and_a2_4"
    return None


def _case_record(root: Path, best: dict, history: list[dict], remaining: int) -> str:
    experience = load_all_experience_pages(root)
    scored = [
        {
            "name": h.get("name"),
            "mIoU": h.get("mIoU"),
            "classes": h.get("classes"),
            "overrides": h.get("overrides"),
        }
        for h in history
        if h.get("mIoU") is not None
    ]
    return (
        f"{TRACKED_INSTRUCTIONS}\n\n"
        "Episode constraint for these twelve runs: keep the 0.922 full pack and "
        "use ring_theta_split as a list with two entries. Entry 1 must be the "
        "unchanged ring-2 split "
        f"{json.dumps(RING2_SPLIT, sort_keys=True)}. Entry 2 must be a new "
        "ring-5 split with source_label 4 (A2), theta in [14.5, 15.5], and "
        "sides {0, 4} (Background and A2). Do not drop the ring-2 entry. "
        "Do not put both cuts on one ring. Do not use wrap_theta. "
        "A matched rebuild of the pack scored 0.920. Target is 0.95.\n\n"
        f"Full runs left: {remaining}. Current best mean IoU: {best['mIoU']:.3f} "
        f"on `{best['model']}/{best['name']}`. Class IoUs: "
        f"{json.dumps(best.get('classes') or {}, sort_keys=True)}.\n\n"
        f"Scores so far in this episode:\n{json.dumps(scored, indent=2)}\n\n"
        f"Loaded wisdom:\n{experience}\n"
    )


def _ask_action(chat: ChatFn, prompt: str) -> dict:
    return parse_action(chat([{"role": "user", "content": prompt}]))


def propose_full_run(
    chat: ChatFn,
    case: str,
    *,
    notice: str = "",
) -> dict:
    prompt = (
        "Propose the next full_run only. Reply with one JSON object "
        "(action=full_run, name, rationale, predicted_miou, overrides). "
        "overrides.parameters_sam.json.ring_theta_split must be a list of two "
        "objects as constrained in the case record.\n\n"
    )
    if notice:
        prompt += f"Previous proposal rejected: {notice}\n\n"
    prompt += case
    for _ in range(4):
        action = _ask_action(chat, prompt)
        if action.get("action") != "full_run":
            prompt = (
                "Reply with action full_run only, using the two-entry "
                "ring_theta_split list.\n\n" + case
            )
            continue
        try:
            filter_overrides(action.get("overrides") or {})
        except ValueError as exc:
            prompt = f"Illegal overrides ({exc}). Propose again.\n\n{case}"
            continue
        reason = validate_second_split(action.get("overrides") or {})
        if reason is None:
            # Ensure list form is stored.
            sam = (action.setdefault("overrides", {}).setdefault("parameters_sam.json", {}))
            sam["ring_theta_split"] = normalize_ring_theta_splits(
                sam.get("ring_theta_split")
            )
            # Fill missing base-pack keys so a full_run does not drop them.
            denoise = action["overrides"].setdefault("parameters_denoising.json", {})
            for key, value in BASE_PACK["parameters_denoising.json"].items():
                denoise.setdefault(key, value)
            for key, value in BASE_PACK["parameters_sam.json"].items():
                sam.setdefault(key, value)
            return action
        prompt = (
            f"Previous proposal rejected: {reason}. Keep the ring-2 split "
            "unchanged and add a ring-5 A2/Background cut with labels 0 and 4.\n\n"
            f"{case}"
        )
    raise ValueError("opus_split_proposal_failed")


def write_splits_page(root: Path, best: dict, history: list[dict]) -> Path:
    out = experience_archive_path(root, "opus_splits")
    lines = [
        "# Staggered tune experience (opus splits)",
        "",
        "Status: twelve Opus full runs on the second ring_theta_split control. "
        "Grok, GPT, Gemini, failures, agreed, and co-scientist pages were not modified.",
        "",
        f"Prior best mean IoU: **{best['mIoU']:.3f}** on "
        f"`{best['model']}/{best['name']}`.",
        f"Target: **{TARGET}**.",
        "",
        "Constraint: keep the ring-2 split and add a ring-5 A2/Background cut "
        "using label ids 0 Background and 4 A2.",
        "",
    ]
    for entry in history:
        lines.append(f"## {entry['name']}")
        lines.append("")
        lines.append(f"Rationale: {entry.get('rationale', '')}")
        lines.append("")
        if entry.get("mIoU") is None:
            lines.append("Score: not recorded.")
        else:
            delta = float(entry["mIoU"]) - float(best["mIoU"])
            lines.append(
                f"Mean IoU: **{entry['mIoU']:.3f}** "
                f"(vs prior best {delta:+.3f}; reached {TARGET}: "
                f"{float(entry['mIoU']) >= TARGET})."
            )
            lines.append(
                f"Class IoUs: {json.dumps(entry.get('classes') or {}, sort_keys=True)}."
            )
        lines.append("")
        lines.append("```json")
        lines.append(
            json.dumps(
                {
                    "predicted_miou": entry.get("predicted_miou"),
                    "overrides": entry.get("overrides") or {},
                },
                indent=2,
                sort_keys=True,
            )
        )
        lines.append("```")
        lines.append("")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(lines).rstrip() + "\n")
    return out


def run_opus_splits(
    root: Path,
    *,
    chat: ChatFn | None = None,
    max_full_runs: int = MAX_FULL_RUNS,
    run_full=None,
) -> dict:
    root = Path(root).resolve()
    best0 = find_best_arm(root)
    if chat is None:
        chat = OpusClient(root, model=api_model_for(root, "opus")).complete
    history: list[dict] = []
    for idx in range(1, max_full_runs + 1):
        best = find_best_arm(root)
        if float(best["mIoU"]) >= TARGET:
            break
        remaining = max_full_runs - idx + 1
        case = _case_record(root, best, history, remaining)
        print(f"opus_splits {idx}/{max_full_runs} propose", flush=True)
        action = propose_full_run(chat, case)
        name = str(action.get("name") or f"opus_split_{idx}")
        action["name"] = f"split12_{idx:02d}_{name}"[:120]
        if "rationale" not in action:
            action["rationale"] = "second ring split toward 0.95"
        print(f"opus_splits running {action['name']}", flush=True)
        if run_full is None:
            entry = run_agreed_full(root, action)
        else:
            # Test hook: seal then call stub runner.
            tune_root = root / "data/development/1-1/opus/tune"
            seal_prediction(tune_root / f"{action['name']}_PREDICTION.md", action)
            entry = run_full(root, action)
        history.append(
            {
                "name": entry.get("name") or action["name"],
                "rationale": action.get("rationale", ""),
                "predicted_miou": action.get("predicted_miou"),
                "mIoU": entry.get("mIoU"),
                "classes": entry.get("classes") or {},
                "overrides": entry.get("overrides") or action.get("overrides") or {},
            }
        )
        print(
            json.dumps(
                {
                    "name": history[-1]["name"],
                    "mIoU": history[-1]["mIoU"],
                    "classes": history[-1]["classes"],
                },
                indent=2,
            ),
            flush=True,
        )
        if float(history[-1]["mIoU"]) >= TARGET:
            break
    page = write_splits_page(root, best0, history)
    best = find_best_arm(root)
    return {
        "history": history,
        "best": best,
        "prior_best": best0,
        "page": str(page),
        "reached_target": float(best["mIoU"]) >= TARGET,
    }


def main(argv: list[str] | None = None) -> int:
    root = Path.cwd().resolve()
    report = run_opus_splits(root)
    print(
        json.dumps(
            {
                "prior_best": {
                    "mIoU": report["prior_best"]["mIoU"],
                    "name": report["prior_best"]["name"],
                },
                "best": {
                    "mIoU": report["best"]["mIoU"],
                    "name": report["best"]["name"],
                    "model": report["best"]["model"],
                },
                "runs": len(report["history"]),
                "reached_target": report["reached_target"],
                "page": report["page"],
            },
            indent=2,
        ),
        flush=True,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
