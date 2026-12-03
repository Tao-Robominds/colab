# 5-1 GT push measurements

Development episode with ground truth. Keep rule: mean IoU strictly above the parent.

Reference scores: labelled baseline **0.818**; denoise band 3.72–3.85 **0.838**.
Best kept mean IoU so far: **0.869** on `grok/replay_proud_r010_6mm_on_parent_band_3p72_3p85`.

Scan `data/scans/5-1.txt`. Family `complex`.
Arms under `data/development/5-1/grok/tune`.
Experience: [`dikw/wisdom/complex_tune_experience.md`](../wisdom/complex_tune_experience.md).

| model | arm | parent | mIoU | K | B1 | A1 | A2 | A3 | A4 | B2 | BG | kept |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| grok | `replay_proud_r010_6mm_on_parent_band_3p72_3p85` | `parent_band_3p72_3p85` | 0.869 | 0.769 | 0.894 | 0.889 | 0.903 | 0.895 | 0.875 | 0.858 | 0.866 | True |
| grok | `parent_band_3p72_3p85` | `` | 0.838 | 0.732 | 0.872 | 0.868 | 0.877 | 0.870 | 0.851 | 0.838 | 0.798 | True |

Flat and failing tries on the kept pack are summarized under the pain heading in the complex experience page. They are not listed here.
