# What the 1-1 tune held fixed

Measurements: [`dikw/data/1_1_tune.md`](../data/1_1_tune.md).

A `full_run` clones a parameter pack and runs stages 1–6. A `replay` copies an existing parent arm in the same model tune directory and does not rerun earlier stages than the overridden keys require.

| model | arm | action | parent | overrides |
| --- | --- | --- | --- | --- |
| opus | `full_a45_pack_mask_wide_2p71_2p79_proud_r010_6mm` | `full_run` |  | `{"parameters_denoising.json": {"mask_r_high": 2.79, "mask_r_low": 2.71}, "parameters_sam.json": {"angle": 7.52, "dark_lining_below": -1400, "mirror_k_geometry": true, "proud_radius_m": 0.1, "proud_residual_mm": 6.0, "ring_label_shifts": {"2": 1}, "ring_theta_split": {"at_or_above_label": 1, "below_label": 2, "ring": 2, "source_label": 6, "theta": 12.4}}}` |
| opus | `replay_angle_6p5_from_proud_r010_6mm_pack` | `replay` | `replay_proud_r010_6mm_from_transfer_a45_pack` | `{"parameters_sam.json": {"angle": 6.5}}` |
| opus | `replay_proud_r010_6mm_from_transfer_a45_pack` | `replay` | `full_transfer_grok_a45_pack_mask272_278_ring2_shift_theta_dark_m1400` | `{"parameters_sam.json": {"proud_radius_m": 0.1, "proud_residual_mm": 6.0}}` |
| opus | `replay_proud_r010_7mm_from_proud_r010_6mm_pack` | `replay` | `replay_proud_r010_6mm_from_transfer_a45_pack` | `{"parameters_sam.json": {"proud_radius_m": 0.1, "proud_residual_mm": 7.0}}` |
| grok | `a45_a44_intensity_m1400` | `full_run` | `a44_a13_ring2_b2theta` | `{}` |
| opus | `full_transfer_grok_a45_pack_mask272_278_ring2_shift_theta_dark_m1400` | `full_run` |  | `{"parameters_denoising.json": {"mask_r_high": 2.78, "mask_r_low": 2.72}, "parameters_sam.json": {"angle": 7.52, "dark_lining_below": -1400, "mirror_k_geometry": true, "proud_radius_m": 0.07, "proud_residual_mm": 5.0, "ring_label_shifts": {"2": 1}, "ring_theta_split": {"at_or_above_label": 1, "below_label": 2, "ring": 2, "source_label": 6, "theta": 12.4}}}` |
| opus | `replay_theta_split_ring2_theta12p0_from_proud_r010_6mm_pack` | `replay` | `replay_proud_r010_6mm_from_transfer_a45_pack` | `{"parameters_sam.json": {"ring_theta_split": {"at_or_above_label": 1, "below_label": 2, "ring": 2, "source_label": 6, "theta": 12.0}}}` |
| opus | `replay_dark_floor_m1350_from_transfer_a45_pack` | `replay` | `full_transfer_grok_a45_pack_mask272_278_ring2_shift_theta_dark_m1400` | `{"parameters_sam.json": {"dark_lining_below": -1350}}` |
| opus | `replay_theta_split_ring2_theta12p8_from_transfer_a45_pack` | `replay` | `full_transfer_grok_a45_pack_mask272_278_ring2_shift_theta_dark_m1400` | `{"parameters_sam.json": {"ring_theta_split": {"at_or_above_label": 1, "below_label": 2, "ring": 2, "source_label": 6, "theta": 12.8}}}` |
| grok | `a44_a13_ring2_b2theta` | `full_run` | `a13_a08_proud_radius_007` | `{}` |
| grok | `a43_ring2_shift_proud_r10_6mm` | `full_run` |  | `{}` |
| grok | `a34_ring2_label_shift` | `assignment_replay` |  | `{}` |
| grok | `a41_a34_proud_r10_6mm` | `proud_replay` |  | `{}` |
| grok | `a38_a34_proud_r10_5mm` | `proud_replay` |  | `{}` |
| grok | `a36_ring2_shift` |  |  | `{}` |
| opus | `full_a45_pack_mask_narrow_2p74_2p77_proud_r010_6mm` | `full_run` |  | `{"parameters_denoising.json": {"mask_r_high": 2.77, "mask_r_low": 2.73}, "parameters_sam.json": {"angle": 7.52, "dark_lining_below": -1400, "mirror_k_geometry": true, "proud_radius_m": 0.1, "proud_residual_mm": 6.0, "ring_label_shifts": {"2": 1}, "ring_theta_split": {"at_or_above_label": 1, "below_label": 2, "ring": 2, "source_label": 6, "theta": 12.4}}}` |
| grok | `a39_a34_proud_r15_5mm` | `proud_replay` |  | `{}` |
| grok | `a40_a34_proud_r20_5mm` | `proud_replay` |  | `{}` |
| grok | `a42_a34_proud_r07_4mm` | `proud_replay` |  | `{}` |
| grok | `a17_angle_650` | `full_run` |  | `{}` |
| grok | `a23_a2_over_a1_on_a17` |  |  | `{}` |
| grok | `a24_reverse_circ` |  |  | `{}` |
| grok | `a28_multimask` |  |  | `{}` |
| grok | `a13_a08_proud_radius_007` | `full_run` |  | `{}` |
| grok | `a20_b1_height_1519` | `full_run` |  | `{}` |
| grok | `a29_a1_over_b1_on_a17` |  |  | `{}` |
| grok | `a32_extra_ring_1` |  |  | `{}` |
| grok | `a07_mid_mask_proud5_kh1120` | `full_run` |  | `{}` |
| grok | `a08_mid_mask_proud5_kh1120_ab3239_scale100` | `full_run` |  | `{}` |
| grok | `a09_a08_outlier_interp` | `full_run` |  | `{}` |
| grok | `a10_a08_mask_wide_270_280` | `full_run` |  | `{}` |
| grok | `a16_angle_850` | `full_run` |  | `{}` |
| grok | `a18_width_1100` | `full_run` |  | `{}` |
| grok | `a30_padding_250` |  |  | `{}` |
| grok | `a12_a08_smoothing_offset_m005` | `full_run` |  | `{}` |
| grok | `a19_width_1300` | `full_run` |  | `{}` |
| grok | `a06_mid_mask_mirror_proud` | `full_run` |  | `{}` |
| opus | `full_mirror_k_proud5_r005_denoise_2p55_3p05_replicate_outer_edge` | `full_run` |  | `{"parameters_denoising.json": {"mask_r_high": 3.05, "mask_r_low": 2.55}, "parameters_sam.json": {"mirror_k_geometry": true, "proud_radius_m": 0.05, "proud_residual_mm": 5}}` |
| opus | `replay_proud_radius_0p05_from_mirror_k_proud5_denoise_outer_only_2p55_3p15` | `replay` | `full_mirror_k_proud5_denoise_outer_only_2p55_3p15` | `{"parameters_sam.json": {"proud_radius_m": 0.05, "proud_residual_mm": 5}}` |
| opus | `full_mirror_k_proud5_denoise_outer_only_2p55_3p15` | `full_run` |  | `{"parameters_denoising.json": {"mask_r_high": 3.15, "mask_r_low": 2.55}, "parameters_sam.json": {"mirror_k_geometry": true, "proud_radius_m": 0.1, "proud_residual_mm": 5}}` |
| opus | `full_mirror_k_proud5_r005_denoise_outer_2p55_3p25` | `full_run` |  | `{"parameters_denoising.json": {"mask_r_high": 3.25, "mask_r_low": 2.55}, "parameters_sam.json": {"mirror_k_geometry": true, "proud_radius_m": 0.05, "proud_residual_mm": 5}}` |
| opus | `full_repeat_best_pack_mirror_k_proud5_r005_denoise_2p55_3p15_noise_floor` | `full_run` |  | `{"parameters_denoising.json": {"mask_r_high": 3.15, "mask_r_low": 2.55}, "parameters_sam.json": {"mirror_k_geometry": true, "proud_radius_m": 0.05, "proud_residual_mm": 5}}` |
| opus | `full_mirror_k_proud5_denoise_band_2p55_3p05` | `full_run` |  | `{"parameters_denoising.json": {"mask_r_high": 3.05, "mask_r_low": 2.55}, "parameters_sam.json": {"mirror_k_geometry": true, "proud_radius_m": 0.1, "proud_residual_mm": 5}}` |
| opus | `replay_angle_diag_45_from_proud_radius_0p05_best` | `replay` | `replay_proud_radius_0p05_from_mirror_k_proud5_denoise_outer_only_2p55_3p15` | `{"parameters_sam.json": {"angle": 45.0}}` |
| grok | `a26_a2_scale_110` |  |  | `{}` |
| opus | `full_mirror_k_proud5_denoise_band_2p45_3p15` | `full_run` |  | `{"parameters_denoising.json": {"mask_r_high": 3.15, "mask_r_low": 2.45}, "parameters_sam.json": {"mirror_k_geometry": true, "proud_radius_m": 0.1, "proud_residual_mm": 5}}` |
| opus | `replay_angle_bracket_52p5_from_proud_radius_0p05_best` | `replay` | `replay_proud_radius_0p05_from_mirror_k_proud5_denoise_outer_only_2p55_3p15` | `{"parameters_sam.json": {"angle": 52.5}}` |
| opus | `replay_angle_diag_60_from_proud_radius_0p05_best` | `replay` | `replay_proud_radius_0p05_from_mirror_k_proud5_denoise_outer_only_2p55_3p15` | `{"parameters_sam.json": {"angle": 60.0}}` |
| grok | `a21_a2_over_a1` | `assignment_replay` |  | `{}` |
| grok | `a22_a2_bias_2` | `assignment_replay` |  | `{}` |
| opus | `full_mirror_off_proud5_denoise_band_2p55_3p05` | `full_run` |  | `{"parameters_denoising.json": {"mask_r_high": 3.05, "mask_r_low": 2.55}, "parameters_sam.json": {"mirror_k_geometry": false, "proud_radius_m": 0.1, "proud_residual_mm": 5}}` |
| opus | `full_mirror_off_proud5_denoise_outer_only_2p55_3p15` | `full_run` |  | `{"parameters_denoising.json": {"mask_r_high": 3.15, "mask_r_low": 2.55}, "parameters_sam.json": {"mirror_k_geometry": false, "proud_radius_m": 0.1, "proud_residual_mm": 5}}` |
| opus | `replay_proud_radius_0p05_from_mirror_off_proud5_denoise_outer_only_2p55_3p15` | `replay` | `full_mirror_off_proud5_denoise_outer_only_2p55_3p15` | `{"parameters_sam.json": {"proud_radius_m": 0.05, "proud_residual_mm": 5}}` |
| opus | `full_mirror_off_proud5_r005_denoise_outer_2p55_3p25` | `full_run` |  | `{"parameters_denoising.json": {"mask_r_high": 3.25, "mask_r_low": 2.55}, "parameters_sam.json": {"mirror_k_geometry": false, "proud_radius_m": 0.05, "proud_residual_mm": 5}}` |
| grok | `a25_a1_scale_090` |  |  | `{}` |
| opus | `replay_theta_split_probe_ring0_K_pi_from_mirror_off_denoise_2p55_3p05` | `replay` | `full_mirror_off_proud5_denoise_band_2p55_3p05` | `{"parameters_sam.json": {"ring_theta_split": {"at_or_above_label": 2, "below_label": 1, "ring": 0, "source_label": 1, "theta": 3.14159}}}` |
| opus | `full_mirror_off_proud5_denoise_band_2p45_3p15` | `full_run` |  | `{"parameters_denoising.json": {"mask_r_high": 3.15, "mask_r_low": 2.45}, "parameters_sam.json": {"mirror_k_geometry": false, "proud_radius_m": 0.1, "proud_residual_mm": 5}}` |
| opus | `replay_proud_ablation_1000mm_from_mirror_k_proud5_denoise_2p55_3p05` | `replay` | `full_mirror_k_proud5_denoise_band_2p55_3p05` | `{"parameters_sam.json": {"proud_radius_m": 0.1, "proud_residual_mm": 1000}}` |
| opus | `full_mirror_k_geometry_proud5mm` | `full_run` |  | `{"parameters_sam.json": {"mirror_k_geometry": true, "proud_radius_m": 0.1, "proud_residual_mm": 5}}` |
| opus | `replay_proud_cut_7mm_r010_from_mirror_k_proud5` | `replay` | `full_mirror_k_geometry_proud5mm` | `{"parameters_sam.json": {"proud_radius_m": 0.1, "proud_residual_mm": 7}}` |
| opus | `replay_ring_shift_null_control_from_mirror_k_proud5` | `replay` | `full_mirror_k_geometry_proud5mm` | `{"parameters_sam.json": {"ring_label_shifts": {}}}` |
| opus | `replay_theta_split_probe_ring2_A2_from_mirror_k_proud5` | `replay` | `full_mirror_k_geometry_proud5mm` | `{"parameters_sam.json": {"ring_theta_split": {"at_or_above_label": 3, "below_label": 4, "ring": 2, "source_label": 4, "theta": 0.0}}}` |
| grok | `a11_a08_proud_radius_015` | `full_run` |  | `{}` |
| opus | `replay_ring_shift_probe_ring0_phase5_from_mirror_off_denoise_2p55_3p05` | `replay` | `full_mirror_off_proud5_denoise_band_2p55_3p05` | `{"parameters_sam.json": {"ring_label_shifts": {"0": 5}}}` |
| grok | `a02_proud_on_a01` | `proud_replay` |  | `{}` |
| grok | `a35_min_forward_4` |  |  | `{}` |
| grok | `a14_ab3100` | `full_run` |  | `{}` |
| opus | `replay_ring_shift_probe_ring1_phase3_from_mirror_k_proud5` | `replay` | `full_mirror_k_geometry_proud5mm` | `{"parameters_sam.json": {"ring_label_shifts": {"1": 3}}}` |
| grok | `a04_scale097_mirror_proud` | `full_run` |  | `{}` |
| opus | `replay_proud_cut_5mm_r010` | `replay` | `baseline_1_1_default` | `{"parameters_sam.json": {"proud_radius_m": 0.1, "proud_residual_mm": 5}}` |
| grok | `a01_mirror_k` | `full_run` |  | `{}` |
| opus | `replay_ring_shift_probe_ring0_phase1_from_mirror_k_proud5` | `replay` | `full_mirror_k_geometry_proud5mm` | `{"parameters_sam.json": {"ring_label_shifts": {"0": 1}}}` |
| grok | `a33_a1_wrap_negatives` |  |  | `{}` |
| opus | `baseline_1_1_default` | `full_run` |  | `{}` |
| grok | `a31_no_template_mask` |  |  | `{}` |
| grok | `a05_proud3_on_a01` | `proud_replay` |  | `{}` |
| grok | `a03_template_scale_103` | `full_run` |  | `{}` |
| opus | `replay_proud_cut_3mm_r010` | `replay` | `baseline_1_1_default` | `{"parameters_sam.json": {"proud_radius_m": 0.1, "proud_residual_mm": 3}}` |
| opus | `replay_dark_cut_floor_m1213_from_denoise_band_2p55_3p05` | `replay` | `full_mirror_k_proud5_denoise_band_2p55_3p05` | `{"parameters_sam.json": {"dark_lining_below": -1213.0}}` |
| opus | `replay_dark_cut_floor_m1214_from_mirror_off_denoise_band_2p55_3p05` | `replay` | `full_mirror_off_proud5_denoise_band_2p55_3p05` | `{"parameters_sam.json": {"dark_lining_below": -1214.0}}` |
| grok | `a15_ab3400` | `full_run` |  | `{}` |
| opus | `replay_angle_diag_90_from_mirror_k_proud5_denoise_2p55_3p05` | `replay` | `full_mirror_k_proud5_denoise_band_2p55_3p05` | `{"parameters_sam.json": {"angle": 90.0}}` |
| grok | `a27_swap_a1_a2_walk` |  |  | `{}` |
| opus | `full_mirror_k_proud5_denoise_2p55_3p05_angle0_probe` | `full_run` |  | `{"parameters_denoising.json": {"mask_r_high": 3.05, "mask_r_low": 2.55}, "parameters_sam.json": {"angle": 0.0, "mirror_k_geometry": true, "proud_radius_m": 0.1, "proud_residual_mm": 5}}` |
| opus | `replay_angle_probe_180_from_mirror_k_proud5_denoise_2p55_3p05` | `replay` | `full_mirror_k_proud5_denoise_band_2p55_3p05` | `{"parameters_sam.json": {"angle": 180.0}}` |
| opus | `full_mirror_k_proud5_dark_null0_defect_diagnostic` | `full_run` |  | `{"parameters_sam.json": {"dark_lining_below": 0, "mirror_k_geometry": true, "proud_radius_m": 0.1, "proud_residual_mm": 5}}` |
| opus | `replay_dark_cut_floor10_from_mirror_k_proud5` | `replay` | `full_mirror_k_geometry_proud5mm` | `{"parameters_sam.json": {"dark_lining_below": 10}}` |
| opus | `replay_dark_cut_from_mirror_k_proud5` | `replay` | `full_mirror_k_geometry_proud5mm` | `{"parameters_sam.json": {"dark_lining_below": 60}}` |
| opus | `replay_dark_cut_null_floor0_from_mirror_k_proud5` | `replay` | `full_mirror_k_geometry_proud5mm` | `{"parameters_sam.json": {"dark_lining_below": 0}}` |
