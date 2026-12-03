from __future__ import annotations

import json
import math
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Callable

from prior_agent.client import OpusClient
from prior_agent.debate import SPEAKERS, TARGET, find_best_arm
from prior_agent.experience import experience_archive_path, load_all_experience_pages
from prior_agent.loop import api_model_for
from prior_agent.prompt import TRACKED_INSTRUCTIONS
from prior_agent.runner import filter_overrides


ChatFn = Callable[[list[dict[str, str]]], str]

IDEA_COUNT = 6
ELO_GAMES = 3
ELO_K = 32
ELO_START = 1000.0
AGREE_ROUNDS = 2
LIST_CAP = 6


def overrides_canonical(overrides: dict | None) -> str:
    return json.dumps(overrides or {}, sort_keys=True)


def idea_overrides_key(idea: dict) -> str:
    return overrides_canonical(idea.get("overrides"))


def _leaf_keys(overrides: dict | None) -> set[str]:
    keys: set[str] = set()
    for fname, patch in (overrides or {}).items():
        if not isinstance(patch, dict):
            continue
        for key in patch:
            keys.add(f"{fname}:{key}")
    return keys


def _bucket_value(value) -> str:
    if isinstance(value, bool):
        return str(value)
    if isinstance(value, (int, float)):
        number = float(value)
        if abs(number) >= 100:
            return str(int(round(number / 10.0) * 10))
        if abs(number) >= 1:
            return f"{round(number, 1):.1f}"
        return f"{round(number, 2):.2f}"
    if isinstance(value, dict):
        return json.dumps(
            {str(k): _bucket_value(v) for k, v in sorted(value.items())},
            sort_keys=True,
        )
    return str(value)


def proximity_key(overrides: dict | None) -> str:
    parts: list[str] = []
    for fname, patch in sorted((overrides or {}).items()):
        if not isinstance(patch, dict):
            continue
        for key, value in sorted(patch.items()):
            parts.append(f"{fname}:{key}:{_bucket_value(value)}")
    return "|".join(parts)


def is_illegal_overrides(overrides: dict | None) -> bool:
    try:
        filter_overrides(overrides or {})
    except ValueError:
        return True
    return False


def is_falsified(overrides: dict | None) -> bool:
    overrides = overrides or {}
    sam = overrides.get("parameters_sam.json") or {}
    if not isinstance(sam, dict):
        return False
    shifts = sam.get("ring_label_shifts")
    if isinstance(shifts, dict):
        ring_keys = {str(k) for k in shifts}
        if ring_keys == {"5"}:
            return True
        if "1" in ring_keys:
            return True
    split = sam.get("ring_theta_split")
    if isinstance(split, dict):
        try:
            ring = int(split.get("ring"))
        except (TypeError, ValueError):
            ring = None
        if ring == 1:
            return True
        if ring == 5 and set(sam.keys()) <= {"ring_theta_split"}:
            # ring-5 theta alone is allowed only when ids are known; keep open
            pass
    other_files = {
        fname: patch
        for fname, patch in overrides.items()
        if fname != "parameters_sam.json" and patch
    }
    if (
        not other_files
        and set(sam.keys()) <= {"mirror_k_geometry"}
        and sam.get("mirror_k_geometry") is False
    ):
        return True
    return False


def normalize_idea(raw: dict) -> dict | None:
    if not isinstance(raw, dict):
        return None
    overrides = raw.get("overrides") or {}
    if raw.get("action") not in (None, "full_run"):
        return None
    if is_illegal_overrides(overrides) or is_falsified(overrides):
        return None
    name = str(raw.get("name") or "idea").strip() or "idea"
    return {
        "observation": str(raw.get("observation") or raw.get("rationale") or ""),
        "falsifier": str(raw.get("falsifier") or ""),
        "action": "full_run",
        "name": name,
        "predicted_miou": raw.get("predicted_miou"),
        "overrides": overrides,
        "rationale": str(raw.get("rationale") or ""),
    }


