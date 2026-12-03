# CoLab_V2 instructions

How to build, run, and operate this workspace.

## Quick start

```bash
PYTHONPATH=src:agents venv/bin/python -m unittest discover -s tests -v
```

Real SAM4Tun stages:

```bash
export PROXY4TUN_OUT_ROOT="$PWD/data/development/sample"
export PROXY4TUN_INPUT_TXT="$PWD/data/scans/sample.txt"
export PROXY4TUN_PARAMS_DIR="$PWD/configs/families/sample"
export PROXY4TUN_TUNNEL_META="$PWD/configs/meta/tunnel_meta.json"
export PROXY4TUN_SUBSET="sample"
./venv/bin/python sam4tun/run_stages.py baseline --case sample --out-root "$PROXY4TUN_OUT_ROOT" --input "$PROXY4TUN_INPUT_TXT"
```

Owned Python under `src/` and `tests/` stays free of comments and docstrings. `dikw/information/` is reserved for prior information. `dikw/knowledge/` is reserved for domain expertise. Directory location alone does not accept a claim.

## Architecture

The operating unit is a family GT tune episode.

A family pack under `configs/families/` sets the knobs. [`dikw/wisdom/stored_best.md`](dikw/wisdom/stored_best.md) names the parent, floor, and gain path for that family. The prior agent loads the family experience page and proxy page from `dikw/wisdom/`, proposes one-knob arms, and runs stages 1–6 under `data/development/<scan>/<model>/tune`. Keep means mean IoU strictly above the parent. Scores land in `dikw/data/<scan>_gt_tune.md`. Kept mechanisms rewrite the family experience page and may refit the family proxy. Episode archives go under `dikw/wisdom/experience/`.

```mermaid
flowchart LR
  pack["Family pack"] --> episode["Prior-agent episode"]
  best["stored_best.md"] --> episode
  wisdom["Family experience and proxy"] --> episode
  episode --> arms["data/development tune arms"]
  arms --> scores["dikw/data scan_gt_tune.md"]
  arms --> wisdom
```

### The complete pipeline is the experimental unit

Every decision-relevant run executes:

**Unfolding → denoising → enhancement → joint and K-centre localisation → prompt generation → SAM segmentation → semantic assignment → 3D reprojection.**

Artefacts from intermediate stages locate discrepancies. Final labels on the original point identities determine the development mIoU target. A failed stage produces a failed run. It cannot enter a kept mean-IoU comparison.

### Families and scans

| Family | Scan | Pack | Experience | Proxy |
| --- | --- | --- | --- | --- |
| staggered | 1-1 | `configs/families/staggered` | `dikw/wisdom/staggered_tune_experience.md` | `dikw/wisdom/staggered_miou_proxy.md` |
| complex | 5-1 | `configs/families/complex` | `dikw/wisdom/complex_tune_experience.md` | `dikw/wisdom/complex_miou_proxy.md` |
| continuous | 3-1 | `configs/families/continuous` | `dikw/wisdom/continuous_tune_experience.md` | `dikw/wisdom/continuous_miou_proxy.md` |

Open the matching section of `stored_best.md` before a run. Stop when that section's case does not match the family, or when that section has no stored best. A proxy score is not the stored best. Do not open a score below the floor to choose the next try.

### Components that exist

| Location | Responsibility |
| --- | --- |
| `sam4tun/` | Case-specific stages 1–6 and shared Segment Anything weights |
| `agents/prior_agent/` | Episode loop, GT push, distill, experience pages, shelf rebuild |
| `src/rsi4tun/contracts.py` | Digests and finite-value checks |
| `src/rsi4tun/proxy.py` | Frozen ridge proxy record and predict |
| `src/rsi4tun/quality_proxy.py` | Cloud features, fit, and staggered proxy markdown I/O |
| `configs/families/` | Parameter packs per family |
| `configs/evidence_contract.md` | Measurement rules named by the proxy digest |

### DIKW roles

| Level | Path | Role |
| --- | --- | --- |
| Data | `dikw/data/` | GT tune score tables (`*_gt_tune.md`) |
| Information | `dikw/information/` | Reserved for prior information |
| Knowledge | `dikw/knowledge/` | Reserved for domain expertise |
| Wisdom | `dikw/wisdom/` | Family experience, proxy formulas, stored best, episode archives |

Shelf rebuild writes only `dikw/data/*_gt_tune.md`. Deployment arm JSON stays under `data/deployment/`. It does not write a DIKW shelf.

### Keep rule

A kept GT arm raises mean IoU strictly above its parent on that scan. Pain is a tuning decision not to repeat. An improvement plan pushes to the family target. Every strict rise becomes the new parent and resets the 10-try no-rise budget. The plan stops only at the target or after 10 consecutive no-rise tries from the current parent. When that plan ends, run `python -m prior_agent.close_plan --family <family>`: save a kept experience if there is a rise; run the cleaner (writes gain and pain into `stored_best.md` and deletes traces below the floor); merge `tune_conflicts.md` (historic tuning / pipeline / strategy / proxy disagreements); merge `architecture_audit.md` (historic architecture fixes; `close_plan` auto-repairs findings that have a repair, then re-scans; remaining open findings must be fixed at once, then re-run `close_plan`).

## Workspace map

| Location | Contents |
| --- | --- |
| `src/rsi4tun/` | `contracts.py`, `proxy.py`, `quality_proxy.py` |
| `agents/prior_agent/` | Prior-agent episode loop and helpers |
| `configs/` | Family packs, evidence contract, protocol, verification digests, tunnel meta |
| `sam4tun/` | Case-specific stages 1–6, shared Segment Anything weights |
| `venv/` | Local Python environment with CUDA torch |
| `data/scans/` | Six-column labelled scans |
| `data/development/` | Development GT tune outputs |
| `data/deployment/` | Deployment run outputs |
| `dikw/data/` | GT tune score tables |
| `dikw/information/` | Reserved for prior information |
| `dikw/knowledge/` | Reserved for domain expertise |
| `dikw/wisdom/` | Family experience, proxies, stored best, episode archives |
| `tests/` | Unit tests for pipeline helpers, proxy, and prior agent |
| `environment.lock.json` | Digests and substrate pins for the local environment |

## Local environment

### Data layout

Scans live under `data/scans/` with six fields: coordinates, intensity, semantic label, and ring index. Stage scripts read only the columns they need (`usecols`). Tunnel blueprints live under `configs/meta/`. Development and deployment run outputs go under `data/development/` and `data/deployment/`.

`tunnel_meta.json` holds design-blueprint fields: inner diameter, ring length, ring count, orientation, segment count, and K layout. It is keyed by subset id. Stage 1 loads these through the case `helpers/design_blueprint.py` and uses them for diameter, slicing ring count, ring-length checks, drive orientation, and case matching.

### Runtime pins

`venv/bin/python` resolves `segment_anything` under `sam4tun/segment-anything/`. Machine-readable digests live in `environment.lock.json`. The host may still supply `~/.pyenv` libraries via `RUNPATH`; those pins are recorded in the lock file.
