# Staggered tune experience (grok)

Model: `grok`.
Scan: `data/scans/1-1.txt`.
Arms: `data/development/1-1/grok/tune`.

Recorded from grok result JSON, prediction files, and stage params. The a13 → a44 → a45 lineage that cleared mean IoU 0.9 is listed first.

## a13_a08_proud_radius_007

Mechanism: Initial or base arm with knobs `{"AB_height": 3239.77, "K_height": 1120, "angle": 7.52, "mask_r_high": 2.78, "mask_r_low": 2.72, "mirror_k_geometry": true, "proud_radius_m": 0.07, "proud_residual_mm": 5, "template_scale": 1.0}`.

Observable signature: mean IoU 0.849; classes: Background 0.884, K-block 0.858, B1-block 0.868, A1-block 0.83, A2-block 0.725, A3-block 0.874, B2-block 0.902.

Intervention: overrides `{"AB_height": 3239.77, "K_height": 1120, "angle": 7.52, "mask_r_high": 2.78, "mask_r_low": 2.72, "mirror_k_geometry": true, "proud_radius_m": 0.07, "proud_residual_mm": 5, "template_scale": 1.0}`.

Applicability: scan `1-1`.

Predicted response: sealed predicted mean IoU 0.853 a08 is the best arm at 0.848, still 0.052 short of 0.9. a11 showed that widening the proud radius to 0.15 m cost 0.037 mIoU and added 20k spill, so I test the opposite direction at 0.07 m as the single change. The sample prior says mid mask, mirror and AB 3239.77 hold here, and a09, a10 and a12 confirmed a plateau on denoise and interpolation. That leaves the proud cut as the only lever with measured sensitivity on this scan. I expect a small gain at best. Reaching 0.9 in the 2 remaining runs is unlikely, and I record that now.

Falsifier: This arm's mean IoU 0.849 is not falsified by its own score versus its parent.

## a44_a13_ring2_b2theta

Mechanism: From parent `a13_a08_proud_radius_007`, apply knobs `{"AB_height": 3239.77, "K_height": 1120, "angle": 7.52, "mask_r_high": 2.78, "mask_r_low": 2.72, "mirror_k_geometry": true, "proud_radius_m": 0.07, "proud_residual_mm": 5.0, "ring_label_shifts": {"2": 1}, "ring_theta_split": {"at_or_above_label": 1, "below_label": 2, "ring": 2, "source_label": 6, "theta": 12.4}, "template_scale": 1.0}`.

Observable signature: parent `a13_a08_proud_radius_007` at 0.849; mean IoU 0.898; classes: Background 0.887, K-block 0.901, B1-block 0.933, A1-block 0.922, A2-block 0.806, A3-block 0.902, B2-block 0.934.

Intervention: overrides `{"AB_height": 3239.77, "K_height": 1120, "angle": 7.52, "mask_r_high": 2.78, "mask_r_low": 2.72, "mirror_k_geometry": true, "proud_radius_m": 0.07, "proud_residual_mm": 5.0, "ring_label_shifts": {"2": 1}, "ring_theta_split": {"at_or_above_label": 1, "below_label": 2, "ring": 2, "source_label": 6, "theta": 12.4}, "template_scale": 1.0}`.

Applicability: scan `1-1`, parent `a13_a08_proud_radius_007`.

Predicted response: sealed predicted mean IoU 0.899.

Falsifier: This arm's mean IoU 0.898 is not falsified by its own score versus its parent.

## a45_a44_intensity_m1400

Mechanism: From parent `a44_a13_ring2_b2theta`, apply knobs `{"AB_height": 3239.77, "K_height": 1120, "angle": 7.52, "dark_lining_below": -1400, "mask_r_high": 2.78, "mask_r_low": 2.72, "mirror_k_geometry": true, "proud_radius_m": 0.07, "proud_residual_mm": 5.0, "ring_label_shifts": {"2": 1}, "ring_theta_split": {"at_or_above_label": 1, "below_label": 2, "ring": 2, "source_label": 6, "theta": 12.4}, "template_scale": 1.0}`.

Observable signature: parent `a44_a13_ring2_b2theta` at 0.898; mean IoU 0.917; classes: Background 0.91, K-block 0.904, B1-block 0.931, A1-block 0.939, A2-block 0.88, A3-block 0.921, B2-block 0.935.

Intervention: overrides `{"AB_height": 3239.77, "K_height": 1120, "angle": 7.52, "dark_lining_below": -1400, "mask_r_high": 2.78, "mask_r_low": 2.72, "mirror_k_geometry": true, "proud_radius_m": 0.07, "proud_residual_mm": 5.0, "ring_label_shifts": {"2": 1}, "ring_theta_split": {"at_or_above_label": 1, "below_label": 2, "ring": 2, "source_label": 6, "theta": 12.4}, "template_scale": 1.0}`.

Applicability: scan `1-1`, parent `a44_a13_ring2_b2theta`.

Predicted response: sealed predicted mean IoU 0.917.

Falsifier: This arm's mean IoU 0.917 is not falsified by its own score versus its parent.

## a01_mirror_k

Mechanism: Initial or base arm with knobs `{"AB_height": 3239.77, "K_height": 1079.92, "angle": 7.52, "mask_r_high": 2.79, "mask_r_low": 2.32, "mirror_k_geometry": true}`.

Observable signature: mean IoU 0.796; classes: Background 0.803, K-block 0.797, B1-block 0.863, A1-block 0.79, A2-block 0.622, A3-block 0.815, B2-block 0.879.

Intervention: overrides `{"AB_height": 3239.77, "K_height": 1079.92, "angle": 7.52, "mask_r_high": 2.79, "mask_r_low": 2.32, "mirror_k_geometry": true}`.

Applicability: scan `1-1`.

