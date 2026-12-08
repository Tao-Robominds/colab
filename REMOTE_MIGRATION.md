# Remote migration

Rebuild the RSI4Tun environment and regenerate pipeline outputs on a remote host **without** copying regenerable run trees (`data/development`, deployment run dirs, `data/calibration`, `data/refinement`) or `venv` (~255 G). Those outputs rebuild from scans/subsets + parameter packs.

This checklist is for a Cursor session (or shell) on the remote machine.

## 0. What travels

From the laptop, sync only:

| Path | Why |
| --- | --- |
| repo code (git or rsync of the tree **excluding** regenerable run trees, `venv`, and the SAM `.pth`) | agents, sam4tun, configs, dikw (including `dikw/wisdom/proxy/` audit + `traps.md`, and mIoU `best.md` / `*_tune_experience.md`), tests |
| [`requirements.txt`](requirements.txt) | pinned pip deps |
| [`recover/`](recover/) | tip / gain / calibration / **proxy-kept** refinement parameter kit (~4 M after close) |
| [`data/scans/`](data/scans/) + [`data/deployment/subsets/`](data/deployment/subsets/) | raw point clouds — **prefer one `tar.zst` (~0.5 G)** over raw rsync (~2.4 G ASCII) |
| `.env` (manual copy; not in git) | LLM keys if you will run agents |

Do **not** rsync `sam_vit_h_4b8939.pth` (~2.4 G). Download it on the remote (section 1.1).

Do **not** rsync regenerable deployment run dirs (`data/deployment/1-2/`, `3-2/`, …) or `*_stages.log` / `deployment_best.md`.

### Pack + send point clouds (recommended)

ASCII `.txt` clouds compress ~5× with zstd; one archive also avoids per-file SSH overhead.

On the laptop:

```bash
# ~2–3 s locally → ~484 M archive covering subsets + scans
tar -C /path/to/RSI4Tun -I 'zstd -3 -T0' -cf /tmp/pointclouds.tar.zst \
  data/deployment/subsets data/scans

rsync -aHAX --info=progress2 \
  /tmp/pointclouds.tar.zst \
  drtao@172.16.100.2:/mnt/data2/drtao/
```

On the remote:

```bash
cd /mnt/data2/drtao/RSI4Tun
tar -I zstd -xf /mnt/data2/drtao/pointclouds.tar.zst
test -f data/deployment/subsets/3-2.txt
test -f data/scans/3-1.txt
```

### Code + recover sync (exclude raw clouds; send archive separately)

```bash
rsync -aHAX --info=progress2 \
  --exclude 'venv/' \
  --exclude 'data/development/' \
  --exclude 'data/deployment/' \
  --exclude 'data/scans/' \
  --exclude 'data/calibration/' \
  --exclude 'data/refinement/' \
  --exclude 'sam4tun/segment-anything/sam_vit_h_4b8939.pth' \
  --exclude '.git/' \
  /path/to/RSI4Tun/ \
  drtao@172.16.100.2:/mnt/data2/drtao/RSI4Tun/
```

Or: `git push` / `git pull` for code + `recover/` + `requirements.txt`, then unpack the pointcloud archive as above.

## 1. Preconditions

On the remote, from the repo root:

```bash
cd /mnt/data2/drtao/RSI4Tun   # or your checkout
python3.12 --version         # need 3.12
test -d data/scans
test -d data/deployment/subsets
test -f data/deployment/subsets/3-2.txt   # one non-donor check
test -f recover/manifest.json
test -f requirements.txt
# .env is optional for pure pipeline replay; required for LLM agents
```

Do **not** expect these to exist yet: `data/development`, deployment run dirs under `data/deployment/<id>/`, `data/calibration/runs`, `data/refinement`, or the SAM `.pth`.

### 1.1 Download SAM weights on the remote

Official ViT-H checkpoint from Meta (same file the pipeline expects at `sam4tun/segment-anything/sam_vit_h_4b8939.pth`):

```bash
cd /mnt/data2/drtao/RSI4Tun   # or your checkout
mkdir -p sam4tun/segment-anything
curl -L --fail --retry 3 -o sam4tun/segment-anything/sam_vit_h_4b8939.pth \
  https://dl.fbaipublicfiles.com/segment_anything/sam_vit_h_4b8939.pth
# expect ~2564550879 bytes
stat -c '%s' sam4tun/segment-anything/sam_vit_h_4b8939.pth
```

Resume-friendly alternative:

```bash
wget -c -O sam4tun/segment-anything/sam_vit_h_4b8939.pth \
  https://dl.fbaipublicfiles.com/segment_anything/sam_vit_h_4b8939.pth
```

## 2. Venv

Create a **fresh** venv on the remote (do not copy `venv/` from the laptop; its scripts can retain another machine’s shebang):

```bash
python3.12 -m venv venv
./venv/bin/python -m pip install -U pip
./venv/bin/python -m pip install -r requirements.txt
./venv/bin/python -m pip install -e sam4tun/segment-anything
```

Import check:

```bash
./venv/bin/python -c "import torch; import segment_anything; print(torch.__version__, segment_anything.__file__)"
```

GPU note: the freeze pins CUDA torch wheels. If the remote CUDA stack differs, replace the torch lines in `requirements.txt` before install.

## 3. What `recover/` is

See [`recover/manifest.json`](recover/manifest.json).

