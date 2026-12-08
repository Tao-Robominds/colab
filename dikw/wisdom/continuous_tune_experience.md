# Continuous tune experience

Status: distilled experience for family continuous. Scan `data/scans/3-1.txt`.
Labelled baseline mean IoU: **0.850** at `data/development/3-1/baseline`.
Episode parent tracks the best kept arm during the open plan. Target: **0.900**.
`best.md` updates at `close_plan`.

K row gate on the baseline accepts design row 1553 (2.9 px, anchor spread 5.3 px). K FN partners are mostly Background. A2 FN partners are Background, with many misses in theta [1.0, 1.5) below pack `mask_theta_low` 1.55.

## Pain: radical denoise edits on the 0.850 pack

Mechanism: Do not take a pack that already scores 0.850 and move the theta gate or the denoise radius so far that the run cannot be expected to work. `mask_theta_low` 1.55 to 1.20 opened the excluded band (7260 gated points down to 7) and fell to 0.642. `mask_r_high` 3.00 to 2.97 and `mask_r_low` 2.85 to 2.82 also reset the SAM depth-image scale and fell to 0.209 and 0.239 with K IoU 0.000. These are not the next parent.

Observable signature: Baseline K FN is mostly Background at r ~2.92, theta [8.5, 10.0). A2 FN is Background, often on pred_ring -1, with theta mass in [1.0, 2.0). The K row gate stays accepted.

Intervention: Choose the next knob from the residual error on the current parent cloud. Do not repeat these three denoise edits.

Applicability: Development ground truth on scan 3-1. Continuous pack only.

Predicted response: A later try that starts from the current parent and matches a residual error type can rise. A replay of these three denoise edits cannot.

Falsifier: Opening any of the three falling arms as the parent of the next ground-truth try.
## replay_template_scale_1p02_on_best

Mean IoU: **0.872**.
Class IoUs: {"A1-block": 0.914, "A2-block": 0.825, "A3-block": 0.922, "B1-block": 0.891, "B2-block": 0.933, "Background": 0.835, "K-block": 0.786}.
Intervention: overrides `{"parameters_sam.json": {"template_scale": 1.02}}`.
Rationale: Grow K/AB templates; residual K/B1 FN is Background.
Applicability: Development ground truth on this scan.
Falsifier: Mean IoU does not rise above the parent.

## replay_mirror_off_from_baseline

Mean IoU: **0.861**.
Class IoUs: {"A1-block": 0.912, "A2-block": 0.834, "A3-block": 0.93, "B1-block": 0.836, "B2-block": 0.927, "Background": 0.794, "K-block": 0.792}.
Intervention: overrides `{"parameters_sam.json": {"mirror_k_geometry": false}}`.
Rationale: K FN is mostly Background on ring 1 / theta [8.5,10); try opposite mirror.
Applicability: Development ground truth on this scan.
Falsifier: Mean IoU does not rise above the parent.
## replay_k_height_840_on_replay_template_scale_1p02_on_best

Mean IoU: **0.874**.
Class IoUs: {"A1-block": 0.915, "A2-block": 0.824, "A3-block": 0.923, "B1-block": 0.895, "B2-block": 0.934, "Background": 0.836, "K-block": 0.79}.
Intervention: overrides `{"parameters_sam.json": {"K_height": 840.0}}`.
Rationale: K height micro-step above 823.8 for residual K FN.
Applicability: Development ground truth on this scan.
Falsifier: Mean IoU does not rise above the parent.
## replay_crop_taper_800_on_replay_k_height_860_on_replay_k_height_840_on_replay_template_scale_1p02_on_best

Mean IoU: **0.880**.
Class IoUs: {"A1-block": 0.918, "A2-block": 0.825, "A3-block": 0.926, "B1-block": 0.908, "B2-block": 0.936, "Background": 0.841, "K-block": 0.804}.
Intervention: overrides `{"parameters_sam.json": {"crop_taper_mm": 800}}`.
Rationale: Increase crop taper on the current parent.
Applicability: Development ground truth on this scan.
Falsifier: Mean IoU does not rise above the parent.

## replay_k_height_860_on_replay_k_height_840_on_replay_template_scale_1p02_on_best