Predicted response: sealed predicted mean IoU 0.797 This tests whether sample step 1 transfers to this scan. Mirror is the only change from the episode baseline. Baseline mIoU is 0.785, a 7-class mean that includes Background, so it sits 0.115 below target. K-block (0.716) and A2-block (0.624) are the weakest classes. On sample, the mirror raised K-block by 0.09 and mIoU by 0.014. I expect K-block above 0.78. If K-block stays near 0.72, the mirror does not transfer and I will not run another SAM search. The fail rule applies: any lining class that drops more than 0.02 below baseline fails the arm. A2-block is likely not a K-geometry problem, so I expect it to stay near 0.62. The 0.9 target will need a lever beyond the mirror. The proud replay is free to test later on any finished cloud.

Falsifier: This arm's mean IoU 0.796 is not falsified by its own score versus its parent.

## a02_proud_on_a01

Mechanism: Arm `a02_proud_on_a01` recorded with no override knobs in the result or param pack.

Observable signature: mean IoU 0.81; classes: Background 0.838, K-block 0.807, B1-block 0.872, A1-block 0.799, A2-block 0.636, A3-block 0.826, B2-block 0.892.

Intervention: overrides `{}`.

Applicability: scan `1-1`.

Predicted response: sealed predicted mean IoU 0.799 The mirror prediction held (0.796 predicted 0.797), and K-block left 0.78, so step 1 applies to this scan. The proud replay does not count against the budget, so test step 7 on the a01 cloud before spending another full run. On sample the proud cut added +0.003. The main gap to 0.9 here is A2-block at 0.622 and K-block at 0.797, which the cut is unlikely to close. This replay therefore mainly tests whether the proud lever transfers and how far it reduces spill. Guard: each lining class must stay within 0.02 of baseline. A1-block is already at 0.790 against 0.799, so watch it.

Falsifier: This arm's mean IoU 0.81 is not falsified by its own score versus its parent.

## a03_template_scale_103

Mechanism: Initial or base arm with knobs `{"AB_height": 3239.77, "K_height": 1079.92, "angle": 7.52, "mask_r_high": 2.79, "mask_r_low": 2.32, "mirror_k_geometry": true, "template_scale": 1.03}`.

Observable signature: mean IoU 0.774; classes: Background 0.813, K-block 0.757, B1-block 0.844, A1-block 0.759, A2-block 0.588, A3-block 0.796, B2-block 0.859.

Intervention: overrides `{"AB_height": 3239.77, "K_height": 1079.92, "angle": 7.52, "mask_r_high": 2.79, "mask_r_low": 2.32, "mirror_k_geometry": true, "template_scale": 1.03}`.

Applicability: scan `1-1`.

Predicted response: sealed predicted mean IoU 0.8 Mirror held on a01 (0.796, K-block 0.797), but A2-block (0.624) is far below the sample scan's pattern, so the sample prior's A2 behaviour does not carry over. Test one lever on a01: template_scale 1.03, the opposite direction to the failed 0.97 shrink on sample. Predict a small A2 or A1 gain, with no lining class dropping more than 0.02 and spill roughly unchanged.

Falsifier: This arm's mean IoU 0.774 is not falsified by its own score versus its parent.

## a04_scale097_mirror_proud

Mechanism: Initial or base arm with knobs `{"AB_height": 3239.77, "K_height": 1079.92, "angle": 7.52, "mask_r_high": 2.79, "mask_r_low": 2.32, "mirror_k_geometry": true, "proud_radius_m": 0.1, "proud_residual_mm": 5, "template_scale": 0.97}`.

Observable signature: mean IoU 0.8; classes: Background 0.792, K-block 0.821, B1-block 0.871, A1-block 0.783, A2-block 0.635, A3-block 0.824, B2-block 0.875.

Intervention: overrides `{"AB_height": 3239.77, "K_height": 1079.92, "angle": 7.52, "mask_r_high": 2.79, "mask_r_low": 2.32, "mirror_k_geometry": true, "proud_radius_m": 0.1, "proud_residual_mm": 5, "template_scale": 0.97}`.

Applicability: scan `1-1`.

Predicted response: sealed predicted mean IoU 0.825 a03 showed template_scale 1.03 hurts A1 and A2 (mIoU 0.796 to 0.774). I test the opposite direction on this scan, even though the sample prior (t26, scale 0.97) failed there. Mirror and the 5 mm proud cut at 10 cm are kept on, since both held in a01 and a02. This is the sample-fit prior, tested here for the first time. Falsifier: any lining class more than 0.02 below baseline, or mIoU at or below 0.81, rejects the lever.

Falsifier: This arm's mean IoU 0.8 is not falsified by its own score versus its parent.

## a05_proud3_on_a01

Mechanism: Initial or base arm with knobs `{"proud_radius_m": 0.1, "proud_residual_mm": 3}`.

Observable signature: mean IoU 0.778; classes: Background 0.784, K-block 0.773, B1-block 0.837, A1-block 0.775, A2-block 0.619, A3-block 0.8, B2-block 0.859.

Intervention: overrides `{"proud_radius_m": 0.1, "proud_residual_mm": 3}`.

Applicability: scan `1-1`.

Predicted response: sealed predicted mean IoU 0.812 Proud cut is the only lever that has helped on this scan so far (a02: +0.014 mIoU, spill -30k, guard held). Replays are free, so test a tighter 3 mm residual on the a01 cloud before spending a full run. The sample prior only says the 5 mm relative cut applies, so this checks whether a tighter cut gains more or starts removing true lining. Stop if any lining class falls more than 0.02 below the episode baseline (A1 under 0.779, A2 under 0.604).

Falsifier: This arm's mean IoU 0.778 is not falsified by its own score versus its parent.

## a06_mid_mask_mirror_proud

Mechanism: Initial or base arm with knobs `{"AB_height": 3239.77, "K_height": 1079.92, "angle": 7.52, "mask_r_high": 2.78, "mask_r_low": 2.72, "mirror_k_geometry": true, "proud_radius_m": 0.1, "proud_residual_mm": 5}`.

Observable signature: mean IoU 0.846; classes: Background 0.887, K-block 0.849, B1-block 0.871, A1-block 0.829, A2-block 0.718, A3-block 0.867, B2-block 0.901.