def parse_json_payload(text: str):
    body = text.strip()
    if body.startswith("```"):
        lines = body.splitlines()
        if lines and lines[0].startswith("```"):
            lines = lines[1:]
        if lines and lines[-1].strip() == "```":
            lines = lines[:-1]
        body = "\n".join(lines).strip()
    start_obj = body.find("{")
    start_arr = body.find("[")
    if start_obj < 0 and start_arr < 0:
        raise ValueError("json_missing")
    if start_arr >= 0 and (start_obj < 0 or start_arr < start_obj):
        end = body.rfind("]")
        if end < start_arr:
            raise ValueError("json_array_incomplete")
        return json.loads(body[start_arr : end + 1])
    end = body.rfind("}")
    if end < start_obj:
        raise ValueError("json_object_incomplete")
    return json.loads(body[start_obj : end + 1])


def _ask_json(chat: ChatFn, prompt: str):
    return parse_json_payload(chat([{"role": "user", "content": prompt}]))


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


def _idea_brief(idea: dict) -> dict:
    return {
        "name": idea.get("name"),
        "observation": idea.get("observation"),
        "falsifier": idea.get("falsifier"),
        "predicted_miou": idea.get("predicted_miou"),
        "overrides": idea.get("overrides") or {},
    }


def generate_ideas(chat: ChatFn, speaker: str, case: str) -> list[dict]:
    prompt = (
        f"COSCIENTIST_STAGE: generate\n"
        f"You are {speaker} running a solo co-scientist loop on the staggered 1-1 tune.\n"
        f"Target mean IoU is {TARGET}.\n"
        f"Generate exactly {IDEA_COUNT} distinct full_run ideas. "
        "Each idea must use different override keys or clearly different values. "
        "Do not use replay. Do not invent keys outside the legal list. "
        "Do not repeat falsified moves.\n"
        "Reply with one JSON object only:\n"
        '{"ideas":[{"observation":"...","falsifier":"...","action":"full_run",'
        '"name":"...","predicted_miou":0.0,"overrides":{}}]}\n\n'
        f"{case}"
    )
    payload = _ask_json(chat, prompt)
    raw_ideas = payload.get("ideas") if isinstance(payload, dict) else payload
    if not isinstance(raw_ideas, list):
        raise ValueError("generate_ideas_missing")
    ideas: list[dict] = []
    seen: set[str] = set()
    for raw in raw_ideas:
        idea = normalize_idea(raw)
        if idea is None:
            continue
        key = idea_overrides_key(idea)
        if key in seen:
            continue
        seen.add(key)
        ideas.append(idea)
        if len(ideas) >= IDEA_COUNT:
            break
    return ideas


def reflect_ideas(
    chat: ChatFn,
    speaker: str,
    case: str,
    ideas: list[dict],
    meta_note: str = "",
) -> list[dict]:
    if not ideas:
        return []
    note = f"Meta-review note from prior round:\n{meta_note}\n\n" if meta_note else ""
    prompt = (
        f"COSCIENTIST_STAGE: reflect\n"
        f"You are {speaker}. Review each idea. Drop it if illegal, falsified, "
        "or a near-duplicate of another idea in this list.\n"
        f"{note}"
        "Reply with one JSON object only:\n"
        '{"reviews":[{"name":"...","keep":true,"reason":"..."}]}\n\n'
        f"Ideas:\n{json.dumps([_idea_brief(i) for i in ideas], indent=2)}\n\n"
        f"{case}"
    )
    payload = _ask_json(chat, prompt)
    reviews = payload.get("reviews") if isinstance(payload, dict) else []
    keep_by_name: dict[str, bool] = {}
    if isinstance(reviews, list):
        for review in reviews:
            if not isinstance(review, dict):
                continue
            name = str(review.get("name") or "")
            keep_by_name[name] = bool(review.get("keep", True))
    kept: list[dict] = []
    seen_prox: set[str] = set()
    for idea in ideas:
        name = idea["name"]
        if name in keep_by_name and not keep_by_name[name]:
            continue
        if is_illegal_overrides(idea.get("overrides")) or is_falsified(
            idea.get("overrides")
        ):
            continue
        prox = proximity_key(idea.get("overrides"))
        if prox in seen_prox:
            continue
        seen_prox.add(prox)
        kept.append(idea)
    return kept


