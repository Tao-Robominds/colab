# Tune conflicts

Tuning, pipeline, and strategy disagreements.
Read this file by hand. `close_plan` does not fix these.
Historic entries stay. Set status to `solved` when the disagreement is gone.

## mask_r_depth_scale

- status: open
- inconsistency: `mask_r_low` / `mask_r_high` filter points in denoise and set the SAM depth-image scale.

### What it is trying to do

- After denoise, kept radii sit in the mask band.
- The same band maps that radius range onto the full colormap.
- SAM then sees the kept lining with maximum contrast.

### Where it stops making sense

- One edit changes the point cloud and the SAM image.
- A score move cannot show which effect caused it.
- A tight high edge saturates high-radius lining.
- A low edge that is too wide flattens contrast.
- A radius pack from another family can saturate the image.

## continuous_sam_key_ban

- status: solved
- inconsistency: `CONTINUOUS_UNSUPPORTED_SAM` used to refuse five keys on continuous: `dark_lining_below`, `ring_label_shifts`, `ring_theta_split`, `proud_residual_mm`, `proud_radius_m`.

### What it is trying to do

- `ring_label_shifts` and `ring_theta_split` correct a K block that steps from ring to ring.
- Continuous tunnels are `fixed_order`: K stays in the same place on every ring.
- Refusing those two keys matches that lining design.

### Where it stops making sense

- `dark_lining_below`, `proud_residual_mm`, and `proud_radius_m` are not layout keys. They drop dark points and proud points after labels exist.
- Staggered and complex both run those filters.
- The continuous SAM stage never called them, and its helpers folder had no copy of either filter.
- Banning all five hid that gap.

## proxy_rise_not_miou_rise

- status: solved
- inconsistency: A kept compact-proxy rise on a deployment subset does not raise ground-truth mIoU.

### What it is trying to do

- Raise the compact proxy without labels, then score the tip with stage 6.
- Replace deployment only when stage-6 mIoU is strictly higher.

### Where it stops making sense

- Proxy and mIoU can move in opposite directions.
- Continuous 3-2 / 3-4 / 3-5 / 3-8 kept proxy ladders that did not beat deployment mIoU.
- 1-2 proxy 0.885->0.929 mIoU 0.875->0.855
- 1-3 proxy 0.884->0.944 mIoU 0.832->0.815
- 2-1 proxy 0.887->0.917 mIoU 0.849->0.849
- 2-5 proxy 0.909->0.930 mIoU 0.908->0.904
- 3-10 proxy 0.824->0.879 mIoU 0.888->0.871
- 3-2 proxy 0.804->0.849 mIoU 0.683->0.665
- 3-3 proxy 0.963->1.000 mIoU 0.845->0.827
- 3-4 proxy 0.608->0.648 mIoU 0.647->0.647
- 3-5 proxy 0.535->0.688 mIoU 0.627->0.615
- 3-6 proxy 0.716->0.795 mIoU 0.868->0.827
- 3-7 proxy 0.942->1.000 mIoU 0.887->0.853
- 3-8 proxy 0.640->0.757 mIoU 0.751->0.717
- 3-9 proxy 0.880->0.926 mIoU 0.854->0.837

## ga_proxy_rise_not_miou_rise

- status: open
- inconsistency: A kept compact-proxy rise on a GA subset does not raise ground-truth mIoU over the expert anchor.

### What it is trying to do

- Raise the compact proxy without labels, then score the tip with stage 6.
- Treat only stage-6 mIoU above the expert anchor as a confirmed gain.
- Record the chain as a trap in dikw/wisdom/ga/traps.md.

### Where it stops making sense

- Proxy and mIoU can move in opposite directions.
- 2-1 proxy 0.858->0.904 mIoU 0.870->0.822
- 4-3 proxy 0.769->0.770 mIoU 0.554->0.554
- 5-4 proxy 0.919->0.921 mIoU 0.760->0.760