Intervention: overrides `{"AB_height": 3239.77, "K_height": 1079.92, "angle": 7.52, "mask_r_high": 2.78, "mask_r_low": 2.72, "mirror_k_geometry": true, "proud_radius_m": 0.1, "proud_residual_mm": 5}`.

Applicability: scan `1-1`.

Predicted response: sealed predicted mean IoU 0.815 a02 (mirror on, 5 mm proud cut) is the best arm at 0.810 and holds every lining guard. a03 and a04 show the template scale levers fail on this scan, and a05 shows a tighter proud cut breaks the guard. The one untested lever is the denoise mask. This run keeps a02 fixed and changes only the radial mask to the mid band (2.72 to 2.78) that the sample prior found best. The sample fit does not see the mask, so I treat this as a test of whether the step transfers. I expect a small gain at most. A2-block at 0.636 is the weakest class and the main gap to 0.9. If A2-block does not move, I will stop the mask search and look at A2 and A1 separately.

Falsifier: This arm's mean IoU 0.846 is not falsified by its own score versus its parent.

## a07_mid_mask_proud5_kh1120

Mechanism: Initial or base arm with knobs `{"AB_height": 3239.77, "K_height": 1120, "angle": 7.52, "mask_r_high": 2.78, "mask_r_low": 2.72, "mirror_k_geometry": true, "proud_radius_m": 0.1, "proud_residual_mm": 5}`.

Observable signature: mean IoU 0.848; classes: Background 0.883, K-block 0.853, B1-block 0.867, A1-block 0.832, A2-block 0.724, A3-block 0.873, B2-block 0.902.

Intervention: overrides `{"AB_height": 3239.77, "K_height": 1120, "angle": 7.52, "mask_r_high": 2.78, "mask_r_low": 2.72, "mirror_k_geometry": true, "proud_radius_m": 0.1, "proud_residual_mm": 5}`.

Applicability: scan `1-1`.

Predicted response: sealed predicted mean IoU 0.852 a06 raised mean IoU from 0.810 to 0.846 and every lining class rose, so I keep its mirror, 5 mm proud cut at 10 cm and mid radial mask. I add one new knob, K_height 1120. Sample t09 moved little with it, so this tests whether the sample's local-search plateau applies to this scan. Template scale stays at default because a03 and a04 both failed. AB height and angle stay fixed. This is a prior test, not an expected jump to 0.9.

Falsifier: This arm's mean IoU 0.848 is not falsified by its own score versus its parent.

## a08_mid_mask_proud5_kh1120_ab3239_scale100

Mechanism: Initial or base arm with knobs `{"AB_height": 3239.77, "K_height": 1120, "angle": 7.52, "mask_r_high": 2.78, "mask_r_low": 2.72, "mirror_k_geometry": true, "proud_radius_m": 0.1, "proud_residual_mm": 5, "template_scale": 1.0}`.

Observable signature: mean IoU 0.848; classes: Background 0.883, K-block 0.863, B1-block 0.867, A1-block 0.832, A2-block 0.719, A3-block 0.874, B2-block 0.902.

Intervention: overrides `{"AB_height": 3239.77, "K_height": 1120, "angle": 7.52, "mask_r_high": 2.78, "mask_r_low": 2.72, "mirror_k_geometry": true, "proud_radius_m": 0.1, "proud_residual_mm": 5, "template_scale": 1.0}`.

Applicability: scan `1-1`.

Predicted response: sealed predicted mean IoU 0.86 a07 is the best arm at 0.848 and passes guards. Mid mask and 5 mm proud cut carry most of the gain. Gaps to 0.9 are A2 (0.724), A1 (0.832), and K-block (0.853). Template scale 1.03 and 0.97 both lost class IoU on this scan, so keep scale at 1.0. The sample prior says the local SAM search is flat, so skip it. Test the one untried lever that the sample fit did not cover: a larger window_size in enhancing with outlier interpolation on, aimed at A2 noise. Keep mirror_k_geometry on, K_height 1120, mask 2.72-2.78, and proud_residual_mm 5 and proud_radius_m 0.10.

Falsifier: This arm's mean IoU 0.848 is not falsified by its own score versus its parent.

## a09_a08_outlier_interp

Mechanism: Initial or base arm with knobs `{"AB_height": 3239.77, "K_height": 1120, "angle": 7.52, "mask_r_high": 2.78, "mask_r_low": 2.72, "mirror_k_geometry": true, "proud_residual_mm": 5, "template_scale": 1.0}`.

Observable signature: mean IoU 0.848; classes: Background 0.882, K-block 0.861, B1-block 0.868, A1-block 0.833, A2-block 0.716, A3-block 0.872, B2-block 0.901.

Intervention: overrides `{"AB_height": 3239.77, "K_height": 1120, "angle": 7.52, "mask_r_high": 2.78, "mask_r_low": 2.72, "mirror_k_geometry": true, "proud_residual_mm": 5, "template_scale": 1.0}`.

Applicability: scan `1-1`.

Predicted response: sealed predicted mean IoU 0.853 Local SAM knobs are exhausted: a07 and a08 plateau at 0.848 and the sample prior says they stay in a band. The enhancing stage is the untouched lever. A2-block (0.72) and A1-block (0.83) are the weakest classes, and residual spill (about 37k) points to noisy outlier points. The arm keeps the a08 config and turns on outlier interpolation only. If lining classes hold and spill falls, enhancing is a live lever. If not, the next arm tests window_size. The sample proxy does not see enhancing, so I do not apply it to this arm.

Falsifier: This arm's mean IoU 0.848 is not falsified by its own score versus its parent.

## a10_a08_mask_wide_270_280

Mechanism: Initial or base arm with knobs `{"AB_height": 3239.77, "K_height": 1120, "angle": 7.52, "mask_r_high": 2.8, "mask_r_low": 2.7, "mirror_k_geometry": true, "proud_residual_mm": 5, "template_scale": 1.0}`.

