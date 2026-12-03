# Complex tune experience

Status: distilled experience for family complex. Scan `data/scans/5-1.txt`.
Labelled baseline mean IoU: **0.818** at `data/development/5-1/baseline`.
Stored best mean IoU: **0.869** at `data/development/5-1/grok/tune/replay_proud_r010_6mm_on_parent_band_3p72_3p85`.

Proxy formula: [`complex_miou_proxy.md`](complex_miou_proxy.md).
Clusters: 2 kept ground-truth rises.

## parent_band_3p72_3p85

Models: grok.

Observable signature: Not recorded on this arm.

Cloud features: Not recorded on this arm.

Intervention: overrides `{"parameters_denoising.json": {"mask_r_high": 3.85, "mask_r_low": 3.72}}`.

Applicability: Kept arm on this scan. Ground-truth selection uses mean IoU.

Predicted response: Seeded from a deployment arm that beat the labelled baseline under post-hoc GT. Denoise band 3.72-3.85 is the only change from the complex pack.

Falsifier: Mean IoU does not rise above the labelled baseline 0.818.

Mean IoU: **0.838**.

Class IoUs: {"Background": 0.798, "K-block": 0.732, "B1-block": 0.872, "A1-block": 0.868, "A2-block": 0.877, "A3-block": 0.87, "A4-block": 0.851, "B2-block": 0.838}.

## replay_proud_r010_6mm_on_parent_band_3p72_3p85

Models: grok.

Observable signature: Not recorded on this arm.

Cloud features: Not recorded on this arm.

Intervention: overrides `{"parameters_sam.json": {"proud_radius_m": 0.1, "proud_residual_mm": 6.0}}`.

Applicability: Kept arm on this scan. Ground-truth selection uses mean IoU.

Predicted response: Proud cut alone on the kept denoise band.

Falsifier: Mean IoU does not rise above the parent 0.838.

Mean IoU: **0.869**.

Class IoUs: {"Background": 0.866, "K-block": 0.769, "B1-block": 0.894, "A1-block": 0.889, "A2-block": 0.903, "A3-block": 0.895, "A4-block": 0.875, "B2-block": 0.858}.

## Pain: flat and failing tries on the kept pack

Mechanism: Later knobs on the kept proud pack did not raise mean IoU. Angle, ring-4 shift, mirror, proud residual 5 mm, and proud radius 0.08 stayed at 0.869. They are not a further rise. Dark cut `-1300` fell to 0.847. Inner edge 3.74 fell to 0.756. Nearby mask edges that stayed at 0.838 did not rise.

Observable signature: Not recorded as a separate cloud diagnosis for each flat arm.

Intervention: Prefer a new signature that matches a residual error on the 0.869 cloud. Do not reopen the flat angle, ring-4, mirror, or proud-dose knobs as the next parent.

Applicability: Development ground truth on scan 5-1. Deployment scores under `data/deployment/5-1` used `staggered_quality_v2`. A score of 1.0 with `surface_support` 0.053 is not a mean IoU. The deployment kept step (mask 3.75–3.85, proxy 0.652 to 0.683) is not the ground-truth parent. The ground-truth parent is mask 3.72–3.85.

Predicted response: A later try that starts from the stored best 0.869 and matches a residual error type can rise. A replay of a flat or failing knob cannot.

Falsifier: Opening a flat 0.869 arm, a falling arm, or a staggered deployment proxy score as the parent of the next ground-truth try.
