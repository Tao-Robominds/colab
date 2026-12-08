# GA best (audit)

Audit of compact-proxy GA search. Not loaded by propose.
Scores are compact proxy, not ground-truth mIoU.
Loaded advice lives in `traps.md` and GT `best.md` / `*_tune_experience.md`.
Floor mIoU is the expert anchor (`data/anchor`), not grok deployment.

## staggered

### subset `1-2`

- floor_proxy: 0.951
- best_proxy: 0.971
- arm: `ga_K_height_1060.0_template_scale_1.02`
- stage6_mIoU: 0.780
- anchor_mIoU: 0.774
- verdict: mIoU rise

Rules:

- K_height+AB_height: 1020.0, 1200.0 did not rise.
- K_height+template_scale: kept through 1060.0, 1.02.
- angle+crop_taper_mm: 7.44, 500.0 did not rise.
- mask_r_low: 2.5 did not rise.
- mask_r_low+hough_threshold_oblique+upsampling_stage3_target_distance+angle: 2.5, 40, 0.012, 7.44 did not rise.
- mask_r_low+upsampling_stage3_target_distance: 2.5, 0.012 did not rise.
- maxLineGap_oblique: kept through 45.
- template_scale: kept through 1.03.
- upsampling_stage3_target_distance+AB_height: 0.014, 1200.0 did not rise.

### subset `1-3`

- floor_proxy: 0.911
- best_proxy: 0.951
- arm: `ga_mask_r_low_2.5`
- stage6_mIoU: 0.867
- anchor_mIoU: 0.863
- verdict: mIoU rise

Rules:

- angle+dark_lining_below: 7.44, -1360.0 did not rise.
- dark_lining_below: -1440.0 did not rise.
- grad_threshold+angle+dark_lining_below: 0.16, 7.44, -1440.0 did not rise.
- hough_threshold_oblique+angle: 45, 7.44 did not rise.
- mask_r_high: kept through 2.82.
- mask_r_low: kept through 2.5.
- maxLineGap_oblique+angle+crop_taper_mm: kept through 25, 7.37, 650.0.
- maxLineGap_oblique+upsampling_stage3_target_distance: 30, 0.017 did not rise.
- proud_residual_mm: 28.0 did not rise.
- window_size: 12 did not rise.

### subset `1-4`

- floor_proxy: 0.865
- best_proxy: 0.865
- arm: `baseline`
- stage6_mIoU: 0.597
- anchor_mIoU: 0.597
- verdict: no confirmed mIoU rise

Rules:

- AB_height: 1200.0 did not rise.
- K_height+template_scale: 1100.0, 1.01 did not rise.
- minLineLength_oblique+AB_height: 90, 1200.0 did not rise.

### subset `1-5`

- floor_proxy: 0.915
- best_proxy: 0.915
- arm: `baseline`
- stage6_mIoU: 0.690
- anchor_mIoU: 0.690
- verdict: no confirmed mIoU rise

Rules:

- depth_threshold_high: 0.013 did not rise.
- mask_r_high+hough_threshold_oblique: 2.74, 45 did not rise.
- mask_r_high+hough_threshold_oblique+upsampling_stage3_target_distance: 2.74, 45, 0.011 did not rise.
- mask_r_low+binary_threshold+depth_threshold_high: 2.5, 80, 0.017 did not rise.

### subset `2-1`

- floor_proxy: 0.858
- best_proxy: 0.904
- arm: `ga_smoothing_window_size_1_minLineLength_oblique_110`
- stage6_mIoU: 0.822
- anchor_mIoU: 0.870
- verdict: trap (proxy rose, mIoU did not beat expert anchor)

Rules:

- AB_height: 1200.0 did not rise.
- AB_height+K_height: 1200.0, 1100.0 did not rise.
- angle: 7.3 did not rise.
- binary_threshold+crop_taper_mm: kept through 80, 400.0.
- depth_threshold_high+angle: 0.017, 7.6 did not rise.
- mask_r_high: 2.78 did not rise.
- smoothing_window_size: kept through 4.
- smoothing_window_size+minLineLength_oblique: kept through 1, 110.
- template_scale: kept through 1.04.

### subset `2-2`

- floor_proxy: 0.940
- best_proxy: 0.952
- arm: `ga_maxLineGap_oblique_35`
- stage6_mIoU: 0.845
- anchor_mIoU: 0.672
- verdict: mIoU rise

