# 1-1 GT tune measurements

Best mean IoU so far: **0.922** on `gemini-3.5-flash/replay_angle_7p55_on_best_dark_m1380`.

Scan `data/scans/1-1.txt`. Family `staggered`.
Each row is one scored arm from `data/development/1-1/<model>/tune/*_result.json`.

| model | arm | mIoU | Background | K-block | B1-block | A1-block | A2-block | A3-block | B2-block | spill | kept |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| gemini-3.5-flash | `replay_angle_7p55_on_best_dark_m1380` | 0.922 | 0.918 | 0.898 | 0.938 | 0.945 | 0.891 | 0.922 | 0.939 | 18263 | False |
| gemini-3.5-flash | `replay_dark_m1380_on_sol_pack_mask270_279` | 0.922 | 0.918 | 0.898 | 0.938 | 0.945 | 0.891 | 0.922 | 0.939 | 18263 | True |
| gemini-3.5-flash | `full_sol_pack_mask270_279` | 0.921 | 0.917 | 0.898 | 0.938 | 0.943 | 0.887 | 0.923 | 0.939 | 19725 | True |
| opus | `baseline_1_1_default` | 0.784 | 0.808 | 0.717 | 0.867 | 0.786 | 0.618 | 0.822 | 0.872 | 90957 | True |
