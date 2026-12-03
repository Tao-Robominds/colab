# Continuous tune experience

Status: distilled experience for family continuous. Scan `data/scans/3-1.txt`.
Labelled baseline mean IoU: **0.850** at `data/development/3-1/baseline`.
Episode parent tracks the best kept arm during the open plan. Target: **0.900**.
`stored_best.md` updates at `close_plan`.

Proxy formula: [`continuous_miou_proxy.md`](continuous_miou_proxy.md).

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
