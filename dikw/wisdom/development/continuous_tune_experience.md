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
