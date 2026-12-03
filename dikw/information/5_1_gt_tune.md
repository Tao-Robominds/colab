# What the 5-1 GT push held fixed

Measurements: [`dikw/data/5_1_gt_tune.md`](../data/5_1_gt_tune.md).

Status: open. Stages 1–6. Mean IoU selection. One knob per try.
Parent pack is the complex family with denoise 3.72–3.85, then proud 0.1 m / 6 mm.
Experience: [`dikw/wisdom/complex_tune_experience.md`](../wisdom/complex_tune_experience.md).

| model | arm | action | parent | overrides | rationale |
| --- | --- | --- | --- | --- | --- |
| grok | `replay_proud_r010_6mm_on_parent_band_3p72_3p85` | `replay` | `parent_band_3p72_3p85` | `{"parameters_sam.json": {"proud_radius_m": 0.1, "proud_residual_mm": 6.0}}` | Proud cut alone on the kept denoise band. |
| grok | `parent_band_3p72_3p85` | `seed` | `` | `{"parameters_denoising.json": {"mask_r_high": 3.85, "mask_r_low": 3.72}}` | Denoise band 3.72-3.85 is the only change from the complex pack. |

Flat and failing tries are under the pain heading in the complex experience page.
