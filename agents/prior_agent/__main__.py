from __future__ import annotations

import argparse
import json
from pathlib import Path

from prior_agent.client import OpusClient, env_with_file
from prior_agent.experience import render_experience_page
from prior_agent.loop import attach_arm_quality, load_completed, run_episode
from prior_agent.runner import model_slug


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="prior_agent")
    parser.add_argument("--root", type=Path, default=Path.cwd())
    parser.add_argument("--tunnel-id", default="1-1")
    parser.add_argument("--target", type=float, default=0.9)
    parser.add_argument("--max-full-runs", type=int, default=12)
    parser.add_argument("--model-id", default=None)
    parser.add_argument(
        "--write-wisdom",
        action="store_true",
        help="Write the model experience page from existing arms and exit.",
    )
    args = parser.parse_args(argv)
    root = args.root.resolve()
    model_id = args.model_id
    if model_id is None:
        env = env_with_file(root)
        model_id = env.get("LLM_MODEL_OPUS", "opus")

    if args.write_wisdom:
        tune_root = root / "data/development" / args.tunnel_id / model_slug(model_id) / "tune"
        history = load_completed(tune_root)
        if args.tunnel_id == "1-1":
            history = [
                attach_arm_quality(root, tune_root, entry) for entry in history
            ]
        client = OpusClient(root)
        path = render_experience_page(
            root,
            model_id,
            args.tunnel_id,
            history,
            chat=client.complete,
        )
        print(json.dumps({"experience": str(path), "arms": len(history)}), flush=True)
        return 0

    summary = run_episode(
        root,
        tunnel_id=args.tunnel_id,
        target=args.target,
        max_full_runs=args.max_full_runs,
        model_id=model_id,
    )
    print(
        json.dumps(
            {
                "reached_target": summary["reached_target"],
                "best": summary["best"],
                "full_runs": summary["full_runs"],
                "arms": len(summary["history"]),
                "model_id": summary["model_id"],
                "tune_root": summary["tune_root"],
                "wisdom_path": summary.get("wisdom_path"),
                "proxy_written": summary.get("proxy_written"),
            }
        ),
        flush=True,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