Rules:

- depth_threshold_low+crop_taper_mm: 0.006, 650.0 did not rise.
- maxLineGap_oblique: kept through 35.
- smoothing_window_size: 4 did not rise.
- upsampling_stage3_target_distance: 0.016 did not rise.

### subset `2-3`

- floor_proxy: 0.961
- best_proxy: 0.961
- arm: `baseline`
- stage6_mIoU: 0.799
- anchor_mIoU: 0.799
- verdict: no confirmed mIoU rise

Rules:

- binary_threshold+hough_threshold_oblique+maxLineGap_oblique+K_height+dark_lining_below: 80, 45, 35, 1120.0, -1640.0 did not rise.
- depth_threshold_low: 0.007 did not rise.

### subset `2-4`

- floor_proxy: 0.924
- best_proxy: 0.924
- arm: `baseline`
- stage6_mIoU: 0.834
- anchor_mIoU: 0.834
- verdict: no confirmed mIoU rise

Rules:

- K_height: 1020.0 did not rise.
- depth_threshold_high: 0.012 did not rise.
- mask_r_low+depth_threshold_high: 2.5, 0.012 did not rise.
- upsampling_stage3_target_distance: 0.016 did not rise.

### subset `2-5`

- floor_proxy: 0.857
- best_proxy: 0.929
- arm: `ga_mask_r_low_2.5`
- stage6_mIoU: 0.899
- anchor_mIoU: 0.884
- verdict: mIoU rise

Rules:

- K_height+K_height: 1100.0, 1120.0 did not rise.
- crop_taper_mm: 650.0 did not rise.
- mask_r_low: kept through 2.5.
- minLineLength_oblique: 120 did not rise.
- minLineLength_oblique+depth_threshold_high: 120, 0.01 did not rise.
- minLineLength_oblique+proud_residual_mm: 120, 32.0 did not rise.
- smoothing_window_size+AB_height: 4, 1200.0 did not rise.


## continuous

### subset `3-10`

- floor_proxy: 0.846
- best_proxy: 0.846
- arm: `baseline`
- stage6_mIoU: 0.853
- anchor_mIoU: 0.853
- verdict: no confirmed mIoU rise

Rules:

- AB_height+proud_residual_mm: 1200.0, 22.0 did not rise.
- mask_r_high+mask_r_low: 2.97, 2.86 did not rise.
- mask_r_high+mask_r_low+depth_threshold_low: 2.97, 2.86, 0.009 did not rise.
- mask_r_high+mask_r_low+depth_threshold_low+upsampling_stage3_target_distance: 2.94, 2.86, 0.009, 0.019 did not rise.
- mask_r_high+mask_r_low+smoothing_window_size: 2.97, 2.86, 1 did not rise.

### subset `3-2`

- floor_proxy: 0.802
- best_proxy: 0.810
- arm: `ga_angle_6.27`
- stage6_mIoU: 0.634
- anchor_mIoU: 0.631
- verdict: mIoU rise

Rules:

- K_height: 840.0 did not rise.
- angle: kept through 6.27.
- crop_taper_mm+template_scale: 400.0, 0.99 did not rise.
- depth_threshold_high+AB_height: 0.014, 1200.0 did not rise.
- template_scale: 0.99 did not rise.

### subset `3-3`

- floor_proxy: 0.997
- best_proxy: 0.997
- arm: `baseline`
- stage6_mIoU: 0.808
- anchor_mIoU: 0.808
- verdict: no confirmed mIoU rise

Rules:

- depth_threshold_low+upsampling_stage3_target_distance: 0.008, 0.019 did not rise.
- depth_threshold_low+upsampling_stage3_target_distance+window_size: 0.008, 0.019, 8 did not rise.
- upsampling_stage3_target_distance: 0.019 did not rise.
- upsampling_stage3_target_distance+dark_lining_below: 0.019, -1440.0 did not rise.

### subset `3-4`

- floor_proxy: 0.644
- best_proxy: 0.681
- arm: `ga_mask_r_low_2.88`
- stage6_mIoU: 0.629
- anchor_mIoU: 0.622
- verdict: mIoU rise

Rules:

