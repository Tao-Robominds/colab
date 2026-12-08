# Wisdom

Family priors for the GT tune loop. One experience file per family. Open [`best.md`](best.md) before a run.

## What belongs here

- Distilled family experience: Mechanism, Observable signature, Intervention, Applicability, Predicted response, Falsifier.
- Pre-run record: floor, best, gain path, pain.
- Frozen development-step snapshot under [`development/`](development/).
- mIoU-confirmed refinement rules only (stage-6 beat of the claim baseline).

## What does not belong here

- Trial score tables. Those stay under `dikw/data/`.
- Hand-picked weights described as learned.
- Proxy search experience / audit ledgers (not used in the paper).

## Current prior

One experience file per family. A run loads the experience for that family.

- Staggered: [`staggered_tune_experience.md`](staggered_tune_experience.md)
- Complex: [`complex_tune_experience.md`](complex_tune_experience.md)
- Continuous: [`continuous_tune_experience.md`](continuous_tune_experience.md)
- Pre-run record: [`best.md`](best.md)
- Development-step snapshot (init wisdom from the labelled tune): [`development/`](development/)

Live files in this directory are the latest wisdom (after transfer / later refinements). [`development/`](development/) is the frozen copy from the development step only.

A prior-agent episode loads the experience file for its family, writes arms under `data/development/<tunnel>/<model>/tune`. Keep decisions use labelled mean IoU only.