def _expected_score(rating_a: float, rating_b: float) -> float:
    return 1.0 / (1.0 + math.pow(10.0, (rating_b - rating_a) / 400.0))


def _update_elo(ratings: dict[str, float], winner_key: str, loser_key: str) -> None:
    ra = ratings[winner_key]
    rb = ratings[loser_key]
    ea = _expected_score(ra, rb)
    eb = _expected_score(rb, ra)
    ratings[winner_key] = ra + ELO_K * (1.0 - ea)
    ratings[loser_key] = rb + ELO_K * (0.0 - eb)


def pairwise_winner(
    chat: ChatFn,
    speaker: str,
    case: str,
    left: dict,
    right: dict,
    meta_note: str = "",
) -> str:
    note = f"Meta-review note:\n{meta_note}\n\n" if meta_note else ""
    prompt = (
        f"COSCIENTIST_STAGE: pairwise\n"
        f"You are {speaker}. Pairwise debate between two ideas. "
        "Choose which idea better explains a measurement the current best "
        "leaves unexplained. Do not choose by JSON taste.\n"
        f"{note}"
        "Reply with one JSON object only:\n"
        '{"winner":"left_or_right_name","reason":"..."}\n\n'
        f"Idea A:\n{json.dumps(_idea_brief(left), indent=2)}\n\n"
        f"Idea B:\n{json.dumps(_idea_brief(right), indent=2)}\n\n"
        f"{case}"
    )
    payload = _ask_json(chat, prompt)
    winner = str(payload.get("winner") or "") if isinstance(payload, dict) else ""
    if winner in {left["name"], right["name"]}:
        return winner
    if "a" in winner.lower() or left["name"] in winner:
        return left["name"]
    if "b" in winner.lower() or right["name"] in winner:
        return right["name"]
    return left["name"]


def rank_ideas(
    chat: ChatFn,
    speaker: str,
    case: str,
    ideas: list[dict],
    meta_note: str = "",
) -> list[dict]:
    if len(ideas) <= 1:
        return list(ideas)
    ratings = {idea_overrides_key(idea): ELO_START for idea in ideas}
    by_key = {idea_overrides_key(idea): idea for idea in ideas}
    keys = list(by_key)
    games_played = {key: 0 for key in keys}
    # Deterministic round-robin style: each idea plays up to ELO_GAMES opponents.
    for i, key in enumerate(keys):
        for offset in range(1, len(keys)):
            if games_played[key] >= ELO_GAMES:
                break
            other = keys[(i + offset) % len(keys)]
            if other == key:
                continue
            left = by_key[key]
            right = by_key[other]
            winner_name = pairwise_winner(
                chat, speaker, case, left, right, meta_note=meta_note
            )
            if winner_name == left["name"]:
                winner_key, loser_key = key, other
            else:
                winner_key, loser_key = other, key
            _update_elo(ratings, winner_key, loser_key)
            games_played[key] += 1
    ranked_keys = sorted(keys, key=lambda k: (-ratings[k], k))
    ranked = [by_key[k] for k in ranked_keys]
    for idea in ranked:
        idea["elo"] = ratings[idea_overrides_key(idea)]
    return ranked


def apply_proximity(ideas: list[dict]) -> list[dict]:
    kept: list[dict] = []
    seen: set[str] = set()
    for idea in ideas:
        prox = proximity_key(idea.get("overrides"))
        if prox in seen:
            continue
        seen.add(prox)
        kept.append(idea)
    return kept


def meta_review(
    chat: ChatFn,
    speaker: str,
    case: str,
    ideas: list[dict],
) -> str:
    prompt = (
        f"COSCIENTIST_STAGE: meta_review\n"
        f"You are {speaker}. Write one short note on the recurring reason "
        "ideas won or lost in this tournament.\n"
        "Reply with one JSON object only: {\"note\":\"...\"}\n\n"
        f"Ranked ideas:\n{json.dumps([_idea_brief(i) for i in ideas], indent=2)}\n\n"
        f"{case}"
    )
    payload = _ask_json(chat, prompt)
    if isinstance(payload, dict):
        return str(payload.get("note") or "")
    return ""


