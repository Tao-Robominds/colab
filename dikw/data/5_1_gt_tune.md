# 5-1 GT tune measurements

Best mean IoU so far: **0.869** on `grok/replay_proud_r010_6mm_on_parent_band_3p72_3p85`.

Scan `data/scans/5-1.txt`. Family `complex`.
Each row is one scored arm from `data/development/5-1/<model>/tune/*_result.json` or the labelled baseline. Keep rule: mean IoU strictly above the parent.

| model | arm | mIoU | Background | K-block | B1-block | A1-block | A2-block | A3-block | A4-block | B2-block | spill | kept |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| grok | `replay_proud_r010_6mm_on_parent_band_3p72_3p85` | 0.869 | 0.866 | 0.769 | 0.894 | 0.889 | 0.903 | 0.895 | 0.875 | 0.858 | 59171 | True |
| grok | `parent_band_3p72_3p85` | 0.838 | 0.798 | 0.732 | 0.872 | 0.868 | 0.877 | 0.870 | 0.851 | 0.838 | 98149 | True |
| - | `baseline` | 0.818 | 0.797 | 0.687 | 0.855 | 0.856 | 0.864 | 0.850 | 0.828 | 0.807 |  | True |
