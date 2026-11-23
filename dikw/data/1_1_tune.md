# 1-1 tune measurements

Best mean IoU so far: **0.920** on `opus/full_a45_pack_mask_wide_2p71_2p79_proud_r010_6mm`.

Scan `data/scans/1-1.txt`. Family `staggered`.
Each row is one scored arm from `data/development/1-1/<model>/tune/*_result.json`.

| model | arm | mIoU | Background | K-block | B1-block | A1-block | A2-block | A3-block | B2-block | spill | kept |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| opus | `full_a45_pack_mask_wide_2p71_2p79_proud_r010_6mm` | 0.920 | 0.919 | 0.901 | 0.940 | 0.944 | 0.881 | 0.919 | 0.938 | 19604 | True |
| opus | `replay_angle_6p5_from_proud_r010_6mm_pack` | 0.919 | 0.919 | 0.901 | 0.938 | 0.941 | 0.875 | 0.917 | 0.940 | 19993 | False |
| opus | `replay_proud_r010_6mm_from_transfer_a45_pack` | 0.919 | 0.919 | 0.899 | 0.938 | 0.943 | 0.876 | 0.918 | 0.939 | 20020 | True |
| opus | `replay_proud_r010_7mm_from_proud_r010_6mm_pack` | 0.919 | 0.919 | 0.899 | 0.938 | 0.942 | 0.875 | 0.917 | 0.939 | 21919 | False |
| grok | `a45_a44_intensity_m1400` | 0.917 | 0.910 | 0.904 | 0.931 | 0.939 | 0.880 | 0.921 | 0.935 |  |  |
| opus | `full_transfer_grok_a45_pack_mask272_278_ring2_shift_theta_dark_m1400` | 0.917 | 0.916 | 0.897 | 0.937 | 0.942 | 0.876 | 0.917 | 0.937 | 19039 | True |
| opus | `replay_theta_split_ring2_theta12p0_from_proud_r010_6mm_pack` | 0.917 | 0.919 | 0.890 | 0.935 | 0.943 | 0.876 | 0.918 | 0.939 | 20020 | False |
| opus | `replay_dark_floor_m1350_from_transfer_a45_pack` | 0.916 | 0.913 | 0.896 | 0.937 | 0.943 | 0.878 | 0.911 | 0.935 | 15649 | False |
| opus | `replay_theta_split_ring2_theta12p8_from_transfer_a45_pack` | 0.916 | 0.916 | 0.890 | 0.935 | 0.942 | 0.876 | 0.917 | 0.937 | 19039 | False |
| grok | `a44_a13_ring2_b2theta` | 0.898 | 0.887 | 0.901 | 0.933 | 0.922 | 0.806 | 0.902 | 0.934 |  |  |
| grok | `a43_ring2_shift_proud_r10_6mm` | 0.891 | 0.888 | 0.870 | 0.915 | 0.924 | 0.802 | 0.903 | 0.939 |  |  |
| grok | `a34_ring2_label_shift` | 0.890 | 0.884 | 0.866 | 0.913 | 0.922 | 0.805 | 0.903 | 0.935 |  |  |
| grok | `a41_a34_proud_r10_6mm` | 0.890 | 0.885 | 0.867 | 0.913 | 0.922 | 0.805 | 0.903 | 0.935 |  |  |
| grok | `a38_a34_proud_r10_5mm` | 0.889 | 0.883 | 0.866 | 0.911 | 0.921 | 0.804 | 0.902 | 0.934 |  |  |
| grok | `a36_ring2_shift` | 0.888 | 0.883 | 0.865 | 0.912 | 0.920 | 0.797 | 0.902 | 0.935 |  |  |
| opus | `full_a45_pack_mask_narrow_2p74_2p77_proud_r010_6mm` | 0.888 | 0.920 | 0.814 | 0.917 | 0.915 | 0.838 | 0.891 | 0.920 | 20793 | True |
| grok | `a39_a34_proud_r15_5mm` | 0.887 | 0.879 | 0.863 | 0.907 | 0.921 | 0.802 | 0.901 | 0.933 |  |  |
| grok | `a40_a34_proud_r20_5mm` | 0.884 | 0.873 | 0.859 | 0.902 | 0.920 | 0.799 | 0.901 | 0.932 |  |  |
| grok | `a42_a34_proud_r07_4mm` | 0.882 | 0.870 | 0.859 | 0.904 | 0.916 | 0.802 | 0.897 | 0.925 |  |  |
| grok | `a17_angle_650` | 0.850 | 0.884 | 0.862 | 0.868 | 0.831 | 0.727 | 0.874 | 0.902 |  |  |
| grok | `a23_a2_over_a1_on_a17` | 0.850 | 0.884 | 0.862 | 0.868 | 0.832 | 0.726 | 0.874 | 0.902 |  |  |
| grok | `a24_reverse_circ` | 0.850 | 0.887 | 0.863 | 0.869 | 0.831 | 0.722 | 0.874 | 0.904 |  |  |
| grok | `a28_multimask` | 0.850 | 0.888 | 0.864 | 0.867 | 0.827 | 0.726 | 0.873 | 0.904 |  |  |
| grok | `a13_a08_proud_radius_007` | 0.849 | 0.884 | 0.858 | 0.868 | 0.830 | 0.725 | 0.874 | 0.902 | 37421 |  |
| grok | `a20_b1_height_1519` | 0.849 | 0.884 | 0.856 | 0.867 | 0.830 | 0.727 | 0.876 | 0.902 |  |  |
| grok | `a29_a1_over_b1_on_a17` | 0.849 | 0.884 | 0.862 | 0.868 | 0.830 | 0.727 | 0.874 | 0.902 |  |  |
| grok | `a32_extra_ring_1` | 0.849 | 0.883 | 0.863 | 0.868 | 0.831 | 0.723 | 0.874 | 0.903 |  |  |
| grok | `a07_mid_mask_proud5_kh1120` | 0.848 | 0.883 | 0.853 | 0.867 | 0.832 | 0.724 | 0.873 | 0.902 | 36922 |  |
| grok | `a08_mid_mask_proud5_kh1120_ab3239_scale100` | 0.848 | 0.883 | 0.863 | 0.867 | 0.832 | 0.719 | 0.874 | 0.902 | 37607 |  |
| grok | `a09_a08_outlier_interp` | 0.848 | 0.882 | 0.861 | 0.868 | 0.833 | 0.716 | 0.872 | 0.901 | 37743 |  |
| grok | `a10_a08_mask_wide_270_280` | 0.848 | 0.884 | 0.861 | 0.867 | 0.830 | 0.721 | 0.874 | 0.901 | 37226 |  |
| grok | `a16_angle_850` | 0.848 | 0.883 | 0.856 | 0.867 | 0.832 | 0.720 | 0.872 | 0.902 |  |  |
| grok | `a18_width_1100` | 0.848 | 0.887 | 0.854 | 0.868 | 0.828 | 0.724 | 0.874 | 0.903 |  |  |
| grok | `a30_padding_250` | 0.848 | 0.886 | 0.862 | 0.867 | 0.827 | 0.720 | 0.874 | 0.903 |  |  |
| grok | `a12_a08_smoothing_offset_m005` | 0.847 | 0.883 | 0.862 | 0.866 | 0.827 | 0.716 | 0.871 | 0.902 | 38772 |  |
| grok | `a19_width_1300` | 0.847 | 0.884 | 0.860 | 0.866 | 0.830 | 0.718 | 0.872 | 0.902 |  |  |
| grok | `a06_mid_mask_mirror_proud` | 0.846 | 0.887 | 0.849 | 0.871 | 0.829 | 0.718 | 0.867 | 0.901 | 37536 |  |
| opus | `full_mirror_k_proud5_r005_denoise_2p55_3p05_replicate_outer_edge` | 0.846 | 0.889 | 0.846 | 0.867 | 0.832 | 0.715 | 0.871 | 0.903 | 39981 | True |
| opus | `replay_proud_radius_0p05_from_mirror_k_proud5_denoise_outer_only_2p55_3p15` | 0.846 | 0.885 | 0.847 | 0.868 | 0.828 | 0.717 | 0.868 | 0.906 | 40753 | True |
| opus | `full_mirror_k_proud5_denoise_outer_only_2p55_3p15` | 0.845 | 0.885 | 0.847 | 0.867 | 0.828 | 0.714 | 0.868 | 0.907 | 38163 | True |
| opus | `full_mirror_k_proud5_r005_denoise_outer_2p55_3p25` | 0.845 | 0.885 | 0.850 | 0.868 | 0.829 | 0.710 | 0.864 | 0.907 | 40545 | True |
| opus | `full_repeat_best_pack_mirror_k_proud5_r005_denoise_2p55_3p15_noise_floor` | 0.845 | 0.884 | 0.850 | 0.869 | 0.829 | 0.710 | 0.868 | 0.905 | 41423 | True |
| opus | `full_mirror_k_proud5_denoise_band_2p55_3p05` | 0.844 | 0.885 | 0.842 | 0.864 | 0.829 | 0.715 | 0.867 | 0.904 | 38222 | True |
| opus | `replay_angle_diag_45_from_proud_radius_0p05_best` | 0.842 | 0.860 | 0.834 | 0.877 | 0.829 | 0.720 | 0.871 | 0.902 | 40917 | False |
| grok | `a26_a2_scale_110` | 0.841 | 0.882 | 0.862 | 0.867 | 0.828 | 0.674 | 0.868 | 0.903 |  |  |
| opus | `full_mirror_k_proud5_denoise_band_2p45_3p15` | 0.839 | 0.880 | 0.847 | 0.865 | 0.831 | 0.692 | 0.856 | 0.905 | 43085 | True |
| opus | `replay_angle_bracket_52p5_from_proud_radius_0p05_best` | 0.839 | 0.846 | 0.831 | 0.881 | 0.830 | 0.719 | 0.868 | 0.901 | 41353 | False |
| opus | `replay_angle_diag_60_from_proud_radius_0p05_best` | 0.839 | 0.835 | 0.836 | 0.884 | 0.828 | 0.715 | 0.872 | 0.905 | 39597 | False |
| grok | `a21_a2_over_a1` | 0.838 | 0.855 | 0.854 | 0.859 | 0.827 | 0.722 | 0.867 | 0.885 |  |  |
| grok | `a22_a2_bias_2` | 0.838 | 0.855 | 0.854 | 0.859 | 0.826 | 0.723 | 0.867 | 0.885 |  |  |
| opus | `full_mirror_off_proud5_denoise_band_2p55_3p05` | 0.835 | 0.900 | 0.772 | 0.862 | 0.830 | 0.712 | 0.868 | 0.898 | 37487 | True |
| opus | `full_mirror_off_proud5_denoise_outer_only_2p55_3p15` | 0.835 | 0.899 | 0.772 | 0.860 | 0.831 | 0.714 | 0.868 | 0.897 | 38121 | True |
| opus | `replay_proud_radius_0p05_from_mirror_off_proud5_denoise_outer_only_2p55_3p15` | 0.835 | 0.899 | 0.772 | 0.861 | 0.831 | 0.717 | 0.868 | 0.896 | 40788 | False |
| opus | `full_mirror_off_proud5_r005_denoise_outer_2p55_3p25` | 0.834 | 0.897 | 0.774 | 0.862 | 0.829 | 0.709 | 0.870 | 0.898 | 41700 | True |
| grok | `a25_a1_scale_090` | 0.832 | 0.854 | 0.860 | 0.868 | 0.742 | 0.724 | 0.874 | 0.903 |  |  |
| opus | `replay_theta_split_probe_ring0_K_pi_from_mirror_off_denoise_2p55_3p05` | 0.832 | 0.900 | 0.761 | 0.857 | 0.830 | 0.712 | 0.868 | 0.898 | 37487 | False |
| opus | `full_mirror_off_proud5_denoise_band_2p45_3p15` | 0.829 | 0.892 | 0.771 | 0.860 | 0.832 | 0.695 | 0.857 | 0.898 | 42722 | True |
| opus | `replay_proud_ablation_1000mm_from_mirror_k_proud5_denoise_2p55_3p05` | 0.825 | 0.837 | 0.824 | 0.849 | 0.821 | 0.709 | 0.857 | 0.878 | 76575 | False |
| opus | `full_mirror_k_geometry_proud5mm` | 0.813 | 0.840 | 0.811 | 0.880 | 0.797 | 0.636 | 0.830 | 0.893 | 58724 | True |
| opus | `replay_proud_cut_7mm_r010_from_mirror_k_proud5` | 0.813 | 0.841 | 0.813 | 0.882 | 0.797 | 0.634 | 0.829 | 0.896 | 64502 | False |
| opus | `replay_ring_shift_null_control_from_mirror_k_proud5` | 0.813 | 0.840 | 0.811 | 0.880 | 0.797 | 0.636 | 0.830 | 0.893 | 58724 | False |
| opus | `replay_theta_split_probe_ring2_A2_from_mirror_k_proud5` | 0.813 | 0.840 | 0.811 | 0.880 | 0.792 | 0.645 | 0.830 | 0.893 | 58724 | False |
| grok | `a11_a08_proud_radius_015` | 0.811 | 0.827 | 0.816 | 0.879 | 0.796 | 0.635 | 0.833 | 0.888 | 58184 |  |
| opus | `replay_ring_shift_probe_ring0_phase5_from_mirror_off_denoise_2p55_3p05` | 0.811 | 0.900 | 0.732 | 0.835 | 0.807 | 0.689 | 0.834 | 0.881 | 37487 | False |
| grok | `a02_proud_on_a01` | 0.810 | 0.838 | 0.807 | 0.872 | 0.799 | 0.636 | 0.826 | 0.892 | 59628 |  |
| grok | `a35_min_forward_4` | 0.805 | 0.854 | 0.860 | 0.868 | 0.830 | 0.448 | 0.872 | 0.902 |  |  |
| grok | `a14_ab3100` | 0.804 | 0.895 | 0.821 | 0.859 | 0.778 | 0.598 | 0.784 | 0.891 |  |  |
| opus | `replay_ring_shift_probe_ring1_phase3_from_mirror_k_proud5` | 0.802 | 0.840 | 0.807 | 0.874 | 0.768 | 0.623 | 0.819 | 0.881 | 58724 | False |
| grok | `a04_scale097_mirror_proud` | 0.800 | 0.792 | 0.821 | 0.871 | 0.783 | 0.635 | 0.824 | 0.875 | 54369 |  |
| opus | `replay_proud_cut_5mm_r010` | 0.799 | 0.845 | 0.726 | 0.876 | 0.796 | 0.632 | 0.831 | 0.887 | 59316 | True |
| grok | `a01_mirror_k` | 0.796 | 0.803 | 0.797 | 0.863 | 0.790 | 0.622 | 0.815 | 0.879 | 89898 |  |
| opus | `replay_ring_shift_probe_ring0_phase1_from_mirror_k_proud5` | 0.789 | 0.840 | 0.773 | 0.857 | 0.755 | 0.603 | 0.815 | 0.877 | 58724 | False |
| grok | `a33_a1_wrap_negatives` | 0.786 | 0.838 | 0.856 | 0.869 | 0.828 | 0.348 | 0.861 | 0.901 |  |  |
| opus | `baseline_1_1_default` | 0.784 | 0.808 | 0.717 | 0.867 | 0.786 | 0.618 | 0.822 | 0.872 | 90957 | True |
| grok | `a31_no_template_mask` | 0.782 | 0.804 | 0.774 | 0.846 | 0.765 | 0.622 | 0.790 | 0.870 |  |  |
| grok | `a05_proud3_on_a01` | 0.778 | 0.784 | 0.773 | 0.837 | 0.775 | 0.619 | 0.800 | 0.859 | 52567 |  |
| grok | `a03_template_scale_103` | 0.774 | 0.813 | 0.757 | 0.844 | 0.759 | 0.588 | 0.796 | 0.859 | 94591 |  |
| opus | `replay_proud_cut_3mm_r010` | 0.768 | 0.789 | 0.697 | 0.841 | 0.773 | 0.615 | 0.806 | 0.854 | 52233 | False |
| opus | `replay_dark_cut_floor_m1213_from_denoise_band_2p55_3p05` | 0.764 | 0.787 | 0.834 | 0.856 | 0.782 | 0.471 | 0.730 | 0.891 | 8636 | False |
| opus | `replay_dark_cut_floor_m1214_from_mirror_off_denoise_band_2p55_3p05` | 0.757 | 0.800 | 0.767 | 0.854 | 0.784 | 0.477 | 0.734 | 0.886 | 8677 | False |
| grok | `a15_ab3400` | 0.748 | 0.817 | 0.878 | 0.833 | 0.691 | 0.371 | 0.765 | 0.883 |  |  |
| opus | `replay_angle_diag_90_from_mirror_k_proud5_denoise_2p55_3p05` | 0.655 | 0.623 | 0.532 | 0.592 | 0.716 | 0.520 | 0.746 | 0.854 | 34445 | False |
| grok | `a27_swap_a1_a2_walk` | 0.632 | 0.885 | 0.862 | 0.868 | 0.002 | 0.028 | 0.874 | 0.902 |  |  |
| opus | `full_mirror_k_proud5_denoise_2p55_3p05_angle0_probe` | 0.290 | 0.372 | 0.876 | 0.000 | 0.000 | 0.000 | 0.448 | 0.336 | 10352 | True |
| opus | `replay_angle_probe_180_from_mirror_k_proud5_denoise_2p55_3p05` | 0.290 | 0.373 | 0.872 | 0.000 | 0.000 | 0.000 | 0.450 | 0.336 | 9842 | False |
| opus | `full_mirror_k_proud5_dark_null0_defect_diagnostic` | 0.044 | 0.305 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 2 | True |
| opus | `replay_dark_cut_floor10_from_mirror_k_proud5` | 0.044 | 0.305 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 2 | False |
| opus | `replay_dark_cut_from_mirror_k_proud5` | 0.044 | 0.305 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 2 | False |
| opus | `replay_dark_cut_null_floor0_from_mirror_k_proud5` | 0.044 | 0.305 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 2 | False |