def evolve_top(
    chat: ChatFn,
    speaker: str,
    case: str,
    top: list[dict],
    meta_note: str,
) -> list[dict]:
    if not top:
        return []
    prompt = (
        f"COSCIENTIST_STAGE: evolve\n"
        f"You are {speaker}. Rewrite the top 2 ideas only. Use combine, "
        "analogy, an unconventional branch, or simplify. Keep full_run only.\n"
        f"Meta-review note:\n{meta_note}\n\n"
        "Reply with one JSON object only:\n"
        '{"ideas":[{"observation":"...","falsifier":"...","action":"full_run",'
        '"name":"...","predicted_miou":0.0,"overrides":{}}]}\n\n'
        f"Top ideas:\n{json.dumps([_idea_brief(i) for i in top[:2]], indent=2)}\n\n"
        f"{case}"
    )
    payload = _ask_json(chat, prompt)
    raw_ideas = payload.get("ideas") if isinstance(payload, dict) else payload
    if not isinstance(raw_ideas, list):
        return []
    children: list[dict] = []
    for raw in raw_ideas:
        idea = normalize_idea(raw)
        if idea is None:
            continue
        children.append(idea)
        if len(children) >= 2:
            break
    return children


def _log(message: str) -> None:
    print(message, flush=True)


def run_model_loop(
    chat: ChatFn,
    speaker: str,
    case: str,
) -> dict:
    _log(f"[{speaker}] generate")
    ideas = generate_ideas(chat, speaker, case)
    _log(f"[{speaker}] reflect ({len(ideas)} ideas)")
    ideas = reflect_ideas(chat, speaker, case, ideas)
    _log(f"[{speaker}] rank ({len(ideas)} ideas)")
    ideas = rank_ideas(chat, speaker, case, ideas)
    ideas = apply_proximity(ideas)
    _log(f"[{speaker}] meta-review")
    note = meta_review(chat, speaker, case, ideas)
    _log(f"[{speaker}] evolve top 2")
    children = evolve_top(chat, speaker, case, ideas[:2], note)
    children = reflect_ideas(chat, speaker, case, children, meta_note=note)
    # Children play the current top, then re-sort.
    merged = list(ideas)
    existing = {idea_overrides_key(i) for i in merged}
    for child in children:
        key = idea_overrides_key(child)
        if key in existing or not ideas:
            continue
        champion = ideas[0]
        winner = pairwise_winner(
            chat, speaker, case, child, champion, meta_note=note
        )
        child["elo"] = float(champion.get("elo", ELO_START)) + (
            ELO_K if winner == child["name"] else -ELO_K
        )
        merged.append(child)
        existing.add(key)
    merged = apply_proximity(merged)
    merged.sort(
        key=lambda idea: (-float(idea.get("elo", ELO_START)), idea_overrides_key(idea))
    )
    merged = merged[:LIST_CAP]
    _log(f"[{speaker}] done ({len(merged)} ideas)")
    return {
        "speaker": speaker,
        "ideas": merged,
        "meta_note": note,
    }


def compare_rankings(opus_ideas: list[dict], gpt_ideas: list[dict]) -> dict:
    opus_keys = [idea_overrides_key(i) for i in opus_ideas]
    gpt_keys = [idea_overrides_key(i) for i in gpt_ideas]
    set_o = set(opus_keys)
    set_g = set(gpt_keys)
    overlap = set_o & set_g
    union = set_o | set_g
    jaccard = (len(overlap) / len(union)) if union else 0.0
    opus_overlap_order = [k for k in opus_keys if k in overlap]
    gpt_overlap_order = [k for k in gpt_keys if k in overlap]
    return {
        "overlap_count": len(overlap),
        "jaccard": jaccard,
        "overlap_keys": sorted(overlap),
        "opus_overlap_order": opus_overlap_order,
        "gpt_overlap_order": gpt_overlap_order,
        "same_rank": opus_overlap_order == gpt_overlap_order,
        "same_group": set_o == set_g,
    }


def _union_catalog(opus_ideas: list[dict], gpt_ideas: list[dict]) -> dict[str, dict]:
    catalog: dict[str, dict] = {}
    for idea in opus_ideas + gpt_ideas:
        key = idea_overrides_key(idea)
        catalog.setdefault(key, idea)
    return catalog