- K_height: kept through 800.0.
- depth_threshold_high: 0.015 did not rise.
- grad_threshold: kept through 0.19.
- grad_threshold+maxLineGap_oblique+proud_radius_m: 0.2, 20, 0.14 did not rise.
- grad_threshold+proud_radius_m: 0.2, 0.14 did not rise.
- mask_r_high+depth_threshold_low: kept through 3.02, 0.011.
- mask_r_low: kept through 2.88, 2.81 did not rise; do not step further.
- minLineLength_oblique+depth_threshold_high: 60, 0.006 did not rise.

### subset `3-5`

- floor_proxy: 0.587
- best_proxy: 0.587
- arm: `baseline`
- stage6_mIoU: 0.588
- anchor_mIoU: 0.588
- verdict: no confirmed mIoU rise

Rules:

- AB_height+AB_height: 1200.0, 1200.0 did not rise.
- hough_threshold_oblique+crop_taper_mm: 25, 550.0 did not rise.
- smoothing_window_size: 1 did not rise.

### subset `3-6`

- floor_proxy: 0.790
- best_proxy: 0.790
- arm: `baseline`
- stage6_mIoU: 0.836
- anchor_mIoU: 0.836
- verdict: no confirmed mIoU rise

Rules:

- AB_height: 1200.0 did not rise.
- AB_height+AB_height: 1180.0, 1200.0 did not rise.
- AB_height+depth_threshold_low+AB_height: 1200.0, 0.008, 1200.0 did not rise.
- smoothing_window_size+hough_threshold_oblique+AB_height: 4, 25, 1200.0 did not rise.

### subset `3-7`

- floor_proxy: 0.950
- best_proxy: 0.961
- arm: `ga_AB_height_1200.0_maxLineGap_oblique_25_angle_6.27`
- stage6_mIoU: 0.847
- anchor_mIoU: 0.845
- verdict: mIoU rise

Rules:

- AB_height: 1200.0 did not rise.
- AB_height+maxLineGap_oblique+angle: kept through 1200.0, 25, 6.27.
- dark_lining_below: -1360.0 did not rise.
- grad_threshold: 0.19 did not rise.
- mask_r_high+maxLineGap_oblique: 2.97, 25 did not rise.
- smoothing_window_size: 1 did not rise.

### subset `3-8`

- floor_proxy: 0.697
- best_proxy: 0.708
- arm: `ga_grad_threshold_0.19`
- stage6_mIoU: 0.724
- anchor_mIoU: 0.723
- verdict: mIoU rise

Rules:

- AB_height+crop_taper_mm: 1200.0, 400.0 did not rise.
- K_height: kept through 800.0.
- grad_threshold: kept through 0.19.
- mask_r_high: 2.96 did not rise.
- maxLineGap_oblique+dark_lining_below: 35, -1640.0 did not rise.
- upsampling_stage3_target_distance: 0.024 did not rise.
- window_size: 12 did not rise.

### subset `3-9`

- floor_proxy: 0.903
- best_proxy: 0.903
- arm: `baseline`
- stage6_mIoU: 0.820
- anchor_mIoU: 0.820
- verdict: no confirmed mIoU rise

Rules:

- dark_lining_below: -1400.0 did not rise.
- mask_r_high+angle: 2.96, 6.34 did not rise.
- mask_r_high+mask_r_low+angle: 2.96, 2.81, 6.34 did not rise.


## complex

### subset `4-1`

- floor_proxy: 0.855
- best_proxy: 0.855
- arm: `baseline`
- stage6_mIoU: 0.741
- anchor_mIoU: 0.741
- verdict: no confirmed mIoU rise

Rules:

- AB_height+K_height: 1200.0, 1180.0 did not rise.
- K_height+proud_residual_mm: 1200.0, 22.0 did not rise.
- depth_threshold_low: 0.01 did not rise.

### subset `4-2`

- floor_proxy: 0.830
- best_proxy: 0.830
- arm: `baseline`
- stage6_mIoU: 0.787
- anchor_mIoU: 0.787
- verdict: no confirmed mIoU rise

Rules:

- AB_height+maxLineGap_oblique+K_height: 1200.0, 45, 1200.0 did not rise.
- depth_threshold_low: 0.01 did not rise.
- mask_r_high: 3.86 did not rise.
- mask_r_high+depth_threshold_high: 3.86, 0.015 did not rise.

### subset `4-3`

