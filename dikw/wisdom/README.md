# Wisdom

Family priors for the GT tune loop. One experience file per family. Open [`best.md`](best.md) before a run.

## What belongs here

- Distilled family experience: Mechanism, Observable signature, Intervention, Applicability, Predicted response, Falsifier.
- Pre-run record: floor, best, gain path, pain.
- Per-model episode archives under [`experience/`](experience/).

## What does not belong here

- Trial score tables. Those stay under `dikw/data/`.
- Hand-picked weights described as learned.

## Current prior

One experience file per family. A run loads the experience for that family.

- Staggered: [`staggered_tune_experience.md`](staggered_tune_experience.md)
- Complex: [`complex_tune_experience.md`](complex_tune_experience.md)
- Continuous: [`continuous_tune_experience.md`](continuous_tune_experience.md)
- Pre-run record: [`best.md`](best.md)
- Per-model archives: [`../knowledge/experience/`](../knowledge/experience/)

A prior-agent episode loads the experience file for its family, writes arms under `data/development/<tunnel>/<model>/tune`, and rewrites that model's archive under `dikw/knowledge/experience/`. Keep decisions use labelled mean IoU only.
