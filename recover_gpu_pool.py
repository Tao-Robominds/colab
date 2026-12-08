#!/usr/bin/env python3
"""Eight-GPU recover pool for tip regeneration from recover/ packs."""

from __future__ import annotations

import argparse
import json
import os
import queue
import shutil
import subprocess
import sys
import threading
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PYTHON = ROOT / "venv" / "bin" / "python"
LOG_DIR = ROOT / "data" / "deployment" / "logs" / "recover_pool"
SUMMARY = LOG_DIR / "summary.jsonl"

DONORS = {
    "1-1": {"family": "staggered", "mIoU": 0.922},
    "3-1": {"family": "continuous", "mIoU": 0.902},
    "5-1": {"family": "complex", "mIoU": 0.869},
}

PACK_REL = {
    "staggered": (
        "data/development/1-1/gemini-3.5-flash/tune/params/"
        "replay_angle_7p55_on_best_dark_m1380"
    ),
    "continuous": (
        "data/development/3-1/grok/tune/params/"
        "replay_proud_r010_6mm_on_replay_proud_r010_4mm_on_"
        "replay_crop_taper_800_on_replay_k_height_860_on_"
        "replay_k_height_840_on_replay_template_scale_1p02_on_best"
    ),
    "complex": (
        "data/development/5-1/grok/tune/params/"
        "replay_proud_r010_6mm_on_parent_band_3p72_3p85"
    ),
}

DEPLOY_TIP = {
    "staggered": "recover/deployment/staggered/replay_angle_7p55_on_best_dark_m1380",
    "continuous": (
        "recover/deployment/continuous/"
        "replay_proud_r010_6mm_on_replay_proud_r010_4mm_on_"
        "replay_crop_taper_800_on_replay_k_height_860_on_"
        "replay_k_height_840_on_replay_template_scale_1p02_on_best"
    ),
    "complex": "recover/deployment/complex/replay_proud_r010_6mm_on_parent_band_3p72_3p85",
}

APPLY_ORDER = (
    "3-7",
    "3-2",
    "3-3",
    "3-4",
    "3-5",
    "3-6",
    "3-8",
    "3-9",
    "3-10",
    "1-2",
    "1-3",
    "1-4",
    "1-5",
    "2-1",
    "2-2",
    "2-3",
    "2-4",
    "2-5",
    "4-1",
    "4-2",
    "4-3",
    "4-4",
    "4-5",
    "5-2",
    "5-3",
    "5-4",
    "5-5",
)

THETA_FILE = {
    "mask_r_low": "parameters_denoising.json",
    "mask_r_high": "parameters_denoising.json",
    "mask_theta_low": "parameters_denoising.json",
    "mask_theta_high": "parameters_denoising.json",
    "grad_threshold": "parameters_denoising.json",
    "angle": "parameters_sam.json",
    "dark_lining_below": "parameters_sam.json",
    "proud_radius_m": "parameters_sam.json",
    "proud_residual_mm": "parameters_sam.json",
    "template_scale": "parameters_sam.json",
    "K_height": "parameters_sam.json",
    "crop_taper_mm": "parameters_sam.json",
    "ransac_threshold": "parameters_unfolding.json",
}

PARAM_FILES = (
    "parameters_unfolding.json",
    "parameters_denoising.json",
    "parameters_enhancing.json",
    "parameters_detecting.json",
    "parameters_sam.json",
    "parameters_family.json",
)


def family_for_subset(subset_id: str) -> str:
    if subset_id.startswith(("1-", "2-")):
        return "staggered"
    if subset_id.startswith("3-"):
        return "continuous"
    if subset_id.startswith(("4-", "5-")):
        return "complex"
    raise ValueError(f"unknown_subset:{subset_id}")


def parse_miou(path: Path) -> float | None:
    if not path.is_file():
        return None
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        if "Mean IoU (mIoU):" in line:
            return float(line.split(":")[-1].strip())
    return None


def result_dir(job: dict) -> Path:
    return Path(job["out_root"]) / job["arm"]


def performance_path(job: dict) -> Path:
    return result_dir(job) / "evaluation" / "performance.md"


def is_done(job: dict) -> bool:
    return parse_miou(performance_path(job)) is not None


def load_pack(params_dir: Path) -> dict:
    pack = {}
    for fname in PARAM_FILES:
        path = params_dir / fname
        if path.is_file():
            pack[fname] = json.loads(path.read_text(encoding="utf-8"))
    return pack