- floor_proxy: 0.769
- best_proxy: 0.770
- arm: `ga_mask_r_low_3.68_template_scale_1.0`
- stage6_mIoU: 0.554
- anchor_mIoU: 0.554
- verdict: trap (proxy rose, mIoU did not beat expert anchor)

Rules:

- hough_threshold_oblique+dark_lining_below+template_scale: 30, -1360.0, 0.97 did not rise.
- mask_r_low+template_scale: kept through 3.68, 1.0.
- upsampling_stage3_target_distance+crop_taper_mm: 0.02, 1050.0 did not rise.
- window_size: 8 did not rise.
- window_size+K_height: 8, 1200.0 did not rise.
- window_size+crop_taper_mm: 8, 800.0 did not rise.

### subset `4-4`

- floor_proxy: 0.824
- best_proxy: 0.828
- arm: `ga_K_height_1200.0_maxLineGap_oblique_75_proud_residual_mm_24.0`
- stage6_mIoU: 0.821
- anchor_mIoU: 0.784
- verdict: mIoU rise

Rules:

- AB_height: 1200.0 did not rise.
- AB_height+binary_threshold+depth_threshold_low+template_scale: 1200.0, 80, 0.008, 1.05 did not rise.
- K_height+maxLineGap_oblique+proud_residual_mm: kept through 1200.0, 75, 24.0.
- depth_threshold_high+crop_taper_mm: 0.009, 1200.0 did not rise.
- proud_residual_mm: 24.0 did not rise.

### subset `4-5`

- floor_proxy: 0.813
- best_proxy: 0.813
- arm: `baseline`
- stage6_mIoU: 0.808
- anchor_mIoU: 0.808
- verdict: no confirmed mIoU rise

Rules:

- K_height+maxLineGap_oblique+minLineLength_oblique+dark_lining_below: 1200.0, 65, 90, -1440.0 did not rise.
- depth_threshold_high: 0.011 did not rise.
- maxLineGap_oblique+dark_lining_below: 65, -1440.0 did not rise.
- maxLineGap_oblique+minLineLength_oblique+depth_threshold_low+dark_lining_below: 65, 90, 0.01, -1440.0 did not rise.
- minLineLength_oblique: 90 did not rise.

### subset `5-2`

- floor_proxy: 0.890
- best_proxy: 0.890
- arm: `baseline`
- stage6_mIoU: 0.793
- anchor_mIoU: 0.793
- verdict: no confirmed mIoU rise

Rules:

- depth_threshold_low: 0.008 did not rise.
- grad_threshold: 0.19 did not rise.
- proud_residual_mm: 22.0 did not rise.

### subset `5-3`

- floor_proxy: 0.866
- best_proxy: 0.866
- arm: `baseline`
- stage6_mIoU: 0.762
- anchor_mIoU: 0.762
- verdict: no confirmed mIoU rise

Rules:

- depth_threshold_high+angle+proud_radius_m: 0.009, 9.55, 0.16 did not rise.

### subset `5-4`

- floor_proxy: 0.919
- best_proxy: 0.921
- arm: `ga_mask_r_low_3.61_AB_height_1200.0_proud_radius_m_0.16`
- stage6_mIoU: 0.760
- anchor_mIoU: 0.760
- verdict: trap (proxy rose, mIoU did not beat expert anchor)

Rules:

- mask_r_high: 3.84 did not rise.
- mask_r_low+AB_height+proud_radius_m: kept through 3.61, 1200.0, 0.16.

### subset `5-5`

- floor_proxy: 0.914
- best_proxy: 0.922
- arm: `ga_maxLineGap_oblique_65`
- stage6_mIoU: 0.794
- anchor_mIoU: 0.775
- verdict: mIoU rise

Rules:

- AB_height+crop_taper_mm+dark_lining_below: 1200.0, 1050.0, -1400.0 did not rise.
- K_height+angle: 1200.0, 9.92 did not rise.
- depth_threshold_low: 0.008 did not rise.
- mask_r_low: kept through 3.67, 3.69 did not rise; do not step further.
- maxLineGap_oblique: kept through 65.
- maxLineGap_oblique+AB_height: 65, 1200.0 did not rise.
- smoothing_window_size+AB_height+maxLineGap_oblique+AB_height: 8, 1200.0, 65, 1200.0 did not rise.