def _parse_picks(payload, catalog: dict[str, dict]) -> list[dict]:
    raw = payload.get("picks") if isinstance(payload, dict) else payload
    if not isinstance(raw, list):
        return []
    picks: list[dict] = []
    seen: set[str] = set()
    for item in raw:
        if not isinstance(item, dict):
            continue
        overrides = item.get("overrides")
        key = None
        if overrides is not None:
            key = overrides_canonical(overrides)
        elif item.get("name"):
            for cand_key, cand in catalog.items():
                if cand.get("name") == item.get("name"):
                    key = cand_key
                    break
        if key is None or key not in catalog or key in seen:
            continue
        seen.add(key)
        picks.append(catalog[key])
        if len(picks) >= 2:
            break
    return picks


def agree_tries(
    chats: dict[str, ChatFn],
    case: str,
    opus_ideas: list[dict],
    gpt_ideas: list[dict],
    comparison: dict,
) -> dict:
    catalog = _union_catalog(opus_ideas, gpt_ideas)
    picks: dict[str, list[dict]] = {"opus": [], "gpt-5.6-sol": []}
    history: list[dict] = []
    for round_idx in range(AGREE_ROUNDS):
        for speaker in SPEAKERS:
            other = "gpt-5.6-sol" if speaker == "opus" else "opus"
            prompt = (
                f"COSCIENTIST_STAGE: agree\n"
                f"You are {speaker}. Both models ran the same co-scientist loop. "
                "Name one or two ideas from the union to try. Prefer overlap when "
                "the shared idea is strong. Reply with overrides that match an "
                "idea in the catalogs.\n"
                "Reply with one JSON object only:\n"
                '{"picks":[{"name":"...","overrides":{}}]}\n\n'
                f"Comparison: {json.dumps(comparison, indent=2)}\n\n"
                f"Opus ranked list:\n"
                f"{json.dumps([_idea_brief(i) for i in opus_ideas], indent=2)}\n\n"
                f"GPT ranked list:\n"
                f"{json.dumps([_idea_brief(i) for i in gpt_ideas], indent=2)}\n\n"
                f"Other model ({other}) latest picks:\n"
                f"{json.dumps([_idea_brief(i) for i in picks[other]], indent=2)}\n\n"
                f"{case}"
            )
            payload = _ask_json(chats[speaker], prompt)
            chosen = _parse_picks(payload, catalog)
            picks[speaker] = chosen
            history.append(
                {
                    "round": round_idx,
                    "speaker": speaker,
                    "picks": [_idea_brief(i) for i in chosen],
                }
            )
        left = {idea_overrides_key(i) for i in picks["opus"]}
        right = {idea_overrides_key(i) for i in picks["gpt-5.6-sol"]}
        shared = left & right
        if shared:
            agreed = []
            for key in picks["opus"]:
                k = idea_overrides_key(key)
                if k in shared:
                    agreed.append(key)
                if len(agreed) >= 2:
                    break
            return {
                "picks": picks,
                "history": history,
                "agreed": agreed[:2],
            }
    return {
        "picks": picks,
        "history": history,
        "agreed": [],
    }


