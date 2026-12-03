# Executable evidence contract

Status: measurement rules named by the quality-proxy digest. The operating loop is the prior-agent family GT tune. Thresholds and example values are not calibrated research results.

## Role

Proxy records under `dikw/wisdom/` store an `evidence_contract_digest`. That digest names the measurement rules in this file. Cloud features and safeguards used by `src/rsi4tun/quality_proxy.py` must stay consistent with the digest that sealed the fit.

## Required artefacts for a complete run

| Artefact | Minimum representation | What it preserves |
| --- | --- | --- |
| Depth map | Depth values, validity mask, expected-support mask, physical grid scale, angular periodicity | Sampled surface and missing-data structure |
| Independent boundary evidence | Edge locations extracted independently of the proposed boundary detector, with method identity | Available geometric support for a boundary |
| Detected boundaries | Locations per ring, coordinate convention, detector revision | The proposed partition geometry |
| K-centre result | Coordinates, ring association, registration and semantic identity status | Estimated K placement and consistency |
| Prompts and SAM masks | Prompt coordinates/types, mask identities, confidence where available | The actual input and output of SAM |
| Final 3D output | Original point identities and predicted class identities | The complete decoded segmentation |

Export all stages. Keep the raw representation so a later measurement can be computed without inventing an earlier observation.

## Comparability

Before a quality-relevant measurement, check design family and layout, units and scale, coordinate/unwrap conventions, expected support, and registration requirements. A complex lining layout must not be judged against the expected segment count or K arrangement of a simple layout.

## Cloud features used by the staggered proxy

Measure from `final.csv` on a complete run: intensity floor, lining fraction, low-intensity fraction, proud fraction, surface support, joint agreement, and ring coverage minimum. Safeguards among those features gate deployment-style retention when a proxy score is used without GT.

In development GT episodes, selection uses mean IoU on the declared class set and all eligible original points. Do not improve evaluation by dropping unassigned or difficult points, or by choosing a label permutation after seeing GT.

## Proxy fit discipline

Weights must not be hand-selected and described as learned. A fit stays `development_fit_pending` until a later grouped release. Never fit a new feature or its threshold to the observed diagnostic outcome and present the resulting match as a preregistered prediction.

Explain representation, assumptions, and conclusions in `dikw/wisdom/`, not in code comments.
