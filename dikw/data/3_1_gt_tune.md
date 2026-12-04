# 3-1 GT push measurements

Development episode with ground truth. Keep rule: mean IoU strictly above the parent.

Reference scores: labelled baseline **0.850**; target **0.900**.

Best kept mean IoU so far: **0.880** on `grok/replay_crop_taper_800_on_replay_k_height_860_on_replay_k_height_840_on_replay_template_scale_1p02_on_best`.

Scan `data/scans/3-1.txt`. Family `continuous`. Schema: 6-class (B2=6).
Arms under `data/development/3-1/grok/tune`.

| model | arm | parent | mIoU | K | B1 | A1 | A2 | A3 | B2 | BG | spill | kept |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| grok | `replay_crop_taper_800_on_replay_crop_taper_800_on_replay_k_height_860_on_replay_k_height_840_on_replay_template_scale_1p02_on_best` | `replay_crop_taper_800_on_replay_k_height_860_on_replay_k_height_840_on_replay_template_scale_1p02_on_best` | 0.880 | 0.804 | 0.908 | 0.918 | 0.825 | 0.926 | 0.936 | 0.841 | 25696 | False |
| grok | `replay_crop_taper_800_on_replay_k_height_860_on_replay_k_height_840_on_replay_template_scale_1p02_on_best` | `replay_k_height_860_on_replay_k_height_840_on_replay_template_scale_1p02_on_best` | 0.880 | 0.804 | 0.908 | 0.918 | 0.825 | 0.926 | 0.936 | 0.841 | 25696 | True |
| grok | `replay_k_height_860_on_replay_k_height_840_on_replay_template_scale_1p02_on_best` | `replay_k_height_840_on_replay_template_scale_1p02_on_best` | 0.879 | 0.799 | 0.911 | 0.918 | 0.824 | 0.924 | 0.936 | 0.841 | 25750 | True |
| grok | `replay_crop_taper_600_on_replay_crop_taper_800_on_replay_k_height_860_on_replay_k_height_840_on_replay_template_scale_1p02_on_best` | `replay_crop_taper_800_on_replay_k_height_860_on_replay_k_height_840_on_replay_template_scale_1p02_on_best` | 0.876 | 0.799 | 0.894 | 0.919 | 0.826 | 0.923 | 0.936 | 0.835 | 25501 | False |
| grok | `replay_crop_taper_600_on_replay_k_height_860_on_replay_k_height_840_on_replay_template_scale_1p02_on_best` | `replay_k_height_860_on_replay_k_height_840_on_replay_template_scale_1p02_on_best` | 0.876 | 0.799 | 0.894 | 0.919 | 0.826 | 0.923 | 0.936 | 0.835 | 25501 | False |
| grok | `replay_k_height_840_on_replay_k_height_840_on_replay_template_scale_1p02_on_best` | `replay_k_height_840_on_replay_template_scale_1p02_on_best` | 0.874 | 0.790 | 0.895 | 0.915 | 0.824 | 0.923 | 0.934 | 0.836 | 25618 | False |
| grok | `replay_k_height_840_on_replay_k_height_860_on_replay_k_height_840_on_replay_template_scale_1p02_on_best` | `replay_k_height_860_on_replay_k_height_840_on_replay_template_scale_1p02_on_best` | 0.874 | 0.790 | 0.895 | 0.915 | 0.824 | 0.923 | 0.934 | 0.836 | 25618 | False |
| grok | `replay_k_height_840_on_replay_template_scale_1p02_on_best` | `replay_template_scale_1p02_on_best` | 0.874 | 0.790 | 0.895 | 0.915 | 0.824 | 0.923 | 0.934 | 0.836 | 25618 | True |
| grok | `replay_template_scale_1p00_on_replay_crop_taper_800_on_replay_k_height_860_on_replay_k_height_840_on_replay_template_scale_1p02_on_best` | `replay_crop_taper_800_on_replay_k_height_860_on_replay_k_height_840_on_replay_template_scale_1p02_on_best` | 0.874 | 0.796 | 0.878 | 0.922 | 0.840 | 0.935 | 0.931 | 0.813 | 23560 | False |
| grok | `replay_angle_m0p12_on_replay_template_scale_1p02_on_best` | `replay_template_scale_1p02_on_best` | 0.872 | 0.786 | 0.891 | 0.914 | 0.825 | 0.922 | 0.933 | 0.835 | 25680 | False |
| grok | `replay_crop_taper_600_on_replay_k_height_840_on_replay_template_scale_1p02_on_best` | `replay_k_height_840_on_replay_template_scale_1p02_on_best` | 0.872 | 0.791 | 0.885 | 0.916 | 0.826 | 0.923 | 0.934 | 0.832 | 25546 | False |
| grok | `replay_crop_taper_800_on_replay_k_height_840_on_replay_template_scale_1p02_on_best` | `replay_k_height_840_on_replay_template_scale_1p02_on_best` | 0.872 | 0.790 | 0.886 | 0.913 | 0.824 | 0.923 | 0.934 | 0.832 | 25946 | False |
| grok | `replay_extra_rings_2_on_replay_template_scale_1p02_on_best` | `replay_template_scale_1p02_on_best` | 0.872 | 0.786 | 0.891 | 0.914 | 0.825 | 0.922 | 0.933 | 0.835 | 25680 | False |
| grok | `replay_k_height_840_on_replay_crop_taper_800_on_replay_k_height_860_on_replay_k_height_840_on_replay_template_scale_1p02_on_best` | `replay_crop_taper_800_on_replay_k_height_860_on_replay_k_height_840_on_replay_template_scale_1p02_on_best` | 0.872 | 0.790 | 0.886 | 0.913 | 0.824 | 0.923 | 0.934 | 0.832 | 25946 | False |
| grok | `replay_mirror_off_on_replay_template_scale_1p02_on_best` | `replay_template_scale_1p02_on_best` | 0.872 | 0.786 | 0.891 | 0.914 | 0.825 | 0.922 | 0.933 | 0.835 | 25680 | False |
| grok | `replay_segwidth_1180_on_replay_template_scale_1p02_on_best` | `replay_template_scale_1p02_on_best` | 0.872 | 0.779 | 0.897 | 0.913 | 0.822 | 0.921 | 0.932 | 0.836 | 26204 | False |
| grok | `replay_template_scale_1p02_on_best` | `replay_mirror_off_from_baseline` | 0.872 | 0.786 | 0.891 | 0.914 | 0.825 | 0.922 | 0.933 | 0.835 | 25680 | True |
| grok | `replay_crop_taper_600_on_best` | `replay_template_scale_1p02_on_best` | 0.871 | 0.789 | 0.885 | 0.913 | 0.825 | 0.923 | 0.933 | 0.832 | 25467 | False |
| grok | `replay_segwidth_1150_on_replay_template_scale_1p02_on_best` | `replay_template_scale_1p02_on_best` | 0.870 | 0.779 | 0.896 | 0.911 | 0.819 | 0.919 | 0.931 | 0.836 | 26340 | False |
| grok | `replay_angle_p0p13_on_replay_template_scale_1p02_on_best` | `replay_template_scale_1p02_on_best` | 0.869 | 0.785 | 0.878 | 0.911 | 0.823 | 0.924 | 0.935 | 0.829 | 25731 | False |
| grok | `replay_angle_p0p28_on_replay_template_scale_1p02_on_best` | `replay_template_scale_1p02_on_best` | 0.869 | 0.784 | 0.878 | 0.911 | 0.823 | 0.924 | 0.935 | 0.829 | 25734 | False |
| grok | `replay_k_height_820_on_replay_k_height_840_on_replay_template_scale_1p02_on_best` | `replay_k_height_840_on_replay_template_scale_1p02_on_best` | 0.869 | 0.780 | 0.887 | 0.911 | 0.822 | 0.921 | 0.932 | 0.833 | 25686 | False |
| grok | `replay_segwidth_1220_on_replay_template_scale_1p02_on_best` | `replay_template_scale_1p02_on_best` | 0.868 | 0.784 | 0.875 | 0.912 | 0.819 | 0.921 | 0.934 | 0.827 | 25519 | False |
| grok | `replay_k_height_810_on_replay_k_height_840_on_replay_template_scale_1p02_on_best` | `replay_k_height_840_on_replay_template_scale_1p02_on_best` | 0.866 | 0.774 | 0.880 | 0.910 | 0.820 | 0.918 | 0.931 | 0.831 | 25706 | False |
| grok | `replay_k_height_810_on_replay_k_height_860_on_replay_k_height_840_on_replay_template_scale_1p02_on_best` | `replay_k_height_860_on_replay_k_height_840_on_replay_template_scale_1p02_on_best` | 0.866 | 0.774 | 0.880 | 0.910 | 0.820 | 0.918 | 0.931 | 0.831 | 25706 | False |
| grok | `replay_k_height_810_on_replay_template_scale_1p02_on_best` | `replay_template_scale_1p02_on_best` | 0.866 | 0.774 | 0.880 | 0.910 | 0.820 | 0.918 | 0.931 | 0.831 | 25706 | False |
| grok | `replay_k_height_810_on_replay_crop_taper_800_on_replay_k_height_860_on_replay_k_height_840_on_replay_template_scale_1p02_on_best` | `replay_crop_taper_800_on_replay_k_height_860_on_replay_k_height_840_on_replay_template_scale_1p02_on_best` | 0.864 | 0.772 | 0.871 | 0.908 | 0.821 | 0.919 | 0.932 | 0.827 | 25832 | False |
| grok | `replay_template_scale_1p00_on_replay_k_height_840_on_replay_template_scale_1p02_on_best` | `replay_k_height_840_on_replay_template_scale_1p02_on_best` | 0.863 | 0.791 | 0.842 | 0.915 | 0.837 | 0.931 | 0.928 | 0.797 | 23512 | False |
| grok | `replay_angle_6p00_from_baseline` | `replay_mirror_off_from_baseline` | 0.861 | 0.792 | 0.836 | 0.912 | 0.834 | 0.930 | 0.927 | 0.794 | 23767 | False |
| grok | `replay_extra_rings_2_from_baseline` | `replay_mirror_off_from_baseline` | 0.861 | 0.792 | 0.836 | 0.912 | 0.834 | 0.930 | 0.927 | 0.794 | 23767 | False |
| grok | `replay_mirror_off_from_baseline` | `baseline_continuous_pack` | 0.861 | 0.792 | 0.836 | 0.912 | 0.834 | 0.930 | 0.927 | 0.794 | 23767 | True |
| grok | `replay_mirror_toggle_on_replay_template_scale_1p02_on_best` | `replay_template_scale_1p02_on_best` | 0.861 | 0.719 | 0.889 | 0.914 | 0.825 | 0.922 | 0.930 | 0.832 | 25452 | False |
| grok | `replay_template_scale_1p04_on_replay_crop_taper_800_on_replay_k_height_860_on_replay_k_height_840_on_replay_template_scale_1p02_on_best` | `replay_crop_taper_800_on_replay_k_height_860_on_replay_k_height_840_on_replay_template_scale_1p02_on_best` | 0.861 | 0.763 | 0.902 | 0.902 | 0.790 | 0.906 | 0.924 | 0.842 | 26309 | False |
| grok | `replay_angle_5p90_from_baseline` | `replay_mirror_off_from_baseline` | 0.860 | 0.791 | 0.836 | 0.912 | 0.834 | 0.930 | 0.927 | 0.794 | 23813 | False |
| grok | `replay_template_scale_1p04_on_replay_k_height_860_on_replay_k_height_840_on_replay_template_scale_1p02_on_best` | `replay_k_height_860_on_replay_k_height_840_on_replay_template_scale_1p02_on_best` | 0.860 | 0.755 | 0.905 | 0.901 | 0.785 | 0.904 | 0.924 | 0.843 | 26405 | False |
| grok | `replay_segwidth_1180_from_baseline` | `replay_mirror_off_from_baseline` | 0.859 | 0.787 | 0.839 | 0.909 | 0.831 | 0.928 | 0.924 | 0.792 | 24358 | False |
| grok | `replay_angle_6p25_from_baseline` | `replay_mirror_off_from_baseline` | 0.858 | 0.792 | 0.819 | 0.915 | 0.833 | 0.930 | 0.927 | 0.788 | 23757 | False |
| grok | `replay_template_scale_1p04_on_replay_k_height_840_on_replay_template_scale_1p02_on_best` | `replay_k_height_840_on_replay_template_scale_1p02_on_best` | 0.856 | 0.746 | 0.899 | 0.900 | 0.784 | 0.903 | 0.922 | 0.841 | 26273 | False |
| grok | `replay_template_scale_1p04_on_replay_template_scale_1p02_on_best` | `replay_template_scale_1p02_on_best` | 0.855 | 0.735 | 0.897 | 0.901 | 0.786 | 0.903 | 0.922 | 0.840 | 26310 | False |
| grok | `replay_ab_height_3410_on_replay_k_height_840_on_replay_template_scale_1p02_on_best` | `replay_k_height_840_on_replay_template_scale_1p02_on_best` | 0.854 | 0.804 | 0.920 | 0.895 | 0.696 | 0.893 | 0.933 | 0.836 | 25473 | False |
| grok | `replay_segwidth_1220_from_baseline` | `replay_mirror_off_from_baseline` | 0.854 | 0.789 | 0.810 | 0.910 | 0.832 | 0.930 | 0.926 | 0.783 | 23531 | False |
| grok | `baseline_continuous_pack` | `` | 0.850 | 0.722 | 0.835 | 0.912 | 0.834 | 0.930 | 0.925 | 0.790 | None | True |
| grok | `replay_ab_height_3410_on_replay_crop_taper_800_on_replay_k_height_860_on_replay_k_height_840_on_replay_template_scale_1p02_on_best` | `replay_crop_taper_800_on_replay_k_height_860_on_replay_k_height_840_on_replay_template_scale_1p02_on_best` | 0.850 | 0.809 | 0.918 | 0.887 | 0.686 | 0.886 | 0.927 | 0.840 | 25365 | False |
| grok | `replay_template_scale_1p08_on_replay_k_height_840_on_replay_template_scale_1p02_on_best` | `replay_k_height_840_on_replay_template_scale_1p02_on_best` | 0.844 | 0.707 | 0.890 | 0.903 | 0.777 | 0.895 | 0.908 | 0.831 | 27312 | False |
| grok | `replay_template_scale_1p06_on_replay_crop_taper_800_on_replay_k_height_860_on_replay_k_height_840_on_replay_template_scale_1p02_on_best` | `replay_crop_taper_800_on_replay_k_height_860_on_replay_k_height_840_on_replay_template_scale_1p02_on_best` | 0.842 | 0.722 | 0.896 | 0.889 | 0.759 | 0.881 | 0.910 | 0.841 | 26987 | False |
| grok | `replay_template_scale_1p06_on_replay_k_height_840_on_replay_template_scale_1p02_on_best` | `replay_k_height_840_on_replay_template_scale_1p02_on_best` | 0.838 | 0.709 | 0.895 | 0.885 | 0.750 | 0.880 | 0.908 | 0.841 | 26885 | False |
| grok | `replay_template_scale_1p06_on_replay_k_height_860_on_replay_k_height_840_on_replay_template_scale_1p02_on_best` | `replay_k_height_860_on_replay_k_height_840_on_replay_template_scale_1p02_on_best` | 0.838 | 0.712 | 0.897 | 0.884 | 0.748 | 0.878 | 0.908 | 0.842 | 26971 | False |
| grok | `replay_template_scale_1p06_on_replay_template_scale_1p02_on_best` | `replay_template_scale_1p02_on_best` | 0.838 | 0.704 | 0.895 | 0.885 | 0.751 | 0.881 | 0.908 | 0.841 | 26888 | False |
| grok | `replay_ab_height_3280_on_replay_crop_taper_800_on_replay_k_height_860_on_replay_k_height_840_on_replay_template_scale_1p02_on_best` | `replay_crop_taper_800_on_replay_k_height_860_on_replay_k_height_840_on_replay_template_scale_1p02_on_best` | 0.837 | 0.777 | 0.865 | 0.866 | 0.729 | 0.879 | 0.920 | 0.823 | 25582 | False |
| grok | `replay_template_scale_0p98_on_best` | `replay_mirror_off_from_baseline` | 0.833 | 0.768 | 0.785 | 0.895 | 0.821 | 0.914 | 0.900 | 0.746 | 21513 | False |
| grok | `replay_ab_height_3280_on_replay_k_height_840_on_replay_template_scale_1p02_on_best` | `replay_k_height_840_on_replay_template_scale_1p02_on_best` | 0.825 | 0.757 | 0.828 | 0.864 | 0.724 | 0.876 | 0.918 | 0.810 | 25878 | False |
| grok | `full_theta_low_1p20_from_baseline` | `baseline_continuous_pack` | 0.642 | 0.297 | 0.609 | 0.738 | 0.601 | 0.762 | 0.766 | 0.720 | 27934 | False |
| grok | `full_band_2p82_3p00_from_baseline` | `baseline_continuous_pack` | 0.239 | 0.000 | 0.212 | 0.147 | 0.149 | 0.208 | 0.216 | 0.743 | 26648 | False |
| grok | `full_theta_low_1p45_on_replay_crop_taper_800_on_replay_k_height_860_on_replay_k_height_840_on_replay_template_scale_1p02_on_best` | `replay_crop_taper_800_on_replay_k_height_860_on_replay_k_height_840_on_replay_template_scale_1p02_on_best` | 0.232 | 0.000 | 0.182 | 0.132 | 0.150 | 0.199 | 0.204 | 0.760 | 28303 | False |
| grok | `full_theta_low_1p45_on_replay_k_height_840_on_replay_template_scale_1p02_on_best` | `replay_k_height_840_on_replay_template_scale_1p02_on_best` | 0.232 | 0.000 | 0.182 | 0.132 | 0.150 | 0.199 | 0.205 | 0.754 | 28192 | False |
| grok | `full_band_2p85_2p97_from_baseline` | `baseline_continuous_pack` | 0.209 | 0.000 | 0.214 | 0.030 | 0.152 | 0.208 | 0.236 | 0.624 | 17408 | False |