Mean IoU: **0.879**.
Class IoUs: {"A1-block": 0.918, "A2-block": 0.824, "A3-block": 0.924, "B1-block": 0.911, "B2-block": 0.936, "Background": 0.841, "K-block": 0.799}.
Intervention: overrides `{"parameters_sam.json": {"K_height": 860.0}}`.
Rationale: K height step above 840 on the current parent.
Applicability: Development ground truth on this scan.
Falsifier: Mean IoU does not rise above the parent.
## replay_proud_r010_6mm_on_replay_proud_r010_4mm_on_replay_crop_taper_800_on_replay_k_height_860_on_replay_k_height_840_on_replay_template_scale_1p02_on_best

Mean IoU: **0.902**.
Class IoUs: {"A1-block": 0.929, "A2-block": 0.826, "A3-block": 0.941, "B1-block": 0.93, "B2-block": 0.948, "Background": 0.881, "K-block": 0.858}.
Intervention: overrides `{"parameters_sam.json": {"proud_radius_m": 0.1, "proud_residual_mm": 6.0}}`.
Rationale: Stage-5 proud lining drop residual 6mm at radius 0.10.
Applicability: Development ground truth on this scan.
Falsifier: Mean IoU does not rise above the parent.

## replay_proud_r010_4mm_on_replay_crop_taper_800_on_replay_k_height_860_on_replay_k_height_840_on_replay_template_scale_1p02_on_best

Mean IoU: **0.896**.
Class IoUs: {"A1-block": 0.925, "A2-block": 0.824, "A3-block": 0.935, "B1-block": 0.923, "B2-block": 0.943, "Background": 0.872, "K-block": 0.852}.
Intervention: overrides `{"parameters_sam.json": {"proud_radius_m": 0.1, "proud_residual_mm": 4.0}}`.
Rationale: Stage-5 proud lining drop; continuous finds its own residual.
Applicability: Development ground truth on this scan.
Falsifier: Mean IoU does not rise above the parent.

## ga_angle_6.27

Subset: `3-2`.
Mean IoU: **0.634**.
Intervention: overrides `{"parameters_sam.json": {"angle": 6.27}}`.
Applicability: Stage-6 mIoU beat deployment on this subset.
Falsifier: Stage-6 mIoU does not beat deployment mIoU.

## ga_mask_r_low_2.88

Subset: `3-4`.
Mean IoU: **0.629**.
Intervention: overrides `{"parameters_denoising.json": {"mask_r_low": 2.88}}`.
Applicability: Stage-6 mIoU beat deployment on this subset.
Falsifier: Stage-6 mIoU does not beat deployment mIoU.

## ga_AB_height_1200.0_maxLineGap_oblique_25_angle_6.27

Subset: `3-7`.
Mean IoU: **0.847**.
Intervention: overrides `{"parameters_detecting.json": {"AB_height": 1200.0, "maxLineGap_oblique": 25}, "parameters_sam.json": {"angle": 6.27}}`.
Applicability: Stage-6 mIoU beat deployment on this subset.
Falsifier: Stage-6 mIoU does not beat deployment mIoU.

## ga_grad_threshold_0.19

Subset: `3-8`.
Mean IoU: **0.724**.
Intervention: overrides `{"parameters_denoising.json": {"grad_threshold": 0.19}}`.
Applicability: Stage-6 mIoU beat deployment on this subset.
Falsifier: Stage-6 mIoU does not beat deployment mIoU.

## ga_mask_r_low_2.88 on 3-5

Subset: `3-5`.
Source subset: `3-4`.
Mean IoU: **0.629** (parent 0.615, delta +0.014).
Intervention: overrides `{"parameters_denoising.json": {"mask_r_low": 2.88}}`.
Applicability: Same-family transfer. This override raised stage-6 mIoU on `3-5` when applied to that subset's parent pack. Reuse on other subsets of this family.
Falsifier: Stage-6 mIoU on the target does not rise.

## ga_grad_threshold_0.19 on 3-2

Subset: `3-2`.
Source subset: `3-8`.
Mean IoU: **0.671** (parent 0.665, delta +0.006).
Intervention: overrides `{"parameters_denoising.json": {"grad_threshold": 0.19}}`.
Applicability: Same-family transfer. This override raised stage-6 mIoU on `3-2` when applied to that subset's parent pack. Reuse on other subsets of this family.
Falsifier: Stage-6 mIoU on the target does not rise.

## ga_mask_r_low_2.88 on 3-7

Subset: `3-7`.
Source subset: `3-4`.
Mean IoU: **0.891** (parent 0.887, delta +0.004).
Intervention: overrides `{"parameters_denoising.json": {"mask_r_low": 2.88}}`.
Applicability: Same-family transfer. This override raised stage-6 mIoU on `3-7` when applied to that subset's parent pack. Reuse on other subsets of this family.
Falsifier: Stage-6 mIoU on the target does not rise.

