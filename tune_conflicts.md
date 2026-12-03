# Tune conflicts

Tuning, pipeline, strategy, and proxy disagreements.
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
