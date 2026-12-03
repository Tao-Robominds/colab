from __future__ import annotations

import json
from pathlib import Path
from typing import Callable

from prior_agent.client import OpusClient, parse_action
from prior_agent.experience import experience_archive_path, load_all_experience_pages
from prior_agent.loop import api_model_for, seal_prediction
from prior_agent.prompt import TRACKED_INSTRUCTIONS
from prior_agent.runner import (
    clone_params,
    parse_performance,
    run_full_pipeline,
    spill_count,
)


ChatFn = Callable[[list[dict[str, str]]], str]
RunFullFn = Callable[[Path, Path, str, Path, Path, str], Path]

MAX_ROUNDS = 6
TARGET = 0.95
SPEAKERS = ("opus", "gpt-5.6-sol")


def find_best_arm(root: Path, tunnel_id: str = "1-1") -> dict:
    development = root / "data/development" / tunnel_id
    best: dict | None = None
    best_miou = float("-inf")
    for model_dir in sorted(p for p in development.iterdir() if p.is_dir()):
        tune = model_dir / "tune"
        if not tune.is_dir():
            continue
        for path in tune.glob("*_result.json"):
            entry = json.loads(path.read_text())
            miou = entry.get("mIoU")
            if miou is None:
                continue
            if float(miou) > best_miou:
                best_miou = float(miou)
                best = {
                    "model": model_dir.name,
                    "name": entry.get("name") or path.name[: -len("_result.json")],
                    "mIoU": best_miou,
                    "classes": entry.get("classes") or {},
                    "overrides": entry.get("overrides") or {},
                    "action": entry.get("action"),
                    "path": str(tune / (entry.get("name") or path.name[: -len("_result.json")])),
                }
    if best is None:
        raise ValueError("no_scored_arms")
    return best


def overrides_key(action: dict) -> str:
    return json.dumps(action.get("overrides") or {}, sort_keys=True)


def proposals_agree(left: dict, right: dict) -> bool:
    if left.get("action") != "full_run" or right.get("action") != "full_run":
        return False
    return overrides_key(left) == overrides_key(right)


def _case_record(root: Path, best: dict) -> str:
    experience = load_all_experience_pages(root)
    return (
        f"{TRACKED_INSTRUCTIONS}\n\n"
        f"Current best mean IoU is {best['mIoU']:.3f} on "
        f"`{best['model']}/{best['name']}`. Class IoUs: "
        f"{json.dumps(best['classes'], sort_keys=True)}. "
        f"Best overrides: {json.dumps(best['overrides'], sort_keys=True)}.\n\n"
        f"Loaded wisdom:\n{experience}\n"
    )


def _opening_prompt(speaker: str, case: str) -> str:
    return (
        f"You are {speaker} in a two-model debate on the staggered 1-1 tune.\n"
        f"Target mean IoU is {TARGET}.\n"
        "Write a differential diagnosis of why the score is stuck, then one "
        "full_run treatment. Reply with one JSON object only:\n"
        "{\n"
        '  "diagnosis": "short differential",\n'
        '  "action": "full_run",\n'
        '  "name": "arm_name",\n'
        '  "rationale": "short",\n'
        '  "predicted_miou": 0.0,\n'
        '  "overrides": {}\n'
        "}\n"
        "Do not use replay. Do not invent keys outside the legal list.\n\n"
        f"{case}"
    )


def _rebuttal_prompt(
    speaker: str,
    case: str,
    other: str,
    other_proposal: dict,
) -> str:
    return (
        f"You are {speaker} in a two-model debate on the staggered 1-1 tune.\n"
        f"Target mean IoU is {TARGET}. Reach agreement with {other}.\n"
        f"{other}'s latest differential and proposal:\n"
        f"{json.dumps(other_proposal, indent=2, sort_keys=True)}\n\n"
        "Criticize that diagnosis if it is wrong. Then reply with one JSON "
        "object only in the same shape (diagnosis, action=full_run, name, "
        "rationale, predicted_miou, overrides). Prefer matching their "
        "overrides when their diagnosis is sound. Do not use replay.\n\n"
        f"{case}"
    )


def _ask(chat: ChatFn, prompt: str) -> dict:
    raw = chat([{"role": "user", "content": prompt}])
    action = parse_action(raw)
    if "diagnosis" not in action:
        action["diagnosis"] = str(action.get("rationale") or "")
    return action


def run_debate(
    root: Path,
    *,
    chats: dict[str, ChatFn] | None = None,
    max_rounds: int = MAX_ROUNDS,
) -> dict:
    root = Path(root).resolve()
    best = find_best_arm(root)
    case = _case_record(root, best)
    if chats is None:
        chats = {
            speaker: OpusClient(root, model=api_model_for(root, speaker)).complete
            for speaker in SPEAKERS
        }

    history: list[dict] = []
    proposals: dict[str, dict] = {}

    for speaker in SPEAKERS:
        proposal = _ask(chats[speaker], _opening_prompt(speaker, case))
        proposals[speaker] = proposal
        history.append({"round": 0, "speaker": speaker, "proposal": proposal})

    # Round 0 already ran. Later rounds are 1..max_rounds-1 (6 rounds total).
    for round_idx in range(1, max_rounds):
        if proposals_agree(proposals["opus"], proposals["gpt-5.6-sol"]):
            break
        for speaker in SPEAKERS:
            other = "gpt-5.6-sol" if speaker == "opus" else "opus"
            proposal = _ask(
                chats[speaker],
                _rebuttal_prompt(speaker, case, other, proposals[other]),
            )
            proposals[speaker] = proposal
            history.append(
                {"round": round_idx, "speaker": speaker, "proposal": proposal}
            )
        if proposals_agree(proposals["opus"], proposals["gpt-5.6-sol"]):
            break

    agreed = proposals_agree(proposals["opus"], proposals["gpt-5.6-sol"])
    return {
        "best": best,
        "history": history,
        "proposals": proposals,
        "agreed": agreed,
        "action": proposals["opus"] if agreed else None,
    }


