"""Wait for Opus, refresh GT failures, run GPT, then write a reflection page."""
from __future__ import annotations

import json
import os
import subprocess
import sys
import time
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]


def wait_for(path: Path, label: str, pid_hint: str) -> None:
    print(f"waiting for {label}: {path}", flush=True)
    while not path.is_file():
        alive = subprocess.run(
            ["pgrep", "-f", pid_hint],
            capture_output=True,
            text=True,
        )
        if alive.returncode != 0:
            # allow brief gap between watchdog restarts
            time.sleep(30)
            if not path.is_file() and subprocess.run(
                ["pgrep", "-f", "prior_agent"], capture_output=True
            ).returncode != 0:
                raise SystemExit(f"{label} died without summary")
        time.sleep(60)
    summary = json.loads(path.read_text())
    print(
        f"{label} done:",
        {
            k: summary.get(k)
            for k in ("reached_target", "best", "full_runs", "model_id")
        },
        flush=True,
    )


def best_arm_final(slug: str) -> tuple[Path, str]:
    tune = ROOT / "data/development/1-1" / slug / "tune"
    best_name = None
    best_miou = float("-inf")
    for path in tune.glob("*_result.json"):
        entry = json.loads(path.read_text())
        miou = entry.get("mIoU")
        if miou is None:
            continue
        if float(miou) > best_miou:
            best_miou = float(miou)
            best_name = entry.get("name") or path.name[: -len("_result.json")]
    if not best_name:
        raise SystemExit(f"no_best_arm:{slug}")
    final_csv = tune / best_name / "final.csv"
    if not final_csv.is_file():
        raise SystemExit(f"missing_final:{final_csv}")
    ref = f"data/development/1-1/{slug}/tune/{best_name}"
    return final_csv, ref


def refresh_failures() -> Path:
    sys.path.insert(0, str(ROOT / "agents"))
    from prior_agent.failures import write_failures_page

    # Prefer the higher of opus vs gpt best at refresh time (after opus).
    candidates = []
    for slug in ("opus", "gpt-5.6-sol", "gemini-3.5-flash"):
        tune = ROOT / "data/development/1-1" / slug / "tune"
        if not tune.is_dir():
            continue
        try:
            final_csv, ref = best_arm_final(slug)
            miou = json.loads((tune / f"{Path(ref).name}_result.json").read_text())[
                "mIoU"
            ]
            candidates.append((float(miou), final_csv, ref))
        except SystemExit:
            continue
    if not candidates:
        raise SystemExit("no_arm_for_failures")
    candidates.sort(reverse=True)
    _, final_csv, ref = candidates[0]
    print(f"refresh failures from {ref}", flush=True)
    return write_failures_page(
        ROOT,
        scan_path=ROOT / "data/scans/1-1.txt",
        final_csv=final_csv,
        arm_ref=ref,
    )


def start_watchdog(model_id: str, max_full_runs: int) -> int:
    env = os.environ.copy()
    env["PRIOR_MODEL_ID"] = model_id
    env["PRIOR_TARGET"] = "0.95"
    env["PRIOR_MAX_FULL_RUNS"] = str(max_full_runs)
    env["PRIOR_TUNNEL_ID"] = "1-1"
    env["PYTHONPATH"] = os.pathsep.join(
        [str(ROOT / "agents"), str(ROOT / "src"), env.get("PYTHONPATH", "")]
    )
    tune = ROOT / "data/development/1-1" / model_id / "tune"
    tune.mkdir(parents=True, exist_ok=True)
    (tune / "episode_summary.json").unlink(missing_ok=True)
    out = tune / "watchdog.out"
    python = ROOT / "venv/bin/python"
    proc = subprocess.Popen(
        [str(python), "-u", "-m", "prior_agent.watchdog"],
        cwd=str(ROOT),
        env=env,
        stdout=out.open("a"),
        stderr=subprocess.STDOUT,
        start_new_session=True,
    )
    print(f"started {model_id} watchdog pid={proc.pid}", flush=True)
    return proc.pid


def reflect() -> Path:
    sys.path.insert(0, str(ROOT / "agents"))
    from prior_agent.client import OpusClient
    from prior_agent.experience import load_all_experience_pages
    from prior_agent.loop import api_model_for

    experience = load_all_experience_pages(ROOT)
    prompt = (
        "You are reflecting on the staggered 1-1 tune after Opus and GPT episodes.\n"
        "Read the loaded experience. Name exactly one next legal treatment that is "
        "not a falsified repeat on the current best pack, or say the search should stop.\n"
        "Reply with these labels only, each on its own line:\n"
        "Model: <opus|gpt-5.6-sol>\n"
        "Decision: continue|stop\n"
        "Treatment: <legal key and setting, or none>\n"
        "Why: <one short sentence>\n"
        "Falsifier: <one short sentence>\n\n"
        "Loaded experience:\n"
        f"{experience}\n"
    )
    sections = [
        "# Staggered tune experience (reflection)",
        "",
        "Status: post-episode reflection. No pipeline was run for this page.",
        "Existing grok and Gemini pages were not modified.",
        "",
    ]
    for model_id in ("opus", "gpt-5.6-sol"):
        client = OpusClient(ROOT, model=api_model_for(ROOT, model_id))
        raw = client.complete(
            [
                {
                    "role": "user",
                    "content": prompt.replace(
                        "Model: <opus|gpt-5.6-sol>",
                        f"Model: {model_id} (fill Decision/Treatment/Why/Falsifier; keep Model as {model_id})",
                    ),
                }
            ]
        )
        sections.append(f"## {model_id}")
        sections.append("")
        sections.append(raw.strip())
        sections.append("")
    from prior_agent.experience import experience_archive_path

    out = experience_archive_path(ROOT, "reflection")
    out.write_text("\n".join(sections).rstrip() + "\n")
    print(f"wrote {out}", flush=True)
    return out


def main() -> int:
    opus_summary = ROOT / "data/development/1-1/opus/tune/episode_summary.json"
    gpt_summary = ROOT / "data/development/1-1/gpt-5.6-sol/tune/episode_summary.json"
    wait_for(opus_summary, "opus", "model-id opus")
    refresh_failures()
    start_watchdog("gpt-5.6-sol", 49)
    wait_for(gpt_summary, "gpt", "model-id gpt-5.6-sol")
    reflect()
    print("CHAIN_DONE", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
