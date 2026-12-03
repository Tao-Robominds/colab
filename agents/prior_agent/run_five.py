from __future__ import annotations

import json
from pathlib import Path

from prior_agent.coscientist import idea_overrides_key, run_coscientist
from prior_agent.debate import find_best_arm, run_agreed_full, run_debate, write_agreed_page
from prior_agent.runner import model_slug


ROUNDS = 5
TARGET = 0.95
TUNNEL = "1-1"
SPEAKER_TUNE = "opus"


def _rounds_path(root: Path) -> Path:
    from prior_agent.experience import experience_archive_path

    return experience_archive_path(root, "rounds")


def _load_scored_keys(root: Path) -> set[str]:
    keys: set[str] = set()
    development = root / "data/development" / TUNNEL
    if not development.is_dir():
        return keys
    for model_dir in development.iterdir():
        tune = model_dir / "tune"
        if not tune.is_dir():
            continue
        for path in tune.glob("*_result.json"):
            entry = json.loads(path.read_text())
            keys.add(json.dumps(entry.get("overrides") or {}, sort_keys=True))
    return keys


def _append_round_log(root: Path, text: str) -> None:
    path = _rounds_path(root)
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.is_file():
        path.write_text(
            "# Staggered tune experience (rounds)\n\n"
            "Cumulative scores from repeated coscientist + debate tries toward 0.95.\n\n"
        )
    with path.open("a") as handle:
        handle.write(text.rstrip() + "\n\n")


def _ensure_action(idea: dict, round_idx: int, tag: str) -> dict:
    name = str(idea.get("name") or f"{tag}_r{round_idx}")
    name = f"r{round_idx}_{tag}_{name}"[:120]
    return {
        "action": "full_run",
        "name": name,
        "rationale": str(
            idea.get("rationale")
            or idea.get("observation")
            or f"{tag} agreed try round {round_idx}"
        ),
        "predicted_miou": idea.get("predicted_miou"),
        "diagnosis": str(idea.get("observation") or idea.get("diagnosis") or ""),
        "overrides": idea.get("overrides") or {},
    }


def _run_try(root: Path, action: dict, scored: set[str]) -> dict | None:
    key = json.dumps(action.get("overrides") or {}, sort_keys=True)
    if key in scored:
        print(f"skip duplicate overrides for {action['name']}", flush=True)
        return {
            "name": action["name"],
            "mIoU": None,
            "skipped": True,
            "reason": "duplicate_overrides",
            "overrides": action.get("overrides") or {},
        }
    print(f"running {action['name']}", flush=True)
    entry = run_agreed_full(root, action)
    scored.add(key)
    return {
        "name": entry["name"],
        "mIoU": entry["mIoU"],
        "classes": entry.get("classes") or {},
        "skipped": False,
        "overrides": entry.get("overrides") or {},
    }


def main() -> int:
    root = Path.cwd().resolve()
    scored = _load_scored_keys(root)
    best = find_best_arm(root)
    _append_round_log(
        root,
        "\n".join(
            [
                "## Seed before five rounds",
                "",
                f"Prior best: **{best['mIoU']:.3f}** on `{best['model']}/{best['name']}`.",
                "Already scored `fullpack_dark_m1370_proud_r008` at **0.920** "
                "(A2 0.879). Dark-cut -1370 on the full pack did not beat 0.922.",
                f"Target: **{TARGET}**.",
            ]
        ),
    )

    history: list[dict] = []
    for round_idx in range(1, ROUNDS + 1):
        print(f"==== round {round_idx}/{ROUNDS} ====", flush=True)
        best = find_best_arm(root)
        if float(best["mIoU"]) >= TARGET:
            print(f"target reached at {best['mIoU']:.3f}", flush=True)
            break

        print("coscientist", flush=True)
        cs = run_coscientist(root)
        cs_results = []
        for idea in cs.get("agreed") or []:
            action = _ensure_action(idea, round_idx, "cs")
            result = _run_try(root, action, scored)
            if result is not None:
                cs_results.append(result)

        print("debate", flush=True)
        debate = run_debate(root)
        debate_results = []
        if debate.get("agreed") and debate.get("action"):
            action = dict(debate["action"])
            action["action"] = "full_run"
            action["name"] = f"r{round_idx}_debate_{action.get('name') or 'agreed'}"[:120]
            if "rationale" not in action:
                action["rationale"] = action.get("diagnosis") or "debate agreed try"
            result = _run_try(root, action, scored)
            if result is not None:
                debate_results.append(result)
            write_agreed_page(
                root,
                debate,
                None if result is None or result.get("skipped") else {
                    "name": result["name"],
                    "mIoU": result["mIoU"],
                    "classes": result.get("classes") or {},
                },
            )
        else:
            write_agreed_page(root, debate, None)

        best = find_best_arm(root)
        round_entry = {
            "round": round_idx,
            "best_after": {
                "model": best["model"],
                "name": best["name"],
                "mIoU": best["mIoU"],
            },
            "coscientist": {
                "overlap": cs["comparison"]["overlap_count"],
                "same_rank": cs["comparison"]["same_rank"],
                "agreed_count": len(cs.get("agreed") or []),
                "results": cs_results,
            },
            "debate": {
                "agreed": bool(debate.get("agreed")),
                "results": debate_results,
            },
        }
        history.append(round_entry)
        lines = [
            f"## Round {round_idx}",
            "",
            f"Best after round: **{best['mIoU']:.3f}** on "
            f"`{best['model']}/{best['name']}`.",
            f"Co-scientist overlap={cs['comparison']['overlap_count']}, "
            f"same_rank={cs['comparison']['same_rank']}, "
            f"agreed={len(cs.get('agreed') or [])}.",
            f"Debate agreed={bool(debate.get('agreed'))}.",
            "",
        ]
        for label, results in (("coscientist", cs_results), ("debate", debate_results)):
            if not results:
                lines.append(f"{label}: no new run.")
                continue
            for result in results:
                if result.get("skipped"):
                    lines.append(f"{label}: skipped `{result['name']}` (duplicate).")
                    continue
                lines.append(
                    f"{label}: `{result['name']}` mean IoU **{result['mIoU']:.3f}**. "
                    f"Classes: {json.dumps(result.get('classes') or {}, sort_keys=True)}."
                )
        _append_round_log(root, "\n".join(lines))
        print(json.dumps(round_entry, indent=2), flush=True)
        if float(best["mIoU"]) >= TARGET:
            print(f"target reached at {best['mIoU']:.3f}", flush=True)
            break

    out = {
        "history": history,
        "best": find_best_arm(root),
        "rounds_page": str(_rounds_path(root)),
        "tune_slug": model_slug(SPEAKER_TUNE),
    }
    print(json.dumps(out, indent=2), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