Observable signature: mean IoU 0.848; classes: Background 0.884, K-block 0.861, B1-block 0.867, A1-block 0.83, A2-block 0.721, A3-block 0.874, B2-block 0.901.

Intervention: overrides `{"AB_height": 3239.77, "K_height": 1120, "angle": 7.52, "mask_r_high": 2.8, "mask_r_low": 2.7, "mirror_k_geometry": true, "proud_residual_mm": 5, "template_scale": 1.0}`.

Applicability: scan `1-1`.

Predicted response: sealed predicted mean IoU 0.852 The mid mask gave the only large gain (a06, +0.046). The a07 to a09 local knobs plateau at 0.848. A2-block (0.72) and A1-block (0.83) are the weakest classes and have the most room. This arm brackets the sample mid mask (2.72-2.78) as 2.70-2.80 on the a08 stack, to test whether the mask optimum on this scan is wider. Lining classes must stay within 0.02 of baseline. A higher background IoU alone is not success.

Falsifier: This arm's mean IoU 0.848 is not falsified by its own score versus its parent.

## a11_a08_proud_radius_015

Mechanism: Initial or base arm with knobs `{"AB_height": 3239.77, "K_height": 1120, "angle": 7.52, "mask_r_high": 2.79, "mask_r_low": 2.32, "mirror_k_geometry": true, "proud_radius_m": 0.15, "proud_residual_mm": 5, "template_scale": 1.0}`.

Observable signature: mean IoU 0.811; classes: Background 0.827, K-block 0.816, B1-block 0.879, A1-block 0.796, A2-block 0.635, A3-block 0.833, B2-block 0.888.

Intervention: overrides `{"AB_height": 3239.77, "K_height": 1120, "angle": 7.52, "mask_r_high": 2.79, "mask_r_low": 2.32, "mirror_k_geometry": true, "proud_radius_m": 0.15, "proud_residual_mm": 5, "template_scale": 1.0}`.

Applicability: scan `1-1`.

Predicted response: sealed predicted mean IoU 0.852 Mirror, AB 3239.77, K_height 1120 and the mid mask are all held from a08. a07, a08, a09 and a10 all sit at 0.848, so the local SAM, outlier and mask-width levers are exhausted on this scan. This arm tests one untried lever: a larger proud neighbourhood (0.15 m instead of 0.10 m) at the same 5 mm residual. A wider window should flag more proud background points as spill without the 3 mm over-cut that failed in a05. Prediction is a small gain: spill is still 37k and A2-block is stuck near 0.72. 0.9 is unlikely from this step alone. The lining guard compares against the baseline, so a lining class dropping more than 0.02 fails the arm.

Falsifier: This arm's mean IoU 0.811 is not falsified by its own score versus its parent.

## a12_a08_smoothing_offset_m005

Mechanism: Initial or base arm with knobs `{"AB_height": 3239.77, "K_height": 1120, "angle": 7.52, "mask_r_high": 2.78, "mask_r_low": 2.72, "mirror_k_geometry": true, "proud_residual_mm": 5, "template_scale": 1.0}`.

Observable signature: mean IoU 0.847; classes: Background 0.883, K-block 0.862, B1-block 0.866, A1-block 0.827, A2-block 0.716, A3-block 0.871, B2-block 0.902.

Intervention: overrides `{"AB_height": 3239.77, "K_height": 1120, "angle": 7.52, "mask_r_high": 2.78, "mask_r_low": 2.72, "mirror_k_geometry": true, "proud_residual_mm": 5, "template_scale": 1.0}`.

Applicability: scan `1-1`.

Predicted response: sealed predicted mean IoU 0.846 Mean IoU is stuck at 0.848 across a07 to a10, so SAM knobs, outlier interpolation and mask width are exhausted on this scan. The sample prior says a raised smoothing_offset collapses mean IoU (0.731), so I test the opposite sign once on the a08 base. Sample-fit levels may not transfer, and a11 already showed the proud radius does not transfer. This tests whether denoise offset is a live lever here. Expect a small change at best, with a drop if the sample sign pattern is symmetric. A miss of 0.9 is likely, and I will record it.

Falsifier: This arm's mean IoU 0.847 is not falsified by its own score versus its parent.

## a14_ab3100

Mechanism: Initial or base arm with knobs `{"AB_height": 3100.0, "K_height": 1120, "angle": 7.52, "mask_r_high": 2.78, "mask_r_low": 2.72, "mirror_k_geometry": true, "proud_radius_m": 0.07, "proud_residual_mm": 5, "template_scale": 1.0}`.

Observable signature: mean IoU 0.804; classes: Background 0.895, K-block 0.821, B1-block 0.859, A1-block 0.778, A2-block 0.598, A3-block 0.784, B2-block 0.891.

Intervention: overrides `{"AB_height": 3100.0, "K_height": 1120, "angle": 7.52, "mask_r_high": 2.78, "mask_r_low": 2.72, "mirror_k_geometry": true, "proud_radius_m": 0.07, "proud_residual_mm": 5, "template_scale": 1.0}`.

Applicability: scan `1-1`.

Predicted response: sealed predicted mean IoU 0.87.

Falsifier: This arm's mean IoU 0.804 is not falsified by its own score versus its parent.

## a15_ab3400

Mechanism: Initial or base arm with knobs `{"AB_height": 3400.0, "K_height": 1120, "angle": 7.52, "mask_r_high": 2.78, "mask_r_low": 2.72, "mirror_k_geometry": true, "proud_radius_m": 0.07, "proud_residual_mm": 5, "template_scale": 1.0}`.

Observable signature: mean IoU 0.748; classes: Background 0.817, K-block 0.878, B1-block 0.833, A1-block 0.691, A2-block 0.371, A3-block 0.765, B2-block 0.883.

Intervention: overrides `{"AB_height": 3400.0, "K_height": 1120, "angle": 7.52, "mask_r_high": 2.78, "mask_r_low": 2.72, "mirror_k_geometry": true, "proud_radius_m": 0.07, "proud_residual_mm": 5, "template_scale": 1.0}`.

