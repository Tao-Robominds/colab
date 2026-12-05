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
- Proxy refine record: [`proxy_best.md`](proxy_best.md)
- Proxy experience: [`proxy_staggered_tune_experience.md`](proxy_staggered_tune_experience.md), [`proxy_continuous_tune_experience.md`](proxy_continuous_tune_experience.md), [`proxy_complex_tune_experience.md`](proxy_complex_tune_experience.md)
- Per-model archives: [`../knowledge/experience/`](../knowledge/experience/)

A prior-agent episode loads the experience file for its family, writes arms under `data/development/<tunnel>/<model>/tune`, and rewrites that model's archive under `dikw/knowledge/experience/`. Keep decisions use labelled mean IoU only.

A refinement episode loads the GT family section of `best.md`, that family's `*_tune_experience.md`, the matching `proxy_best.md` section, and `proxy_<family>_tune_experience.md`. Keep decisions use the compact proxy; `refinement_agent.close_plan` rewrites the proxy wisdom files.
