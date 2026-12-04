# RSI4Tun instructions

How to build, run, and operate this workspace.

## Quick start

```bash
PYTHONPATH=agents venv/bin/python -m unittest discover -s tests -v
```

Real SAM4Tun stages:

```bash
export RSI4TUN_OUT_ROOT="$PWD/data/development/sample"
export RSI4TUN_INPUT_TXT="$PWD/data/scans/sample.txt"
export RSI4TUN_PARAMS_DIR="$PWD/configs/families/sample"
export RSI4TUN_TUNNEL_META="$PWD/configs/meta/tunnel_meta.json"
export RSI4TUN_SUBSET="sample"
./venv/bin/python sam4tun/run_stages.py baseline --case sample --out-root "$RSI4TUN_OUT_ROOT" --input "$RSI4TUN_INPUT_TXT"
```

Owned Python under `agents/` and `tests/` stays free of comments and docstrings. `dikw/information/` is reserved for prior information. `dikw/knowledge/` is reserved for domain expertise. Directory location alone does not accept a claim.

## Architecture

The operating unit is a family GT tune episode.

A family pack under `configs/families/` sets the knobs. [`dikw/wisdom/best.md`](dikw/wisdom/best.md) names the parent, floor, and gain path for that family. The prior agent runs a GT plan: one residual knob per try, stages 1–6 under `data/development/<scan>/<model>/tune`, keep only a strict mIoU rise, stop at the family target or no-rise budget, then `close_plan`. Scores land in `dikw/data/<scan>_gt_tune.md`.

```mermaid
flowchart LR
  pack["Family pack"] --> plan["GT plan"]
  best["best.md"] --> plan
  plan --> arms["data/development tune arms"]
  arms --> scores["dikw/data scan_gt_tune.md"]
  plan --> close["close_plan"]
  close --> best
```

### The complete pipeline is the experimental unit

Every decision-relevant run executes:

**Unfolding → denoising → enhancement → joint and K-centre localisation → prompt generation → SAM segmentation → semantic assignment → 3D reprojection.**

Artefacts from intermediate stages locate discrepancies. Final labels on the original point identities determine the development mIoU target. A failed stage produces a failed run. It cannot enter a kept mean-IoU comparison.

### Families and scans

| Family | Scan | Pack | Experience |
| --- | --- | --- | --- |
| staggered | 1-1 | `configs/families/staggered` | `dikw/wisdom/staggered_tune_experience.md` |
| complex | 5-1 | `configs/families/complex` | `dikw/wisdom/complex_tune_experience.md` |
| continuous | 3-1 | `configs/families/continuous` | `dikw/wisdom/continuous_tune_experience.md` |

Open the matching section of `best.md` before a run. Stop when that section's case does not match the family, or when that section has no best. Do not open a score below the floor to choose the next try.

### Components that exist

| Location | Responsibility |
| --- | --- |
| `sam4tun/` | Case-specific stages 1–6 and shared Segment Anything weights |
| `agents/prior_agent/` | Family GT plan (`gt_push`), stage runner, `close_plan`, plan rules |
| `configs/families/` | Parameter packs per family |

### DIKW roles

| Level | Path | Role |
| --- | --- | --- |
| Data | `dikw/data/` | GT tune score tables (`*_gt_tune.md`) |
| Information | `dikw/information/` | Reserved for prior information |
| Knowledge | `dikw/knowledge/` | Reserved for domain expertise |
| Wisdom | `dikw/wisdom/` | Family experience, best, episode archives |

Shelf rebuild writes only `dikw/data/*_gt_tune.md`.

### Keep rule

A kept GT arm raises mean IoU strictly above its parent on that scan. Pain is a tuning decision not to repeat. An improvement plan pushes to the family target. Every strict rise becomes the new parent and resets the family no-rise budget (staggered 10; complex and continuous 40). The plan stops only at the target or after that many consecutive no-rise tries from the current parent. When that plan ends, run `python -m prior_agent.close_plan --family <family>`: save a kept experience if there is a rise; run `write_best` (gain and pain into `best.md`); run `delete_search_leftovers` (remove stage trees not named by experience, gain, or pain); merge `tune_conflicts.md` (historic tuning / pipeline / strategy disagreements); merge `architecture_audit.md` (historic architecture fixes; `close_plan` auto-repairs findings that have a repair, then re-scans; remaining open findings must be fixed at once, then re-run `close_plan`). Close actions live in `prior_agent.close_plan`.

## Workspace map

| Location | Contents |
| --- | --- |
| `agents/prior_agent/` | GT plan CLI: `python -m prior_agent --family continuous|complex --fresh` |
| `configs/` | Family packs, protocol, verification digests, tunnel meta |
| `sam4tun/` | Case-specific stages 1–6, shared Segment Anything weights |
| `venv/` | Local Python environment with CUDA torch |
| `data/scans/` | Six-column labelled scans |
| `data/development/` | Development GT tune outputs |
| `dikw/data/` | GT tune score tables |
| `dikw/information/` | Reserved for prior information |
| `dikw/knowledge/` | Reserved for domain expertise |
| `dikw/wisdom/` | Family experience, best, episode archives |
| `tests/` | Unit tests for pipeline helpers and prior agent |
| `environment.lock.json` | Digests and substrate pins for the local environment |

## Local environment

### Data layout

Scans live under `data/scans/` with six fields: coordinates, intensity, semantic label, and ring index. Stage scripts read only the columns they need (`usecols`). Tunnel blueprints live under `configs/meta/`. Development GT tune outputs go under `data/development/`.

`tunnel_meta.json` holds design-blueprint fields: inner diameter, ring length, ring count, orientation, segment count, and K layout. It is keyed by subset id. Stage 1 loads these through the case `helpers/design_blueprint.py` and uses them for diameter, slicing ring count, ring-length checks, drive orientation, and case matching.

### Runtime pins

`venv/bin/python` resolves `segment_anything` under `sam4tun/segment-anything/`. Machine-readable digests live in `environment.lock.json`. The host may still supply `~/.pyenv` libraries via `RUNPATH`; those pins are recorded in the lock file.
