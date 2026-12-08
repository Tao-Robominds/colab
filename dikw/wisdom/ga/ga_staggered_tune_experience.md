# GA staggered tune experience (audit)

Status: distilled GA proxy audit for family staggered. Not loaded by propose.
Scores are compact proxy, not ground-truth mIoU.
Floor mIoU is the expert anchor.

## subset `1-2`

- tip arm=`ga_K_height_1060.0_template_scale_1.02` proxy=0.971
- stage6_mIoU=0.780 anchor_mIoU=0.774
- confirmed: stage-6 mIoU beat expert anchor
- rule: K_height+AB_height: 1020.0, 1200.0 did not rise.
- rule: K_height+template_scale: kept through 1060.0, 1.02.
- rule: angle+crop_taper_mm: 7.44, 500.0 did not rise.
- rule: mask_r_low: 2.5 did not rise.
- rule: mask_r_low+hough_threshold_oblique+upsampling_stage3_target_distance+angle: 2.5, 40, 0.012, 7.44 did not rise.
- rule: mask_r_low+upsampling_stage3_target_distance: 2.5, 0.012 did not rise.
- rule: maxLineGap_oblique: kept through 45.
- rule: template_scale: kept through 1.03.
- rule: upsampling_stage3_target_distance+AB_height: 0.014, 1200.0 did not rise.

## subset `1-3`

- tip arm=`ga_mask_r_low_2.5` proxy=0.951
- stage6_mIoU=0.867 anchor_mIoU=0.863
- confirmed: stage-6 mIoU beat expert anchor
- rule: angle+dark_lining_below: 7.44, -1360.0 did not rise.
- rule: dark_lining_below: -1440.0 did not rise.
- rule: grad_threshold+angle+dark_lining_below: 0.16, 7.44, -1440.0 did not rise.
- rule: hough_threshold_oblique+angle: 45, 7.44 did not rise.
- rule: mask_r_high: kept through 2.82.
- rule: mask_r_low: kept through 2.5.
- rule: maxLineGap_oblique+angle+crop_taper_mm: kept through 25, 7.37, 650.0.
- rule: maxLineGap_oblique+upsampling_stage3_target_distance: 30, 0.017 did not rise.
- rule: proud_residual_mm: 28.0 did not rise.
- rule: window_size: 12 did not rise.

## subset `1-4`

- tip arm=`baseline` proxy=0.865
- stage6_mIoU=0.597 anchor_mIoU=0.597
- rule: AB_height: 1200.0 did not rise.
- rule: K_height+template_scale: 1100.0, 1.01 did not rise.
- rule: minLineLength_oblique+AB_height: 90, 1200.0 did not rise.

## subset `1-5`

- tip arm=`baseline` proxy=0.915
- stage6_mIoU=0.690 anchor_mIoU=0.690
- rule: depth_threshold_high: 0.013 did not rise.
- rule: mask_r_high+hough_threshold_oblique: 2.74, 45 did not rise.
- rule: mask_r_high+hough_threshold_oblique+upsampling_stage3_target_distance: 2.74, 45, 0.011 did not rise.
- rule: mask_r_low+binary_threshold+depth_threshold_high: 2.5, 80, 0.017 did not rise.

## subset `2-1`

- tip arm=`ga_smoothing_window_size_1_minLineLength_oblique_110` proxy=0.904
- stage6_mIoU=0.822 anchor_mIoU=0.870
- trap: proxy rose without mIoU rise over anchor
- rule: AB_height: 1200.0 did not rise.
- rule: AB_height+K_height: 1200.0, 1100.0 did not rise.
- rule: angle: 7.3 did not rise.
- rule: binary_threshold+crop_taper_mm: kept through 80, 400.0.
- rule: depth_threshold_high+angle: 0.017, 7.6 did not rise.
- rule: mask_r_high: 2.78 did not rise.
- rule: smoothing_window_size: kept through 4.
- rule: smoothing_window_size+minLineLength_oblique: kept through 1, 110.
- rule: template_scale: kept through 1.04.

## subset `2-2`

- tip arm=`ga_maxLineGap_oblique_35` proxy=0.952
- stage6_mIoU=0.845 anchor_mIoU=0.672
- confirmed: stage-6 mIoU beat expert anchor
- rule: depth_threshold_low+crop_taper_mm: 0.006, 650.0 did not rise.
- rule: maxLineGap_oblique: kept through 35.
- rule: smoothing_window_size: 4 did not rise.
- rule: upsampling_stage3_target_distance: 0.016 did not rise.

## subset `2-3`

- tip arm=`baseline` proxy=0.961
- stage6_mIoU=0.799 anchor_mIoU=0.799
- rule: binary_threshold+hough_threshold_oblique+maxLineGap_oblique+K_height+dark_lining_below: 80, 45, 35, 1120.0, -1640.0 did not rise.
- rule: depth_threshold_low: 0.007 did not rise.

## subset `2-4`

- tip arm=`baseline` proxy=0.924
- stage6_mIoU=0.834 anchor_mIoU=0.834
- rule: K_height: 1020.0 did not rise.
- rule: depth_threshold_high: 0.012 did not rise.
- rule: mask_r_low+depth_threshold_high: 2.5, 0.012 did not rise.
- rule: upsampling_stage3_target_distance: 0.016 did not rise.

## subset `2-5`

- tip arm=`ga_mask_r_low_2.5` proxy=0.929
- stage6_mIoU=0.899 anchor_mIoU=0.884
- confirmed: stage-6 mIoU beat expert anchor
- rule: K_height+K_height: 1100.0, 1120.0 did not rise.
- rule: crop_taper_mm: 650.0 did not rise.
- rule: mask_r_low: kept through 2.5.
- rule: minLineLength_oblique: 120 did not rise.
- rule: minLineLength_oblique+depth_threshold_high: 120, 0.01 did not rise.
- rule: minLineLength_oblique+proud_residual_mm: 120, 32.0 did not rise.
- rule: smoothing_window_size+AB_height: 4, 1200.0 did not rise.
