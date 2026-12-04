# 5-1 GT push measurements

Development episode with ground truth. Keep rule: mean IoU strictly above the parent.

Reference scores: labelled baseline **0.818**; seeded parent denoise band 3.72–3.85 **0.838**.

Best kept mean IoU so far: **0.869** on `grok/replay_proud_r010_6mm_on_parent_band_3p72_3p85`.

Scan `data/scans/5-1.txt`. Family `complex`. Schema: 7-class (A4=6, B2=7).
Arms under `data/development/5-1/grok/tune`.

| model | arm | parent | mIoU | K | B1 | A1 | A2 | A3 | A4 | B2 | BG | spill | kept |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| grok | `replay_crop_taper_1100_on_replay_proud_r010_6mm_on_parent_band_3p72_3p85` | `replay_proud_r010_6mm_on_parent_band_3p72_3p85` | 0.869 | 0.769 | 0.894 | 0.889 | 0.903 | 0.895 | 0.875 | 0.858 | 0.866 | 59171 | False |
| grok | `replay_crop_taper_1200_on_replay_proud_r010_6mm_on_parent_band_3p72_3p85` | `replay_proud_r010_6mm_on_parent_band_3p72_3p85` | 0.869 | 0.769 | 0.894 | 0.889 | 0.903 | 0.895 | 0.875 | 0.858 | 0.866 | 59171 | False |
| grok | `replay_crop_taper_800_on_replay_proud_r010_6mm_on_parent_band_3p72_3p85` | `replay_proud_r010_6mm_on_parent_band_3p72_3p85` | 0.869 | 0.769 | 0.894 | 0.889 | 0.903 | 0.895 | 0.875 | 0.858 | 0.866 | 59171 | False |
| grok | `replay_crop_taper_900_on_replay_proud_r010_6mm_on_parent_band_3p72_3p85` | `replay_proud_r010_6mm_on_parent_band_3p72_3p85` | 0.869 | 0.769 | 0.894 | 0.889 | 0.903 | 0.895 | 0.875 | 0.858 | 0.866 | 59171 | False |
| grok | `replay_proud_r010_6mm_on_parent_band_3p72_3p85` | `parent_band_3p72_3p85` | 0.869 | 0.769 | 0.894 | 0.889 | 0.903 | 0.895 | 0.875 | 0.858 | 0.866 | 59171 | True |
| grok | `replay_segwidth_1700_on_replay_proud_r010_6mm_on_parent_band_3p72_3p85` | `replay_proud_r010_6mm_on_parent_band_3p72_3p85` | 0.869 | 0.769 | 0.894 | 0.889 | 0.903 | 0.895 | 0.875 | 0.858 | 0.866 | 59171 | False |
| grok | `replay_segwidth_1750_on_replay_proud_r010_6mm_on_parent_band_3p72_3p85` | `replay_proud_r010_6mm_on_parent_band_3p72_3p85` | 0.869 | 0.769 | 0.894 | 0.889 | 0.903 | 0.895 | 0.875 | 0.858 | 0.866 | 59171 | False |
| grok | `replay_segwidth_1850_on_replay_proud_r010_6mm_on_parent_band_3p72_3p85` | `replay_proud_r010_6mm_on_parent_band_3p72_3p85` | 0.869 | 0.769 | 0.894 | 0.889 | 0.903 | 0.895 | 0.875 | 0.858 | 0.866 | 59171 | False |
| grok | `replay_segwidth_1900_on_replay_proud_r010_6mm_on_parent_band_3p72_3p85` | `replay_proud_r010_6mm_on_parent_band_3p72_3p85` | 0.869 | 0.769 | 0.894 | 0.889 | 0.903 | 0.895 | 0.875 | 0.858 | 0.866 | 59171 | False |
| grok | `replay_template_scale_0p96_on_replay_proud_r010_6mm_on_parent_band_3p72_3p85` | `replay_proud_r010_6mm_on_parent_band_3p72_3p85` | 0.869 | 0.769 | 0.894 | 0.889 | 0.903 | 0.895 | 0.875 | 0.858 | 0.866 | 59171 | False |
| grok | `replay_template_scale_0p98_on_replay_proud_r010_6mm_on_parent_band_3p72_3p85` | `replay_proud_r010_6mm_on_parent_band_3p72_3p85` | 0.869 | 0.769 | 0.894 | 0.889 | 0.903 | 0.895 | 0.875 | 0.858 | 0.866 | 59171 | False |
| grok | `replay_template_scale_1p02_on_replay_proud_r010_6mm_on_parent_band_3p72_3p85` | `replay_proud_r010_6mm_on_parent_band_3p72_3p85` | 0.869 | 0.769 | 0.894 | 0.889 | 0.903 | 0.895 | 0.875 | 0.858 | 0.866 | 59171 | False |
| grok | `replay_template_scale_1p04_on_replay_proud_r010_6mm_on_parent_band_3p72_3p85` | `replay_proud_r010_6mm_on_parent_band_3p72_3p85` | 0.869 | 0.769 | 0.894 | 0.889 | 0.903 | 0.895 | 0.875 | 0.858 | 0.866 | 59171 | False |
| grok | `replay_k_height_1200_on_replay_proud_r010_6mm_on_parent_band_3p72_3p85` | `replay_proud_r010_6mm_on_parent_band_3p72_3p85` | 0.868 | 0.767 | 0.893 | 0.887 | 0.901 | 0.894 | 0.876 | 0.857 | 0.866 | 59112 | False |
| grok | `replay_k_height_1255_on_replay_proud_r010_6mm_on_parent_band_3p72_3p85` | `replay_proud_r010_6mm_on_parent_band_3p72_3p85` | 0.868 | 0.767 | 0.894 | 0.888 | 0.903 | 0.894 | 0.872 | 0.857 | 0.866 | 59228 | False |
| grok | `replay_k_height_1180_on_replay_proud_r010_6mm_on_parent_band_3p72_3p85` | `replay_proud_r010_6mm_on_parent_band_3p72_3p85` | 0.865 | 0.757 | 0.892 | 0.885 | 0.898 | 0.893 | 0.875 | 0.855 | 0.865 | 59053 | False |
| grok | `replay_k_height_1280_on_replay_proud_r010_6mm_on_parent_band_3p72_3p85` | `replay_proud_r010_6mm_on_parent_band_3p72_3p85` | 0.865 | 0.763 | 0.893 | 0.885 | 0.901 | 0.890 | 0.868 | 0.856 | 0.866 | 59275 | False |
| grok | `parent_band_3p72_3p85` | `` | 0.838 | 0.732 | 0.872 | 0.868 | 0.877 | 0.870 | 0.851 | 0.838 | 0.798 | 98149 | True |
| grok | `replay_ab_height_3800_on_replay_proud_r010_6mm_on_parent_band_3p72_3p85` | `replay_proud_r010_6mm_on_parent_band_3p72_3p85` | 0.770 | 0.418 | 0.792 | 0.774 | 0.784 | 0.837 | 0.844 | 0.844 | 0.866 | 58940 | False |
| grok | `replay_ab_height_3650_on_replay_proud_r010_6mm_on_parent_band_3p72_3p85` | `replay_proud_r010_6mm_on_parent_band_3p72_3p85` | 0.767 | 0.421 | 0.771 | 0.787 | 0.786 | 0.840 | 0.847 | 0.839 | 0.847 | 58493 | False |
| grok | `replay_ab_height_3550_on_replay_proud_r010_6mm_on_parent_band_3p72_3p85` | `replay_proud_r010_6mm_on_parent_band_3p72_3p85` | 0.650 | 0.094 | 0.596 | 0.665 | 0.653 | 0.759 | 0.803 | 0.811 | 0.818 | 57489 | False |
| grok | `replay_ab_height_3900_on_replay_proud_r010_6mm_on_parent_band_3p72_3p85` | `replay_proud_r010_6mm_on_parent_band_3p72_3p85` | 0.648 | 0.110 | 0.642 | 0.605 | 0.638 | 0.734 | 0.774 | 0.816 | 0.866 | 58825 | False |
