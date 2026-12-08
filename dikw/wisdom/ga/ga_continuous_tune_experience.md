# GA continuous tune experience (audit)

Status: distilled GA proxy audit for family continuous. Not loaded by propose.
Scores are compact proxy, not ground-truth mIoU.
Floor mIoU is the expert anchor.

## subset `3-10`

- tip arm=`baseline` proxy=0.846
- stage6_mIoU=0.853 anchor_mIoU=0.853
- rule: AB_height+proud_residual_mm: 1200.0, 22.0 did not rise.
- rule: mask_r_high+mask_r_low: 2.97, 2.86 did not rise.
- rule: mask_r_high+mask_r_low+depth_threshold_low: 2.97, 2.86, 0.009 did not rise.
- rule: mask_r_high+mask_r_low+depth_threshold_low+upsampling_stage3_target_distance: 2.94, 2.86, 0.009, 0.019 did not rise.
- rule: mask_r_high+mask_r_low+smoothing_window_size: 2.97, 2.86, 1 did not rise.

## subset `3-2`

- tip arm=`ga_angle_6.27` proxy=0.810
- stage6_mIoU=0.634 anchor_mIoU=0.631
- confirmed: stage-6 mIoU beat expert anchor
- rule: K_height: 840.0 did not rise.
- rule: angle: kept through 6.27.
- rule: crop_taper_mm+template_scale: 400.0, 0.99 did not rise.
- rule: depth_threshold_high+AB_height: 0.014, 1200.0 did not rise.
- rule: template_scale: 0.99 did not rise.

## subset `3-3`

- tip arm=`baseline` proxy=0.997
- stage6_mIoU=0.808 anchor_mIoU=0.808
- rule: depth_threshold_low+upsampling_stage3_target_distance: 0.008, 0.019 did not rise.
- rule: depth_threshold_low+upsampling_stage3_target_distance+window_size: 0.008, 0.019, 8 did not rise.
- rule: upsampling_stage3_target_distance: 0.019 did not rise.
- rule: upsampling_stage3_target_distance+dark_lining_below: 0.019, -1440.0 did not rise.

## subset `3-4`

- tip arm=`ga_mask_r_low_2.88` proxy=0.681
- stage6_mIoU=0.629 anchor_mIoU=0.622
- confirmed: stage-6 mIoU beat expert anchor
- rule: K_height: kept through 800.0.
- rule: depth_threshold_high: 0.015 did not rise.
- rule: grad_threshold: kept through 0.19.
- rule: grad_threshold+maxLineGap_oblique+proud_radius_m: 0.2, 20, 0.14 did not rise.
- rule: grad_threshold+proud_radius_m: 0.2, 0.14 did not rise.
- rule: mask_r_high+depth_threshold_low: kept through 3.02, 0.011.
- rule: mask_r_low: kept through 2.88, 2.81 did not rise; do not step further.
- rule: minLineLength_oblique+depth_threshold_high: 60, 0.006 did not rise.

## subset `3-5`

- tip arm=`baseline` proxy=0.587
- stage6_mIoU=0.588 anchor_mIoU=0.588
- rule: AB_height+AB_height: 1200.0, 1200.0 did not rise.
- rule: hough_threshold_oblique+crop_taper_mm: 25, 550.0 did not rise.
- rule: smoothing_window_size: 1 did not rise.

## subset `3-6`

- tip arm=`baseline` proxy=0.790
- stage6_mIoU=0.836 anchor_mIoU=0.836
- rule: AB_height: 1200.0 did not rise.
- rule: AB_height+AB_height: 1180.0, 1200.0 did not rise.
- rule: AB_height+depth_threshold_low+AB_height: 1200.0, 0.008, 1200.0 did not rise.
- rule: smoothing_window_size+hough_threshold_oblique+AB_height: 4, 25, 1200.0 did not rise.

## subset `3-7`

- tip arm=`ga_AB_height_1200.0_maxLineGap_oblique_25_angle_6.27` proxy=0.961
- stage6_mIoU=0.847 anchor_mIoU=0.845
- confirmed: stage-6 mIoU beat expert anchor
- rule: AB_height: 1200.0 did not rise.
- rule: AB_height+maxLineGap_oblique+angle: kept through 1200.0, 25, 6.27.
- rule: dark_lining_below: -1360.0 did not rise.
- rule: grad_threshold: 0.19 did not rise.
- rule: mask_r_high+maxLineGap_oblique: 2.97, 25 did not rise.
- rule: smoothing_window_size: 1 did not rise.

## subset `3-8`

- tip arm=`ga_grad_threshold_0.19` proxy=0.708
- stage6_mIoU=0.724 anchor_mIoU=0.723
- confirmed: stage-6 mIoU beat expert anchor
- rule: AB_height+crop_taper_mm: 1200.0, 400.0 did not rise.
- rule: K_height: kept through 800.0.
- rule: grad_threshold: kept through 0.19.
- rule: mask_r_high: 2.96 did not rise.
- rule: maxLineGap_oblique+dark_lining_below: 35, -1640.0 did not rise.
- rule: upsampling_stage3_target_distance: 0.024 did not rise.
- rule: window_size: 12 did not rise.

## subset `3-9`

- tip arm=`baseline` proxy=0.903
- stage6_mIoU=0.820 anchor_mIoU=0.820
- rule: dark_lining_below: -1400.0 did not rise.
- rule: mask_r_high+angle: 2.96, 6.34 did not rise.
- rule: mask_r_high+mask_r_low+angle: 2.96, 2.81, 6.34 did not rise.