Applicability: scan `1-1`.

Predicted response: sealed predicted mean IoU 0.87.

Falsifier: This arm's mean IoU 0.748 is not falsified by its own score versus its parent.

## a16_angle_850

Mechanism: Initial or base arm with knobs `{"AB_height": 3239.77, "K_height": 1120, "angle": 8.5, "mask_r_high": 2.78, "mask_r_low": 2.72, "mirror_k_geometry": true, "proud_radius_m": 0.07, "proud_residual_mm": 5, "template_scale": 1.0}`.

Observable signature: mean IoU 0.848; classes: Background 0.883, K-block 0.856, B1-block 0.867, A1-block 0.832, A2-block 0.72, A3-block 0.872, B2-block 0.902.

Intervention: overrides `{"AB_height": 3239.77, "K_height": 1120, "angle": 8.5, "mask_r_high": 2.78, "mask_r_low": 2.72, "mirror_k_geometry": true, "proud_radius_m": 0.07, "proud_residual_mm": 5, "template_scale": 1.0}`.

Applicability: scan `1-1`.

Predicted response: sealed predicted mean IoU 0.86.

Falsifier: This arm's mean IoU 0.848 is not falsified by its own score versus its parent.

## a17_angle_650

Mechanism: Initial or base arm with knobs `{"AB_height": 3239.77, "K_height": 1120, "angle": 6.5, "mask_r_high": 2.78, "mask_r_low": 2.72, "mirror_k_geometry": true, "proud_radius_m": 0.07, "proud_residual_mm": 5, "template_scale": 1.0}`.

Observable signature: mean IoU 0.85; classes: Background 0.884, K-block 0.862, B1-block 0.868, A1-block 0.831, A2-block 0.727, A3-block 0.874, B2-block 0.902.

Intervention: overrides `{"AB_height": 3239.77, "K_height": 1120, "angle": 6.5, "mask_r_high": 2.78, "mask_r_low": 2.72, "mirror_k_geometry": true, "proud_radius_m": 0.07, "proud_residual_mm": 5, "template_scale": 1.0}`.

Applicability: scan `1-1`.

Predicted response: sealed predicted mean IoU 0.86.

Falsifier: This arm's mean IoU 0.85 is not falsified by its own score versus its parent.

## a18_width_1100

Mechanism: Initial or base arm with knobs `{"AB_height": 3239.77, "K_height": 1120, "angle": 6.5, "mask_r_high": 2.78, "mask_r_low": 2.72, "mirror_k_geometry": true, "proud_radius_m": 0.07, "proud_residual_mm": 5, "template_scale": 1.0}`.

Observable signature: mean IoU 0.848; classes: Background 0.887, K-block 0.854, B1-block 0.868, A1-block 0.828, A2-block 0.724, A3-block 0.874, B2-block 0.903.

Intervention: overrides `{"AB_height": 3239.77, "K_height": 1120, "angle": 6.5, "mask_r_high": 2.78, "mask_r_low": 2.72, "mirror_k_geometry": true, "proud_radius_m": 0.07, "proud_residual_mm": 5, "template_scale": 1.0}`.

Applicability: scan `1-1`.

Predicted response: sealed predicted mean IoU 0.87.

Falsifier: This arm's mean IoU 0.848 is not falsified by its own score versus its parent.

## a19_width_1300

Mechanism: Initial or base arm with knobs `{"AB_height": 3239.77, "K_height": 1120, "angle": 6.5, "mask_r_high": 2.78, "mask_r_low": 2.72, "mirror_k_geometry": true, "proud_radius_m": 0.07, "proud_residual_mm": 5, "template_scale": 1.0}`.

Observable signature: mean IoU 0.847; classes: Background 0.884, K-block 0.86, B1-block 0.866, A1-block 0.83, A2-block 0.718, A3-block 0.872, B2-block 0.902.

Intervention: overrides `{"AB_height": 3239.77, "K_height": 1120, "angle": 6.5, "mask_r_high": 2.78, "mask_r_low": 2.72, "mirror_k_geometry": true, "proud_radius_m": 0.07, "proud_residual_mm": 5, "template_scale": 1.0}`.

Applicability: scan `1-1`.

Predicted response: sealed predicted mean IoU 0.87.

Falsifier: This arm's mean IoU 0.847 is not falsified by its own score versus its parent.

## a20_b1_height_1519

Mechanism: Initial or base arm with knobs `{"AB_height": 3239.77, "K_height": 1120, "angle": 6.5, "mask_r_high": 2.78, "mask_r_low": 2.72, "mirror_k_geometry": true, "proud_radius_m": 0.07, "proud_residual_mm": 5, "template_scale": 1.0}`.

Observable signature: mean IoU 0.849; classes: Background 0.884, K-block 0.856, B1-block 0.867, A1-block 0.83, A2-block 0.727, A3-block 0.876, B2-block 0.902.

Intervention: overrides `{"AB_height": 3239.77, "K_height": 1120, "angle": 6.5, "mask_r_high": 2.78, "mask_r_low": 2.72, "mirror_k_geometry": true, "proud_radius_m": 0.07, "proud_residual_mm": 5, "template_scale": 1.0}`.

Applicability: scan `1-1`.

Predicted response: sealed predicted mean IoU 0.87.

Falsifier: This arm's mean IoU 0.849 is not falsified by its own score versus its parent.

## a21_a2_over_a1

Mechanism: Arm `a21_a2_over_a1` recorded with no override knobs in the result or param pack.

Observable signature: mean IoU 0.838; classes: Background 0.855, K-block 0.854, B1-block 0.859, A1-block 0.827, A2-block 0.722, A3-block 0.867, B2-block 0.885.

Intervention: overrides `{}`.

Applicability: scan `1-1`.

Predicted response: sealed predicted mean IoU 0.87.

Falsifier: This arm's mean IoU 0.838 is not falsified by its own score versus its parent.

## a22_a2_bias_2