def run_agreed_full(
    root: Path,
    action: dict,
    *,
    run_full: RunFullFn | None = None,
    tunnel_id: str = "1-1",
) -> dict:
    root = Path(root).resolve()
    if action.get("action") != "full_run":
        raise ValueError("agreed_action_not_full_run")
    name = str(action.get("name") or "debate_agreed")
    overrides = action.get("overrides") or {}
    tune_root = root / "data/development" / tunnel_id / "opus" / "tune"
    tune_root.mkdir(parents=True, exist_ok=True)
    family_dir = root / "configs/families/staggered"
    scan_path = root / "data/scans" / f"{tunnel_id}.txt"
    prediction_path = tune_root / f"{name}_PREDICTION.md"
    seal_prediction(prediction_path, action)
    params_dir = clone_params(family_dir, tune_root / "params" / name, overrides)
    runner = run_full or run_full_pipeline
    run_dir = runner(root, tune_root, name, params_dir, scan_path, tunnel_id)
    metrics = parse_performance(run_dir / "evaluation" / "performance.md")
    spill = (
        spill_count(run_dir, scan_path)
        if (run_dir / "only_label.csv").is_file()
        else 0
    )
    entry = {
        "name": name,
        "action": "full_run",
        "predicted_miou": action.get("predicted_miou"),
        "mIoU": metrics["mIoU"],
        "spill": spill,
        "kept": True,
        "classes": metrics["classes"],
        "source_arm": None,
        "overrides": overrides,
        "rationale": action.get("rationale", ""),
        "diagnosis": action.get("diagnosis", ""),
    }
    (tune_root / f"{name}_result.json").write_text(json.dumps(entry, indent=2) + "\n")
    return entry


def write_agreed_page(
    root: Path,
    debate: dict,
    result: dict | None,
) -> Path:
    root = Path(root)
    out = experience_archive_path(root, "agreed")
    lines = [
        "# Staggered tune experience (agreed)",
        "",
        "Status: one agreed full_run from the Opus/GPT debate. "
        "Grok, GPT, Gemini, and failures pages were not modified.",
        "",
        f"Prior best mean IoU: **{debate['best']['mIoU']:.3f}** on "
        f"`{debate['best']['model']}/{debate['best']['name']}`.",
        f"Target: **{TARGET}**.",
        "",
    ]
    for speaker in SPEAKERS:
        proposal = debate["proposals"][speaker]
        lines.append(f"## {speaker}")
        lines.append("")
        lines.append(f"Diagnosis: {proposal.get('diagnosis', '')}")
        lines.append("")
        lines.append(f"Rationale: {proposal.get('rationale', '')}")
        lines.append("")
        lines.append(
            "Proposal: "
            + json.dumps(
                {
                    "action": proposal.get("action"),
                    "name": proposal.get("name"),
                    "predicted_miou": proposal.get("predicted_miou"),
                    "overrides": proposal.get("overrides") or {},
                },
                sort_keys=True,
            )
        )
        lines.append("")
    if debate.get("agreed") and debate.get("action"):
        lines.append("## Agreement")
        lines.append("")
        lines.append("Both models matched on these overrides.")
        lines.append("")
        lines.append("```json")
        lines.append(json.dumps(debate["action"], indent=2, sort_keys=True))
        lines.append("```")
        lines.append("")
    else:
        lines.append("## No agreement")
        lines.append("")
        lines.append(
            f"No matching full_run overrides after {MAX_ROUNDS} rounds. "
            "The pipeline was not run."
        )
        lines.append("")
    if result is not None:
        lines.append("## One try")
        lines.append("")
        lines.append(
            f"Arm `{result['name']}` scored mean IoU **{result['mIoU']:.3f}**. "
            f"Class IoUs: {json.dumps(result.get('classes') or {}, sort_keys=True)}."
        )
        delta = float(result["mIoU"]) - float(debate["best"]["mIoU"])
        lines.append(
            f"Change versus prior best: {delta:+.3f}. "
            f"Reached target {TARGET}: {float(result['mIoU']) >= TARGET}."
        )
        lines.append("")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(lines).rstrip() + "\n")
    return out


def main(argv: list[str] | None = None) -> int:
    root = Path.cwd().resolve()
    debate = run_debate(root)
    result = None
    if debate["agreed"] and debate["action"] is not None:
        result = run_agreed_full(root, debate["action"])
    path = write_agreed_page(root, debate, result)
    print(
        json.dumps(
            {
                "agreed": debate["agreed"],
                "best": debate["best"],
                "result": (
                    None
                    if result is None
                    else {
                        "name": result["name"],
                        "mIoU": result["mIoU"],
                        "classes": result.get("classes"),
                    }
                ),
                "agreed_page": str(path),
            },
            indent=2,
        ),
        flush=True,
    )
    return 0 if debate["agreed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