def write_pack(dest: Path, pack: dict) -> Path:
    if dest.exists():
        shutil.rmtree(dest)
    dest.mkdir(parents=True, exist_ok=True)
    for fname, data in pack.items():
        (dest / fname).write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    return dest


def apply_theta(anchor: dict, theta: dict) -> dict:
    pack = json.loads(json.dumps(anchor))
    for key, value in theta.items():
        fname = THETA_FILE.get(key)
        if fname is None:
            raise KeyError(f"unknown_theta_key:{key}")
        if fname not in pack:
            raise FileNotFoundError(f"missing_param_file:{fname}")
        pack[fname][key] = float(value)
    return pack


def ensure_pack_symlinks() -> None:
    for family, rel in PACK_REL.items():
        dest = ROOT / rel
        src = ROOT / DEPLOY_TIP[family]
        if not src.is_dir():
            raise FileNotFoundError(f"recover_tip_missing:{src}")
        dest.parent.mkdir(parents=True, exist_ok=True)
        if dest.is_symlink() or dest.exists():
            if dest.is_symlink() or dest.is_file():
                dest.unlink()
            else:
                shutil.rmtree(dest)
        dest.symlink_to(src.resolve())
        print(f"LINK {dest} -> {src}", flush=True)


def free_gpu_mib() -> dict[int, int]:
    proc = subprocess.run(
        [
            "nvidia-smi",
            "--query-gpu=index,memory.free",
            "--format=csv,noheader,nounits",
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    out: dict[int, int] = {}
    for line in proc.stdout.splitlines():
        if not line.strip():
            continue
        idx, free = [part.strip() for part in line.split(",")]
        out[int(idx)] = int(free)
    return out


def select_gpus(requested: list[int], min_free_mib: int) -> list[int]:
    free = free_gpu_mib()
    chosen = [gpu for gpu in requested if free.get(gpu, 0) >= min_free_mib]
    print(
        f"GPU_FREE {free} min_free_mib={min_free_mib} chosen={chosen}",
        flush=True,
    )
    return chosen


def run_stages(job: dict, gpu: int, log_path: Path) -> int:
    out_root = Path(job["out_root"])
    dest = result_dir(job)
    out_root.mkdir(parents=True, exist_ok=True)
    if dest.exists():
        shutil.rmtree(dest)
    log_path.parent.mkdir(parents=True, exist_ok=True)
    env = os.environ.copy()
    env["CUDA_VISIBLE_DEVICES"] = str(gpu)
    env["PYTORCH_CUDA_ALLOC_CONF"] = "expandable_segments:True"
    env["RSI4TUN_OUT_ROOT"] = str(out_root)
    env["RSI4TUN_INPUT_TXT"] = str(job["input"])
    env["RSI4TUN_PARAMS_DIR"] = str(job["params"])
    env["RSI4TUN_TUNNEL_META"] = str(ROOT / "configs/meta/tunnel_meta.json")
    env["RSI4TUN_SUBSET"] = str(job["subset"])
    env["MPLBACKEND"] = "Agg"
    env["PYTHONPATH"] = os.pathsep.join(
        [
            str(ROOT / "sam4tun" / job["family"]),
            str(ROOT / "sam4tun" / "segment-anything"),
            env.get("PYTHONPATH", ""),
        ]
    )
    command = [
        str(PYTHON),
        "-u",
        str(ROOT / "sam4tun" / "run_stages.py"),
        str(job["arm"]),
        "--case",
        str(job["family"]),
        "--out-root",
        str(out_root),
        "--input",
        str(job["input"]),
    ]
    with log_path.open("wb") as log_fp:
        proc = subprocess.run(
            command,
            cwd=str(ROOT),
            env=env,
            stdout=log_fp,
            stderr=subprocess.STDOUT,
            check=False,
        )
    return int(proc.returncode)


def build_jobs(kinds: set[str]) -> list[dict]:
    jobs: list[dict] = []
    if "donor" in kinds:
        for subset, info in DONORS.items():
            family = info["family"]
            jobs.append(
                {
                    "id": f"donor:{subset}",
                    "kind": "donor",
                    "subset": subset,
                    "arm": subset,
                    "family": family,
                    "params": str(ROOT / DEPLOY_TIP[family]),
                    "input": str(ROOT / "data" / "scans" / f"{subset}.txt"),
                    "out_root": str(ROOT / "data" / "development" / subset / "recover_tip"),
                    "target_miou": info["mIoU"],
                }
            )
    if "deployment" in kinds:
        for subset in APPLY_ORDER:
            family = family_for_subset(subset)
            jobs.append(
                {
                    "id": f"deployment:{subset}",
                    "kind": "deployment",
                    "subset": subset,
                    "arm": subset,
                    "family": family,
                    "params": str(ROOT / DEPLOY_TIP[family]),
                    "input": str(
                        ROOT / "data" / "deployment" / "subsets" / f"{subset}.txt"
                    ),
                    "out_root": str(ROOT / "data" / "deployment"),
                }
            )
    if "calibration" in kinds:
        for family in ("staggered", "continuous", "complex"):
            tip = load_pack(ROOT / DEPLOY_TIP[family])
            subset = next(k for k, v in DONORS.items() if v["family"] == family)
            jsonl = ROOT / "recover" / "calibration" / f"{family}.jsonl"
            for line in jsonl.read_text(encoding="utf-8").splitlines():
                if not line.strip():
                    continue
                row = json.loads(line)
                arm = row["arm"]
                pack = apply_theta(tip, row["theta"])
                params_dir = ROOT / "data" / "calibration" / family / "params" / arm
                write_pack(params_dir, pack)
                jobs.append(
                    {
                        "id": f"calibration:{family}:{arm}",
                        "kind": "calibration",
                        "subset": subset,
                        "arm": arm,
                        "family": family,
                        "params": str(params_dir),
                        "input": str(ROOT / "data" / "scans" / f"{subset}.txt"),
                        "out_root": str(
                            ROOT / "data" / "calibration" / family / "runs"
                        ),
                        "expected_miou": row.get("mIoU"),
                    }
                )
    if "refinement" in kinds:
        ref_root = ROOT / "recover" / "refinement"
        for name in sorted(ref_root.glob("*.json")):
            payload = json.loads(name.read_text(encoding="utf-8"))
            subset = payload["subset"]
            family = payload.get("family") or family_for_subset(subset)
            for entry in payload["kept"]:
                arm = entry["arm"]
                params = ROOT / entry["params"]
                if not params.is_dir():
                    continue
                jobs.append(
                    {
                        "id": f"refinement:{subset}:{arm}",
                        "kind": "refinement",
                        "subset": subset,
                        "arm": arm,
                        "family": family,
                        "params": str(params),
                        "input": str(
                            ROOT / "data" / "deployment" / "subsets" / f"{subset}.txt"
                        ),
                        "out_root": str(
                            ROOT / "data" / "refinement" / "opus" / subset
                        ),
                    }
                )
    return jobs


def append_summary(record: dict) -> None:
    SUMMARY.parent.mkdir(parents=True, exist_ok=True)
    with SUMMARY.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(record) + "\n")


def worker(
    gpu: int,
    job_q: queue.Queue,
    results: list,
    lock: threading.Lock,
    min_free_mib: int,
) -> None:
    while True:
        free = free_gpu_mib().get(gpu, 0)
        if free < min_free_mib:
            with lock:
                print(
                    f"WAIT gpu={gpu} free_mib={free} < {min_free_mib}",
                    flush=True,
                )
            time.sleep(30)
            # Keep waiting; other occupants may leave. Still drain only when free.
            if job_q.empty():
                return
            continue
        try:
            job = job_q.get_nowait()
        except queue.Empty:
            return
        job_id = job["id"]
        log_path = LOG_DIR / f"{job_id.replace(':', '__')}.gpu{gpu}.log"
        if is_done(job):
            miou = parse_miou(performance_path(job))
            record = {
                "id": job_id,
                "gpu": gpu,
                "status": "skipped",
                "mIoU": miou,
                "out": str(result_dir(job)),
            }
            with lock:
                results.append(record)
                append_summary(record)
                print(f"SKIP gpu={gpu} {job_id} mIoU={miou}", flush=True)
            job_q.task_done()
            continue
        status = "fail"
        miou = None
        error = None
        for attempt in (1, 2):
            free = free_gpu_mib().get(gpu, 0)
            if free < min_free_mib:
                error = f"gpu_full free_mib={free}"
                with lock:
                    print(
                        f"DEFER gpu={gpu} {job_id} free_mib={free}",
                        flush=True,
                    )
                job_q.put(job)
                job_q.task_done()
                time.sleep(30)
                break
            print(f"START gpu={gpu} attempt={attempt} {job_id}", flush=True)
            started = time.time()
            try:
                rc = run_stages(job, gpu, log_path)
                miou = parse_miou(performance_path(job))
                if rc == 0 and miou is not None:
                    status = "ok"
                    error = None
                    record = {
                        "id": job_id,
                        "gpu": gpu,
                        "status": status,
                        "mIoU": miou,
                        "error": error,
                        "out": str(result_dir(job)),
                        "log": str(log_path),
                    }
                    if job.get("target_miou") is not None:
                        record["target_miou"] = job["target_miou"]
                        record["delta"] = abs(float(miou) - float(job["target_miou"]))
                    with lock:
                        results.append(record)
                        append_summary(record)
                        print(
                            f"DONE gpu={gpu} {job_id} status={status} mIoU={miou}",
                            flush=True,
                        )
                    job_q.task_done()
                    break
                error = f"rc={rc} miou={miou}"
            except Exception as exc:  # noqa: BLE001
                error = f"{type(exc).__name__}:{exc}"
            print(
                f"RETRY gpu={gpu} attempt={attempt} {job_id} error={error} "
                f"elapsed={time.time() - started:.1f}s",
                flush=True,
            )
        else:
            record = {
                "id": job_id,
                "gpu": gpu,
                "status": status,
                "mIoU": miou,
                "error": error,
                "out": str(result_dir(job)),
                "log": str(log_path),
            }
            with lock:
                results.append(record)
                append_summary(record)
                print(
                    f"DONE gpu={gpu} {job_id} status={status} mIoU={miou}",
                    flush=True,
                )
            job_q.task_done()


def run_pool(jobs: list[dict], gpus: list[int], min_free_mib: int) -> list[dict]:
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    if SUMMARY.exists():
        SUMMARY.unlink()
    job_q: queue.Queue = queue.Queue()
    for job in jobs:
        job_q.put(job)
    results: list[dict] = []
    lock = threading.Lock()
    threads = [
        threading.Thread(
            target=worker,
            args=(gpu, job_q, results, lock, min_free_mib),
            daemon=True,
        )
        for gpu in gpus
    ]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()
    return results


def write_scoreboard() -> None:
    env = os.environ.copy()
    env["PYTHONPATH"] = os.pathsep.join(
        [str(ROOT / "agents"), env.get("PYTHONPATH", "")]
    )
    command = [str(PYTHON), "-u", "-m", "prior_agent.deployment_best"]
    print("SCOREBOARD prior_agent.deployment_best", flush=True)
    subprocess.run(command, cwd=str(ROOT), env=env, check=False)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="recover_gpu_pool")
    parser.add_argument(
        "--kinds",
        default="donor,deployment,calibration,refinement",
    )
    parser.add_argument("--gpus", default="0,1,2,3,4,5,6,7")
    parser.add_argument("--min-free-mib", type=int, default=9000)
    parser.add_argument("--skip-scoreboard", action="store_true")
    parser.add_argument(
        "--require-free",
        action="store_true",
        help="Only start workers on GPUs that currently meet min-free-mib",
    )
    args = parser.parse_args(argv)
    if not PYTHON.is_file():
        raise SystemExit(f"missing_venv_python:{PYTHON}")
    requested = [int(x) for x in args.gpus.split(",") if x.strip() != ""]
    kinds = {part.strip() for part in args.kinds.split(",") if part.strip()}
    ensure_pack_symlinks()
    jobs = build_jobs(kinds)
    gpus = (
        select_gpus(requested, args.min_free_mib)
        if args.require_free
        else requested
    )
    if not gpus:
        raise SystemExit("no_gpus_with_enough_free_memory")
    print(
        f"QUEUE jobs={len(jobs)} gpus={gpus} kinds={sorted(kinds)} "
        f"min_free_mib={args.min_free_mib}",
        flush=True,
    )
    results = run_pool(jobs, gpus, args.min_free_mib)
    ok = sum(1 for row in results if row["status"] in {"ok", "skipped"})
    fail = [row for row in results if row["status"] == "fail"]
    print(f"SUMMARY ok_or_skip={ok} fail={len(fail)} total={len(results)}", flush=True)
    if "donor" in kinds:
        for subset, info in DONORS.items():
            job = {
                "out_root": str(
                    ROOT / "data" / "development" / subset / "recover_tip"
                ),
                "arm": subset,
            }
            miou = parse_miou(performance_path(job))
            delta = None if miou is None else abs(miou - info["mIoU"])
            print(
                f"DONOR {subset} mIoU={miou} target={info['mIoU']} delta={delta}",
                flush=True,
            )
            if miou is None or delta > 0.01:
                print(f"DONOR_FAIL {subset}", flush=True)
    if "deployment" in kinds and not args.skip_scoreboard:
        write_scoreboard()
    if fail:
        for row in fail:
            print(
                f"FAIL {row['id']} error={row.get('error')} log={row.get('log')}",
                flush=True,
            )
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