## ga_mask_r_low_2.88 on 3-8

Subset: `3-8`.
Source subset: `3-4`.
Mean IoU: **0.720** (parent 0.717, delta +0.003).
Intervention: overrides `{"parameters_denoising.json": {"mask_r_low": 2.88}}`.
Applicability: Same-family transfer. This override raised stage-6 mIoU on `3-8` when applied to that subset's parent pack. Reuse on other subsets of this family.
Falsifier: Stage-6 mIoU on the target does not rise.

## ga_angle_6.27 on 3-10

Subset: `3-10`.
Source subset: `3-2`.
Mean IoU: **0.890** (parent 0.888, delta +0.002).
Intervention: overrides `{"parameters_sam.json": {"angle": 6.27}}`.
Applicability: Same-family transfer. This override raised stage-6 mIoU on `3-10` when applied to that subset's parent pack. Reuse on other subsets of this family.
Falsifier: Stage-6 mIoU on the target does not rise.

## ga_angle_6.27 on 3-3

Subset: `3-3`.
Source subset: `3-2`.
Mean IoU: **0.847** (parent 0.845, delta +0.002).
Intervention: overrides `{"parameters_sam.json": {"angle": 6.27}}`.
Applicability: Same-family transfer. This override raised stage-6 mIoU on `3-3` when applied to that subset's parent pack. Reuse on other subsets of this family.
Falsifier: Stage-6 mIoU on the target does not rise.

## ga_angle_6.27 on 3-6

Subset: `3-6`.
Source subset: `3-2`.
Mean IoU: **0.870** (parent 0.868, delta +0.002).
Intervention: overrides `{"parameters_sam.json": {"angle": 6.27}}`.
Applicability: Same-family transfer. This override raised stage-6 mIoU on `3-6` when applied to that subset's parent pack. Reuse on other subsets of this family.
Falsifier: Stage-6 mIoU on the target does not rise.

## ga_mask_r_low_2.88 on 3-10

Subset: `3-10`.
Source subset: `3-4`.
Mean IoU: **0.889** (parent 0.888, delta +0.001).
Intervention: overrides `{"parameters_denoising.json": {"mask_r_low": 2.88}}`.
Applicability: Same-family transfer. This override raised stage-6 mIoU on `3-10` when applied to that subset's parent pack. Reuse on other subsets of this family.
Falsifier: Stage-6 mIoU on the target does not rise.

## ga_mask_r_low_2.88 on 3-2

Subset: `3-2`.
Source subset: `3-4`.
Mean IoU: **0.666** (parent 0.665, delta +0.001).
Intervention: overrides `{"parameters_denoising.json": {"mask_r_low": 2.88}}`.
Applicability: Same-family transfer. This override raised stage-6 mIoU on `3-2` when applied to that subset's parent pack. Reuse on other subsets of this family.
Falsifier: Stage-6 mIoU on the target does not rise.

## ga_grad_threshold_0.19 on 3-4

Subset: `3-4`.
Source subset: `3-8`.
Mean IoU: **0.648** (parent 0.647, delta +0.001).
Intervention: overrides `{"parameters_denoising.json": {"grad_threshold": 0.19}}`.
Applicability: Same-family transfer. This override raised stage-6 mIoU on `3-4` when applied to that subset's parent pack. Reuse on other subsets of this family.
Falsifier: Stage-6 mIoU on the target does not rise.

## ga_angle_6.27 on 3-7

Subset: `3-7`.
Source subset: `3-2`.
Mean IoU: **0.888** (parent 0.887, delta +0.001).
Intervention: overrides `{"parameters_sam.json": {"angle": 6.27}}`.
Applicability: Same-family transfer. This override raised stage-6 mIoU on `3-7` when applied to that subset's parent pack. Reuse on other subsets of this family.
Falsifier: Stage-6 mIoU on the target does not rise.

## same_family_stack_note

Subset: `3-2`, `3-7`, `3-10`.
Mean IoU: stacks did not clear +0.005 over the best single.
Intervention: do not combine `ga_grad_threshold_0.19` with `ga_mask_r_low_2.88` on `3-2`; do not combine `ga_mask_r_low_2.88` with `ga_angle_6.27` on `3-7`; do not combine `ga_angle_6.27` with `ga_mask_r_low_2.88` on `3-10`.
Applicability: Same-family transfer stack attempts on continuous parents.
Falsifier: A later stack of those pairs rises by more than 0.005 over the best single.