Mechanism: Arm `a22_a2_bias_2` recorded with no override knobs in the result or param pack.

Observable signature: mean IoU 0.838; classes: Background 0.855, K-block 0.854, B1-block 0.859, A1-block 0.826, A2-block 0.723, A3-block 0.867, B2-block 0.885.

Intervention: overrides `{}`.

Applicability: scan `1-1`.

Predicted response: sealed predicted mean IoU 0.87.

Falsifier: This arm's mean IoU 0.838 is not falsified by its own score versus its parent.

## a23_a2_over_a1_on_a17

Mechanism: Arm `a23_a2_over_a1_on_a17` recorded with no override knobs in the result or param pack.

Observable signature: mean IoU 0.85; classes: Background 0.884, K-block 0.862, B1-block 0.868, A1-block 0.832, A2-block 0.726, A3-block 0.874, B2-block 0.902.

Intervention: overrides `{}`.

Applicability: scan `1-1`.

Predicted response: No sealed prediction on record.

Falsifier: This arm's mean IoU 0.85 is not falsified by its own score versus its parent.

## a24_reverse_circ

Mechanism: Initial or base arm with knobs `{"AB_height": 3239.77, "K_height": 1120, "angle": 6.5, "mask_r_high": 2.78, "mask_r_low": 2.72, "mirror_k_geometry": true, "proud_radius_m": 0.07, "proud_residual_mm": 5, "template_scale": 1.0}`.

Observable signature: mean IoU 0.85; classes: Background 0.887, K-block 0.863, B1-block 0.869, A1-block 0.831, A2-block 0.722, A3-block 0.874, B2-block 0.904.

Intervention: overrides `{"AB_height": 3239.77, "K_height": 1120, "angle": 6.5, "mask_r_high": 2.78, "mask_r_low": 2.72, "mirror_k_geometry": true, "proud_radius_m": 0.07, "proud_residual_mm": 5, "template_scale": 1.0}`.

Applicability: scan `1-1`.

Predicted response: No sealed prediction on record.

Falsifier: This arm's mean IoU 0.85 is not falsified by its own score versus its parent.

## a25_a1_scale_090

Mechanism: Initial or base arm with knobs `{"AB_height": 3239.77, "K_height": 1120, "angle": 6.5, "mask_r_high": 2.78, "mask_r_low": 2.72, "mirror_k_geometry": true, "proud_radius_m": 0.07, "proud_residual_mm": 5, "template_scale": 1.0}`.

Observable signature: mean IoU 0.832; classes: Background 0.854, K-block 0.86, B1-block 0.868, A1-block 0.742, A2-block 0.724, A3-block 0.874, B2-block 0.903.

Intervention: overrides `{"AB_height": 3239.77, "K_height": 1120, "angle": 6.5, "mask_r_high": 2.78, "mask_r_low": 2.72, "mirror_k_geometry": true, "proud_radius_m": 0.07, "proud_residual_mm": 5, "template_scale": 1.0}`.

Applicability: scan `1-1`.

Predicted response: No sealed prediction on record.

Falsifier: This arm's mean IoU 0.832 is not falsified by its own score versus its parent.

## a26_a2_scale_110

Mechanism: Initial or base arm with knobs `{"AB_height": 3239.77, "K_height": 1120, "angle": 6.5, "mask_r_high": 2.78, "mask_r_low": 2.72, "mirror_k_geometry": true, "proud_radius_m": 0.07, "proud_residual_mm": 5, "template_scale": 1.0}`.

Observable signature: mean IoU 0.841; classes: Background 0.882, K-block 0.862, B1-block 0.867, A1-block 0.828, A2-block 0.674, A3-block 0.868, B2-block 0.903.

Intervention: overrides `{"AB_height": 3239.77, "K_height": 1120, "angle": 6.5, "mask_r_high": 2.78, "mask_r_low": 2.72, "mirror_k_geometry": true, "proud_radius_m": 0.07, "proud_residual_mm": 5, "template_scale": 1.0}`.

Applicability: scan `1-1`.

Predicted response: No sealed prediction on record.

Falsifier: This arm's mean IoU 0.841 is not falsified by its own score versus its parent.

## a27_swap_a1_a2_walk

Mechanism: Initial or base arm with knobs `{"AB_height": 3239.77, "K_height": 1120, "angle": 6.5, "mask_r_high": 2.78, "mask_r_low": 2.72, "mirror_k_geometry": true, "proud_radius_m": 0.07, "proud_residual_mm": 5, "template_scale": 1.0}`.

Observable signature: mean IoU 0.632; classes: Background 0.885, K-block 0.862, B1-block 0.868, A1-block 0.002, A2-block 0.028, A3-block 0.874, B2-block 0.902.

Intervention: overrides `{"AB_height": 3239.77, "K_height": 1120, "angle": 6.5, "mask_r_high": 2.78, "mask_r_low": 2.72, "mirror_k_geometry": true, "proud_radius_m": 0.07, "proud_residual_mm": 5, "template_scale": 1.0}`.

Applicability: scan `1-1`.

Predicted response: No sealed prediction on record.

Falsifier: This arm's mean IoU 0.632 is not falsified by its own score versus its parent.

## a28_multimask

Mechanism: Initial or base arm with knobs `{"AB_height": 3239.77, "K_height": 1120, "angle": 6.5, "mask_r_high": 2.78, "mask_r_low": 2.72, "mirror_k_geometry": true, "proud_radius_m": 0.07, "proud_residual_mm": 5, "template_scale": 1.0}`.

Observable signature: mean IoU 0.85; classes: Background 0.888, K-block 0.864, B1-block 0.867, A1-block 0.827, A2-block 0.726, A3-block 0.873, B2-block 0.904.

Intervention: overrides `{"AB_height": 3239.77, "K_height": 1120, "angle": 6.5, "mask_r_high": 2.78, "mask_r_low": 2.72, "mirror_k_geometry": true, "proud_radius_m": 0.07, "proud_residual_mm": 5, "template_scale": 1.0}`.

