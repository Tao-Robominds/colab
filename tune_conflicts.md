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


Dropping all five on continuous is not correct. Only the two ring edits should stay dropped.

ring_label_shifts and ring_theta_split correct a K block that steps around from ring to ring. Continuous tunnels are fixed_order: the K block stays in the same place on every ring. Refusing those two keys matches the lining design.

dark_lining_below, proud_residual_mm, and proud_radius_m are not layout keys. They drop dark points and proud points after the labels exist. Staggered and complex both run those filters. The continuous SAM stage simply never calls them, and its helpers folder has no copy of either filter. Banning them hides that gap. A proposal that sets them today would also do nothing, because the script ignores the numbers.
