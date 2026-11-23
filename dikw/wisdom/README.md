# Wisdom

A wisdom item is a tune experience plus a fitted quality formula.

The experience page names each kept mechanism, states Mechanism, Observable signature, Intervention, Applicability, Predicted response, and Falsifier. The formula holds the coefficients. A paragraph does not stand in for the weights.

Promote an item only when evidence and executable support justify it. Directory location alone does not accept a principle. An item stays out of `configs/protocol.json` `accepted_wisdom` until a later grouped release.

## What belongs here

- An experience page whose signatures come from GT-free cloud measurements.
- A fitted quality formula with centres, scales, weights, and intercept.
- A stated scope: which family, which scan, which fit rows.

## What does not belong here

- Trial narratives and score tables. Those stay under `dikw/data/`.
- Working notes and open explanations. Those stay under `dikw/information/research_notes/`.
- Hand-picked weights described as learned.
- A released gate. A prior with receipt `development_fit_pending` is not a released proxy.

## Standing principles

_None accepted yet._

## Current prior

Scan `data/scans/1-1.txt`.

- Grok experience: [`staggered_tune_experience_grok.md`](staggered_tune_experience_grok.md)
- Opus experience: [`staggered_tune_experience_opus.md`](staggered_tune_experience_opus.md)
- Quality proxy (GT-free cloud features): [`staggered_quality_proxy.json`](staggered_quality_proxy.json)

A prior-agent episode loads every `staggered_tune_experience_<model>.md`, writes arms under `data/development/<tunnel>/<model>/tune`, rewrites that model's experience page, and refits the quality proxy when those arms add a fit row. The archived 1-1 arms live in `data/development/1-1/grok/tune` and `data/development/1-1/opus/tune`. The quality proxy stays `development_fit_pending`. It is not a released proxy. It is not accepted wisdom.