Applicability: scan `1-1`.

Predicted response: No sealed prediction on record.

Falsifier: This arm's mean IoU 0.85 is not falsified by its own score versus its parent.

## a29_a1_over_b1_on_a17

Mechanism: Arm `a29_a1_over_b1_on_a17` recorded with no override knobs in the result or param pack.

Observable signature: mean IoU 0.849; classes: Background 0.884, K-block 0.862, B1-block 0.868, A1-block 0.83, A2-block 0.727, A3-block 0.874, B2-block 0.902.

Intervention: overrides `{}`.

Applicability: scan `1-1`.

Predicted response: No sealed prediction on record.

Falsifier: This arm's mean IoU 0.849 is not falsified by its own score versus its parent.

## a30_padding_250

Mechanism: Initial or base arm with knobs `{"AB_height": 3239.77, "K_height": 1120, "angle": 6.5, "mask_r_high": 2.78, "mask_r_low": 2.72, "mirror_k_geometry": true, "proud_radius_m": 0.07, "proud_residual_mm": 5, "template_scale": 1.0}`.

Observable signature: mean IoU 0.848; classes: Background 0.886, K-block 0.862, B1-block 0.867, A1-block 0.827, A2-block 0.72, A3-block 0.874, B2-block 0.903.

Intervention: overrides `{"AB_height": 3239.77, "K_height": 1120, "angle": 6.5, "mask_r_high": 2.78, "mask_r_low": 2.72, "mirror_k_geometry": true, "proud_radius_m": 0.07, "proud_residual_mm": 5, "template_scale": 1.0}`.

Applicability: scan `1-1`.

Predicted response: No sealed prediction on record.

Falsifier: This arm's mean IoU 0.848 is not falsified by its own score versus its parent.

## a31_no_template_mask

Mechanism: Initial or base arm with knobs `{"AB_height": 3239.77, "K_height": 1120, "angle": 6.5, "mask_r_high": 2.78, "mask_r_low": 2.72, "mirror_k_geometry": true, "proud_radius_m": 0.07, "proud_residual_mm": 5, "template_scale": 1.0}`.

Observable signature: mean IoU 0.782; classes: Background 0.804, K-block 0.774, B1-block 0.846, A1-block 0.765, A2-block 0.622, A3-block 0.79, B2-block 0.87.

Intervention: overrides `{"AB_height": 3239.77, "K_height": 1120, "angle": 6.5, "mask_r_high": 2.78, "mask_r_low": 2.72, "mirror_k_geometry": true, "proud_radius_m": 0.07, "proud_residual_mm": 5, "template_scale": 1.0}`.

Applicability: scan `1-1`.

Predicted response: No sealed prediction on record.

Falsifier: This arm's mean IoU 0.782 is not falsified by its own score versus its parent.

## a32_extra_ring_1

Mechanism: Initial or base arm with knobs `{"AB_height": 3239.77, "K_height": 1120, "angle": 6.5, "mask_r_high": 2.78, "mask_r_low": 2.72, "mirror_k_geometry": true, "proud_radius_m": 0.07, "proud_residual_mm": 5, "template_scale": 1.0}`.

Observable signature: mean IoU 0.849; classes: Background 0.883, K-block 0.863, B1-block 0.868, A1-block 0.831, A2-block 0.723, A3-block 0.874, B2-block 0.903.

Intervention: overrides `{"AB_height": 3239.77, "K_height": 1120, "angle": 6.5, "mask_r_high": 2.78, "mask_r_low": 2.72, "mirror_k_geometry": true, "proud_radius_m": 0.07, "proud_residual_mm": 5, "template_scale": 1.0}`.

Applicability: scan `1-1`.

Predicted response: No sealed prediction on record.

Falsifier: This arm's mean IoU 0.849 is not falsified by its own score versus its parent.

## a33_a1_wrap_negatives

Mechanism: Initial or base arm with knobs `{"AB_height": 3239.77, "K_height": 1120, "angle": 6.5, "mask_r_high": 2.78, "mask_r_low": 2.72, "mirror_k_geometry": true, "proud_radius_m": 0.07, "proud_residual_mm": 5, "template_scale": 1.0}`.

Observable signature: mean IoU 0.786; classes: Background 0.838, K-block 0.856, B1-block 0.869, A1-block 0.828, A2-block 0.348, A3-block 0.861, B2-block 0.901.

Intervention: overrides `{"AB_height": 3239.77, "K_height": 1120, "angle": 6.5, "mask_r_high": 2.78, "mask_r_low": 2.72, "mirror_k_geometry": true, "proud_radius_m": 0.07, "proud_residual_mm": 5, "template_scale": 1.0}`.

Applicability: scan `1-1`.

Predicted response: No sealed prediction on record.

Falsifier: This arm's mean IoU 0.786 is not falsified by its own score versus its parent.

## a34_ring2_label_shift

Mechanism: Arm `a34_ring2_label_shift` recorded with no override knobs in the result or param pack.

Observable signature: mean IoU 0.89; classes: Background 0.884, K-block 0.866, B1-block 0.913, A1-block 0.922, A2-block 0.805, A3-block 0.903, B2-block 0.935.

Intervention: overrides `{}`.

Applicability: scan `1-1`.

Predicted response: sealed predicted mean IoU 0.87.

Falsifier: This arm's mean IoU 0.89 is not falsified by its own score versus its parent.

## a35_min_forward_4

Mechanism: Initial or base arm with knobs `{"AB_height": 3239.77, "K_height": 1120, "angle": 6.5, "mask_r_high": 2.78, "mask_r_low": 2.72, "mirror_k_geometry": true, "proud_radius_m": 0.07, "proud_residual_mm": 5, "template_scale": 1.0}`.

Observable signature: mean IoU 0.805; classes: Background 0.854, K-block 0.86, B1-block 0.868, A1-block 0.83, A2-block 0.448, A3-block 0.872, B2-block 0.902.