def write_coscientist_page(root: Path, report: dict) -> Path:
    root = Path(root)
    out = experience_archive_path(root, "coscientist")
    best = report["best"]
    comparison = report["comparison"]
    lines = [
        "# Staggered tune experience (co-scientist)",
        "",
        "Status: Opus and GPT each ran a solo co-scientist loop. "
        "At most two shared full_runs were agreed. The pipeline was not run. "
        "Grok, GPT, Gemini, failures, and agreed pages were not modified.",
        "",
        f"Prior best mean IoU: **{best['mIoU']:.3f}** on "
        f"`{best['model']}/{best['name']}`.",
        f"Target: **{TARGET}**.",
        "",
        "## Comparison",
        "",
        f"Overlap count: {comparison['overlap_count']}.",
        f"Jaccard: {comparison['jaccard']:.3f}.",
        f"Same group: {comparison['same_group']}.",
        f"Same rank on overlap: {comparison['same_rank']}.",
        "",
        "Opus overlap order:",
        "",
        "```json",
        json.dumps(comparison["opus_overlap_order"], indent=2),
        "```",
        "",
        "GPT overlap order:",
        "",
        "```json",
        json.dumps(comparison["gpt_overlap_order"], indent=2),
        "```",
        "",
    ]
    for speaker in SPEAKERS:
        loop = report["loops"][speaker]
        lines.append(f"## {speaker}")
        lines.append("")
        lines.append(f"Meta-review: {loop.get('meta_note', '')}")
        lines.append("")
        for idx, idea in enumerate(loop["ideas"], start=1):
            lines.append(f"### {idx}. {idea.get('name')}")
            lines.append("")
            lines.append(f"Observation: {idea.get('observation', '')}")
            lines.append("")
            lines.append(f"Falsifier: {idea.get('falsifier', '')}")
            lines.append("")
            lines.append(
                "Proposal: "
                + json.dumps(
                    {
                        "action": "full_run",
                        "name": idea.get("name"),
                        "predicted_miou": idea.get("predicted_miou"),
                        "overrides": idea.get("overrides") or {},
                        "elo": idea.get("elo"),
                    },
                    sort_keys=True,
                )
            )
            lines.append("")
    agreed = report.get("agreed") or []
    lines.append("## Agreed tries")
    lines.append("")
    if agreed:
        lines.append(f"{len(agreed)} shared full_run(s). Pipeline not started.")
        lines.append("")
        lines.append("```json")
        lines.append(
            json.dumps([_idea_brief(i) for i in agreed], indent=2, sort_keys=True)
        )
        lines.append("```")
        lines.append("")
    else:
        lines.append("No shared picks after the agreement exchange. Pipeline not started.")
        lines.append("")
        for speaker in SPEAKERS:
            picks = report.get("agreement", {}).get("picks", {}).get(speaker) or []
            lines.append(
                f"{speaker} last picks: "
                + json.dumps([_idea_brief(i) for i in picks], sort_keys=True)
            )
            lines.append("")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(lines).rstrip() + "\n")
    return out


def run_coscientist(
    root: Path,
    *,
    chats: dict[str, ChatFn] | None = None,
) -> dict:
    root = Path(root).resolve()
    best = find_best_arm(root)
    case = _case_record(root, best)
    if chats is None:
        chats = {
            speaker: OpusClient(root, model=api_model_for(root, speaker)).complete
            for speaker in SPEAKERS
        }
    _log("starting parallel solo loops")
    with ThreadPoolExecutor(max_workers=2) as pool:
        futures = {
            speaker: pool.submit(run_model_loop, chats[speaker], speaker, case)
            for speaker in SPEAKERS
        }
        loops = {speaker: futures[speaker].result() for speaker in SPEAKERS}
    comparison = compare_rankings(
        loops["opus"]["ideas"],
        loops["gpt-5.6-sol"]["ideas"],
    )
    _log(
        "comparison: "
        f"overlap={comparison['overlap_count']} "
        f"same_rank={comparison['same_rank']}"
    )
    _log("agreement exchange")
    agreement = agree_tries(
        chats,
        case,
        loops["opus"]["ideas"],
        loops["gpt-5.6-sol"]["ideas"],
        comparison,
    )
    _log(f"agreed={len(agreement['agreed'])}")
    report = {
        "best": best,
        "loops": loops,
        "comparison": comparison,
        "agreement": agreement,
        "agreed": agreement["agreed"],
        "runner_called": False,
    }
    report["page"] = str(write_coscientist_page(root, report))
    return report


def main(argv: list[str] | None = None) -> int:
    root = Path.cwd().resolve()
    report = run_coscientist(root)
    print(
        json.dumps(
            {
                "best": {
                    "model": report["best"]["model"],
                    "name": report["best"]["name"],
                    "mIoU": report["best"]["mIoU"],
                },
                "comparison": report["comparison"],
                "agreed_count": len(report["agreed"]),
                "agreed": [_idea_brief(i) for i in report["agreed"]],
                "runner_called": report["runner_called"],
                "page": report["page"],
            },
            indent=2,
        ),
        flush=True,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
