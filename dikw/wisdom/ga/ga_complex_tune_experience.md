# GA complex tune experience (audit)

Status: distilled GA proxy audit for family complex. Not loaded by propose.
Scores are compact proxy, not ground-truth mIoU.
Floor mIoU is the expert anchor.

## subset `4-1`

- tip arm=`baseline` proxy=0.855
- stage6_mIoU=0.741 anchor_mIoU=0.741
- rule: AB_height+K_height: 1200.0, 1180.0 did not rise.
- rule: K_height+proud_residual_mm: 1200.0, 22.0 did not rise.
- rule: depth_threshold_low: 0.01 did not rise.

## subset `4-2`

- tip arm=`baseline` proxy=0.830
- stage6_mIoU=0.787 anchor_mIoU=0.787
- rule: AB_height+maxLineGap_oblique+K_height: 1200.0, 45, 1200.0 did not rise.
- rule: depth_threshold_low: 0.01 did not rise.
- rule: mask_r_high: 3.86 did not rise.
- rule: mask_r_high+depth_threshold_high: 3.86, 0.015 did not rise.

## subset `4-3`

- tip arm=`ga_mask_r_low_3.68_template_scale_1.0` proxy=0.770
- stage6_mIoU=0.554 anchor_mIoU=0.554
- trap: proxy rose without mIoU rise over anchor
- rule: hough_threshold_oblique+dark_lining_below+template_scale: 30, -1360.0, 0.97 did not rise.
- rule: mask_r_low+template_scale: kept through 3.68, 1.0.
- rule: upsampling_stage3_target_distance+crop_taper_mm: 0.02, 1050.0 did not rise.
- rule: window_size: 8 did not rise.
- rule: window_size+K_height: 8, 1200.0 did not rise.
- rule: window_size+crop_taper_mm: 8, 800.0 did not rise.

## subset `4-4`

- tip arm=`ga_K_height_1200.0_maxLineGap_oblique_75_proud_residual_mm_24.0` proxy=0.828
- stage6_mIoU=0.821 anchor_mIoU=0.784
- confirmed: stage-6 mIoU beat expert anchor
- rule: AB_height: 1200.0 did not rise.
- rule: AB_height+binary_threshold+depth_threshold_low+template_scale: 1200.0, 80, 0.008, 1.05 did not rise.
- rule: K_height+maxLineGap_oblique+proud_residual_mm: kept through 1200.0, 75, 24.0.
- rule: depth_threshold_high+crop_taper_mm: 0.009, 1200.0 did not rise.
- rule: proud_residual_mm: 24.0 did not rise.

## subset `4-5`

- tip arm=`baseline` proxy=0.813
- stage6_mIoU=0.808 anchor_mIoU=0.808
- rule: K_height+maxLineGap_oblique+minLineLength_oblique+dark_lining_below: 1200.0, 65, 90, -1440.0 did not rise.
- rule: depth_threshold_high: 0.011 did not rise.
- rule: maxLineGap_oblique+dark_lining_below: 65, -1440.0 did not rise.
- rule: maxLineGap_oblique+minLineLength_oblique+depth_threshold_low+dark_lining_below: 65, 90, 0.01, -1440.0 did not rise.
- rule: minLineLength_oblique: 90 did not rise.

## subset `5-2`

- tip arm=`baseline` proxy=0.890
- stage6_mIoU=0.793 anchor_mIoU=0.793
- rule: depth_threshold_low: 0.008 did not rise.
- rule: grad_threshold: 0.19 did not rise.
- rule: proud_residual_mm: 22.0 did not rise.

## subset `5-3`

- tip arm=`baseline` proxy=0.866
- stage6_mIoU=0.762 anchor_mIoU=0.762
- rule: depth_threshold_high+angle+proud_radius_m: 0.009, 9.55, 0.16 did not rise.

## subset `5-4`

- tip arm=`ga_mask_r_low_3.61_AB_height_1200.0_proud_radius_m_0.16` proxy=0.921
- stage6_mIoU=0.760 anchor_mIoU=0.760
- trap: proxy rose without mIoU rise over anchor
- rule: mask_r_high: 3.84 did not rise.
- rule: mask_r_low+AB_height+proud_radius_m: kept through 3.61, 1200.0, 0.16.

## subset `5-5`

- tip arm=`ga_maxLineGap_oblique_65` proxy=0.922
- stage6_mIoU=0.794 anchor_mIoU=0.775
- confirmed: stage-6 mIoU beat expert anchor
- rule: AB_height+crop_taper_mm+dark_lining_below: 1200.0, 1050.0, -1400.0 did not rise.
- rule: K_height+angle: 1200.0, 9.92 did not rise.
- rule: depth_threshold_low: 0.008 did not rise.
- rule: mask_r_low: kept through 3.67, 3.69 did not rise; do not step further.
- rule: maxLineGap_oblique: kept through 65.
- rule: maxLineGap_oblique+AB_height: 65, 1200.0 did not rise.
- rule: smoothing_window_size+AB_height+maxLineGap_oblique+AB_height: 8, 1200.0, 65, 1200.0 did not rise.
