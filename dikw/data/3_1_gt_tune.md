# 3-1 GT push measurements

Development episode with ground truth. Keep rule: mean IoU strictly above the parent. Deployment proxy shelves are separate.

Reference scores: labelled baseline **0.818**; seeded parent denoise band 3.72–3.85 **0.838**.

Best kept mean IoU so far: **0.872** on `grok/replay_template_scale_1p02_on_best`.

Scan `data/scans/3-1.txt`. Family `complex`.
Arms under `data/development/3-1/grok/tune`.

| model | arm | parent | mIoU | K | B1 | A1 | A2 | A3 | A4 | B2 | BG | spill | kept |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| grok | `replay_angle_m0p12_on_replay_template_scale_1p02_on_best` | `replay_template_scale_1p02_on_best` | 0.872 | 0.786 | 0.891 | 0.914 | 0.825 | 0.922 |  | 0.933 | 0.835 | 25680 | False |
| grok | `replay_extra_rings_2_on_replay_template_scale_1p02_on_best` | `replay_template_scale_1p02_on_best` | 0.872 | 0.786 | 0.891 | 0.914 | 0.825 | 0.922 |  | 0.933 | 0.835 | 25680 | False |
| grok | `replay_mirror_off_on_replay_template_scale_1p02_on_best` | `replay_template_scale_1p02_on_best` | 0.872 | 0.786 | 0.891 | 0.914 | 0.825 | 0.922 |  | 0.933 | 0.835 | 25680 | False |
| grok | `replay_segwidth_1180_on_replay_template_scale_1p02_on_best` | `replay_template_scale_1p02_on_best` | 0.872 | 0.779 | 0.897 | 0.913 | 0.822 | 0.921 |  | 0.932 | 0.836 | 26204 | False |
| grok | `replay_template_scale_1p02_on_best` | `replay_mirror_off_from_baseline` | 0.872 | 0.786 | 0.891 | 0.914 | 0.825 | 0.922 |  | 0.933 | 0.835 | 25680 | True |
| grok | `replay_crop_taper_600_on_best` | `replay_template_scale_1p02_on_best` | 0.871 | 0.789 | 0.885 | 0.913 | 0.825 | 0.923 |  | 0.933 | 0.832 | 25467 | False |
| grok | `replay_segwidth_1150_on_replay_template_scale_1p02_on_best` | `replay_template_scale_1p02_on_best` | 0.870 | 0.779 | 0.896 | 0.911 | 0.819 | 0.919 |  | 0.931 | 0.836 | 26340 | False |
| grok | `replay_angle_p0p13_on_replay_template_scale_1p02_on_best` | `replay_template_scale_1p02_on_best` | 0.869 | 0.785 | 0.878 | 0.911 | 0.823 | 0.924 |  | 0.935 | 0.829 | 25731 | False |
| grok | `replay_angle_p0p28_on_replay_template_scale_1p02_on_best` | `replay_template_scale_1p02_on_best` | 0.869 | 0.784 | 0.878 | 0.911 | 0.823 | 0.924 |  | 0.935 | 0.829 | 25734 | False |
| grok | `replay_segwidth_1220_on_replay_template_scale_1p02_on_best` | `replay_template_scale_1p02_on_best` | 0.868 | 0.784 | 0.875 | 0.912 | 0.819 | 0.921 |  | 0.934 | 0.827 | 25519 | False |
| grok | `replay_angle_6p00_from_baseline` | `replay_mirror_off_from_baseline` | 0.861 | 0.792 | 0.836 | 0.912 | 0.834 | 0.930 |  | 0.927 | 0.794 | 23767 | False |
| grok | `replay_extra_rings_2_from_baseline` | `replay_mirror_off_from_baseline` | 0.861 | 0.792 | 0.836 | 0.912 | 0.834 | 0.930 |  | 0.927 | 0.794 | 23767 | False |
| grok | `replay_mirror_off_from_baseline` | `baseline_continuous_pack` | 0.861 | 0.792 | 0.836 | 0.912 | 0.834 | 0.930 |  | 0.927 | 0.794 | 23767 | True |
| grok | `replay_mirror_toggle_on_replay_template_scale_1p02_on_best` | `replay_template_scale_1p02_on_best` | 0.861 | 0.719 | 0.889 | 0.914 | 0.825 | 0.922 |  | 0.930 | 0.832 | 25452 | False |
| grok | `replay_angle_5p90_from_baseline` | `replay_mirror_off_from_baseline` | 0.860 | 0.791 | 0.836 | 0.912 | 0.834 | 0.930 |  | 0.927 | 0.794 | 23813 | False |
| grok | `replay_segwidth_1180_from_baseline` | `replay_mirror_off_from_baseline` | 0.859 | 0.787 | 0.839 | 0.909 | 0.831 | 0.928 |  | 0.924 | 0.792 | 24358 | False |
| grok | `replay_angle_6p25_from_baseline` | `replay_mirror_off_from_baseline` | 0.858 | 0.792 | 0.819 | 0.915 | 0.833 | 0.930 |  | 0.927 | 0.788 | 23757 | False |
| grok | `replay_segwidth_1220_from_baseline` | `replay_mirror_off_from_baseline` | 0.854 | 0.789 | 0.810 | 0.910 | 0.832 | 0.930 |  | 0.926 | 0.783 | 23531 | False |
| grok | `baseline_continuous_pack` | `` | 0.850 | 0.722 | 0.835 | 0.912 | 0.834 | 0.930 |  | 0.925 | 0.790 | None | True |
| grok | `replay_template_scale_0p98_on_best` | `replay_mirror_off_from_baseline` | 0.833 | 0.768 | 0.785 | 0.895 | 0.821 | 0.914 |  | 0.900 | 0.746 | 21513 | False |
| grok | `full_theta_low_1p20_from_baseline` | `baseline_continuous_pack` | 0.642 | 0.297 | 0.609 | 0.738 | 0.601 | 0.762 |  | 0.766 | 0.720 | 27934 | False |
| grok | `full_band_2p82_3p00_from_baseline` | `baseline_continuous_pack` | 0.239 | 0.000 | 0.212 | 0.147 | 0.149 | 0.208 |  | 0.216 | 0.743 | 26648 | False |
| grok | `full_band_2p85_2p97_from_baseline` | `baseline_continuous_pack` | 0.209 | 0.000 | 0.214 | 0.030 | 0.152 | 0.208 |  | 0.236 | 0.624 | 17408 | False |