| Path | Use |
| --- | --- |
| `recover/deployment/<family>/<arm>/` | Family tip packs (same three as `PACK_REL` / donors). Point `RSI4TUN_PARAMS_DIR` here for a donor or deployment apply. |
| `recover/development/<family>/<arm>/` | Kept GT gain-chain packs plus tip (from `dikw/wisdom/best.md` Gain + tip arm). |
| `recover/calibration/<family>.jsonl` | Useful spread: `status=ok` rows for `anchor` / `sobol` / `explore` with `theta` + `mIoU`. |
| `recover/refinement/<subset>.json` | **Proxy-kept** progressive arms only (`overrides`, `proxy`, `parent`) plus `recover/refinement/<subset>/params/<arm>/`. Unkept stage trees are pruned by `refinement_agent.close_plan` and are not in recover. |
| [`dikw/wisdom/proxy/traps.md`](dikw/wisdom/proxy/traps.md) + audit under [`dikw/wisdom/proxy/`](dikw/wisdom/proxy/) | Propose loads only `traps.md` (proxy rose, mIoU did not). Audit ledgers stay under `proxy/` and are not advice. Travels with repo `dikw/`; not under `recover/`. |

Donor tips (target mIoU):

| subset | family | mIoU |
| --- | --- | ---: |
| 1-1 | staggered | 0.922 |
| 3-1 | continuous | 0.902 |
| 5-1 | complex | 0.869 |

## 4. Regenerate (order)

Work from the repo root. Case helpers need `PYTHONPATH` into the case dir and segment-anything (see [`sam4tun/README.md`](sam4tun/README.md)).

### 4.1 Donor development tip (example: continuous 3-1)

`sam4tun/run_stages.py` takes the tunnel id as the first positional argument:

```bash
export RSI4TUN_OUT_ROOT="$PWD/data/development/3-1/recover_tip"
export RSI4TUN_INPUT_TXT="$PWD/data/scans/3-1.txt"
export RSI4TUN_PARAMS_DIR="$PWD/recover/deployment/continuous/replay_proud_r010_6mm_on_replay_proud_r010_4mm_on_replay_crop_taper_800_on_replay_k_height_860_on_replay_k_height_840_on_replay_template_scale_1p02_on_best"
export RSI4TUN_TUNNEL_META="$PWD/configs/meta/tunnel_meta.json"
export RSI4TUN_SUBSET="3-1"
mkdir -p "$RSI4TUN_OUT_ROOT"
./venv/bin/python sam4tun/run_stages.py 3-1 --case continuous \
  --out-root "$RSI4TUN_OUT_ROOT" --input "$RSI4TUN_INPUT_TXT"
```

Repeat for staggered (`1-1`, `recover/deployment/staggered/...`) and complex (`5-1`, `recover/deployment/complex/...`).

### 4.2 Deployment baselines (non-donors)

After tips exist, either:

- Point [`agents/prior_agent/deployment_best.py`](agents/prior_agent/deployment_best.py) `PACK_REL` at the matching `recover/deployment/<family>/<arm>` dirs, **or**
- Symlink those recover tip dirs into the paths `PACK_REL` already names under `data/development/.../tune/params/`.

Then:

```bash
PYTHONPATH=agents ./venv/bin/python -u -m prior_agent.deployment_best --force \
  --subset 3-2 --subset 3-3 --subset 3-4 --subset 3-5 --subset 3-6 \
  --subset 3-7 --subset 3-8 --subset 3-9 --subset 3-10
# likewise for staggered 1-2..2-5 and complex 4-*/5-* as needed
```

Scoreboard: `data/deployment/deployment_best.md`. Stored rows for families you do not rerun are preserved.

### 4.3 Calibration spread

Each line in `recover/calibration/<family>.jsonl` is a `theta` dict. Apply those keys onto `configs/families/<family>/` (or the family tip pack) as the calibration campaign does, run stages, and write under `data/calibration/<family>/runs/<arm>/`. Prefer replaying through `agents/calibration_agent` if you restore `trials.jsonl` from the recover jsonl; otherwise a small script that writes a pack from `theta` and calls `sam4tun/run_stages.py` is enough.

### 4.4 Refinement kept traces

After a local `PYTHONPATH=agents ./venv/bin/python -m refinement_agent.close_plan`, re-export `recover/` so only proxy-kept chains remain. On the remote, for each `recover/refinement/<subset>.json`, walk `kept` in order. For each arm, set `RSI4TUN_PARAMS_DIR` to `recover/refinement/<subset>/params/<arm>` (when present) and regenerate into `data/refinement/opus/<subset>/<arm>/`. Parent order in the JSON is the progressive chain.

Proxy traps (`dikw/wisdom/proxy/traps.md`) and the proxy audit directory must already be present from the code sync. A proxy rise is not a ground-truth mIoU rise; replace a deployment score only when stage-6 mIoU is strictly higher (see `proxy_rise_not_miou_rise` in [`tune_conflicts.md`](tune_conflicts.md)). Do not leave leftover `dikw/wisdom/proxy_*.md` at the wisdom root.

## 5. Success checks

- Donor tip `evaluation/performance.md` mean IoU matches [`dikw/wisdom/best.md`](dikw/wisdom/best.md): staggered **0.922**, complex **0.869**, continuous **0.902** (within pipeline noise ~0.001).
- Each regenerated out root has `evaluation/performance.md`.
- `recover/manifest.json` still lists the packs you used (`kind` ∈ development / deployment / calibration / refinement).

## 6. Re-export on the laptop

After local tips, calibration, or refinement close:

```bash
PYTHONPATH=agents ./venv/bin/python -m refinement_agent.close_plan   # when refinement changed
PYTHONPATH=agents ./venv/bin/python -m prior_agent.export_recover
```

Commit `recover/` + `dikw/wisdom/` (including `proxy/traps.md` and proxy audit) + `requirements.txt` + this file, then sync the small set again. On the remote, delete any leftover `dikw/wisdom/proxy_*.md` at the wisdom root.