Intervention: overrides `{"AB_height": 3239.77, "K_height": 1120, "angle": 6.5, "mask_r_high": 2.78, "mask_r_low": 2.72, "mirror_k_geometry": true, "proud_radius_m": 0.07, "proud_residual_mm": 5, "template_scale": 1.0}`.

Applicability: scan `1-1`.

Predicted response: sealed predicted mean IoU 0.87.

Falsifier: This arm's mean IoU 0.805 is not falsified by its own score versus its parent.

## a36_ring2_shift

Mechanism: Initial or base arm with knobs `{"AB_height": 3239.77, "K_height": 1120, "angle": 6.5, "mask_r_high": 2.78, "mask_r_low": 2.72, "mirror_k_geometry": true, "proud_radius_m": 0.07, "proud_residual_mm": 5, "ring_label_shifts": {"2": 1}, "template_scale": 1.0}`.

Observable signature: mean IoU 0.888; classes: Background 0.883, K-block 0.865, B1-block 0.912, A1-block 0.92, A2-block 0.797, A3-block 0.902, B2-block 0.935.

Intervention: overrides `{"AB_height": 3239.77, "K_height": 1120, "angle": 6.5, "mask_r_high": 2.78, "mask_r_low": 2.72, "mirror_k_geometry": true, "proud_radius_m": 0.07, "proud_residual_mm": 5, "ring_label_shifts": {"2": 1}, "template_scale": 1.0}`.

Applicability: scan `1-1`.

Predicted response: sealed predicted mean IoU 0.87.

Falsifier: This arm's mean IoU 0.888 is not falsified by its own score versus its parent.

## a38_a34_proud_r10_5mm

Mechanism: Initial or base arm with knobs `{"proud_radius_m": 0.1, "proud_residual_mm": 5.0}`.

Observable signature: mean IoU 0.889; classes: Background 0.883, K-block 0.866, B1-block 0.911, A1-block 0.921, A2-block 0.804, A3-block 0.902, B2-block 0.934.

Intervention: overrides `{"proud_radius_m": 0.1, "proud_residual_mm": 5.0}`.

Applicability: scan `1-1`.

Predicted response: sealed predicted mean IoU 0.9.

Falsifier: This arm's mean IoU 0.889 is not falsified by its own score versus its parent.

## a39_a34_proud_r15_5mm

Mechanism: Initial or base arm with knobs `{"proud_radius_m": 0.15, "proud_residual_mm": 5.0}`.

Observable signature: mean IoU 0.887; classes: Background 0.879, K-block 0.863, B1-block 0.907, A1-block 0.921, A2-block 0.802, A3-block 0.901, B2-block 0.933.

Intervention: overrides `{"proud_radius_m": 0.15, "proud_residual_mm": 5.0}`.

Applicability: scan `1-1`.

Predicted response: sealed predicted mean IoU 0.9.

Falsifier: This arm's mean IoU 0.887 is not falsified by its own score versus its parent.

## a40_a34_proud_r20_5mm

Mechanism: Initial or base arm with knobs `{"proud_radius_m": 0.2, "proud_residual_mm": 5.0}`.

Observable signature: mean IoU 0.884; classes: Background 0.873, K-block 0.859, B1-block 0.902, A1-block 0.92, A2-block 0.799, A3-block 0.901, B2-block 0.932.

Intervention: overrides `{"proud_radius_m": 0.2, "proud_residual_mm": 5.0}`.

Applicability: scan `1-1`.

Predicted response: sealed predicted mean IoU 0.9.

Falsifier: This arm's mean IoU 0.884 is not falsified by its own score versus its parent.

## a41_a34_proud_r10_6mm

Mechanism: Initial or base arm with knobs `{"proud_radius_m": 0.1, "proud_residual_mm": 6.0}`.

Observable signature: mean IoU 0.89; classes: Background 0.885, K-block 0.867, B1-block 0.913, A1-block 0.922, A2-block 0.805, A3-block 0.903, B2-block 0.935.

Intervention: overrides `{"proud_radius_m": 0.1, "proud_residual_mm": 6.0}`.

Applicability: scan `1-1`.

Predicted response: sealed predicted mean IoU 0.9.

Falsifier: This arm's mean IoU 0.89 is not falsified by its own score versus its parent.

## a42_a34_proud_r07_4mm

Mechanism: Initial or base arm with knobs `{"proud_radius_m": 0.07, "proud_residual_mm": 4.0}`.

Observable signature: mean IoU 0.882; classes: Background 0.87, K-block 0.859, B1-block 0.904, A1-block 0.916, A2-block 0.802, A3-block 0.897, B2-block 0.925.

Intervention: overrides `{"proud_radius_m": 0.07, "proud_residual_mm": 4.0}`.

Applicability: scan `1-1`.

Predicted response: sealed predicted mean IoU 0.9.

Falsifier: This arm's mean IoU 0.882 is not falsified by its own score versus its parent.

## a43_ring2_shift_proud_r10_6mm

Mechanism: Initial or base arm with knobs `{"AB_height": 3239.77, "K_height": 1120, "angle": 6.5, "mask_r_high": 2.78, "mask_r_low": 2.72, "mirror_k_geometry": true, "proud_radius_m": 0.1, "proud_residual_mm": 6.0, "ring_label_shifts": {"2": 1}, "template_scale": 1.0}`.

Observable signature: mean IoU 0.891; classes: Background 0.888, K-block 0.87, B1-block 0.915, A1-block 0.924, A2-block 0.802, A3-block 0.903, B2-block 0.939.

Intervention: overrides `{"AB_height": 3239.77, "K_height": 1120, "angle": 6.5, "mask_r_high": 2.78, "mask_r_low": 2.72, "mirror_k_geometry": true, "proud_radius_m": 0.1, "proud_residual_mm": 6.0, "ring_label_shifts": {"2": 1}, "template_scale": 1.0}`.

Applicability: scan `1-1`.

Predicted response: sealed predicted mean IoU 0.9.

Falsifier: This arm's mean IoU 0.891 is not falsified by its own score versus its parent.
