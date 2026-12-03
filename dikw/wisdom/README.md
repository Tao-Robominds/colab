# Wisdom

Family priors for the GT tune loop. One experience file and one proxy file per family. Open [`stored_best.md`](stored_best.md) before a run.

## What belongs here

- Distilled family experience: Mechanism, Observable signature, Intervention, Applicability, Predicted response, Falsifier.
- Fitted quality formula when a family has one (centres, scales, weights, intercept, scope).
- Pre-run record: floor, stored best, gain path, pain.
- Per-model episode archives under [`experience/`](experience/).

## What does not belong here

- Trial score tables. Those stay under `dikw/data/`.
- Hand-picked weights described as learned.
- A released gate. A prior with receipt `development_fit_pending` is not a released proxy.

## Current prior

One experience file and one proxy file per family. A run loads the pair for that family.

- Staggered: [`staggered_tune_experience.md`](staggered_tune_experience.md), [`staggered_miou_proxy.md`](staggered_miou_proxy.md)
- Complex: [`complex_tune_experience.md`](complex_tune_experience.md), [`complex_miou_proxy.md`](complex_miou_proxy.md)
- Continuous: [`continuous_tune_experience.md`](continuous_tune_experience.md), [`continuous_miou_proxy.md`](continuous_miou_proxy.md)
- Pre-run record: [`stored_best.md`](stored_best.md)
- Per-model archives: [`../knowledge/experience/`](../knowledge/experience/)

A prior-agent episode loads the experience file for its family, writes arms under `data/development/<tunnel>/<model>/tune`, rewrites that model's archive under `dikw/knowledge/experience/`, and refits the quality proxy when those arms add a fit row. The quality proxy stays `development_fit_pending`. It is not a released proxy. It is not accepted wisdom.

Deployment episodes on later scans load the pair for the named family. Complex and continuous have no fitted proxy yet. They do not open the staggered formula. They do not write wisdom. They do not refit the formula. They do not copy ground truth into DIKW.
