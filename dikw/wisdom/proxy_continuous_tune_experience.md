# Proxy continuous tune experience

Status: distilled proxy refinement experience for family continuous.
Scores are compact proxy, not ground-truth mIoU.
`proxy_best.md` updates at refinement `close_plan`.

## proud_r010_8mm_on_best

Subset: `3-2`.
Mean proxy: **0.814**.
Intervention: overrides `{"parameters_sam.json": {"proud_radius_m": 0.1, "proud_residual_mm": 8.0}}`.
Rationale: The parent already carries the stage-5 proud lining drop at radius 0.10 with residual 6 mm, and the family history shows the largest gains came from this knob: 4 mm gave 0.880 -> 0.896 and 6 mm gave 0.896 -> 0.902 on scan 3-1, with Background, K and B1 IoU all rising each step. The gain per step shrank from 0.016 to 0.006, so a single further step to 8 mm is a small, safe extrapolation that should drop a bit more proud lining and further reduce residual Background/K false negatives without touching the denoise gates (mask_theta_*, mask_r_*), which are known to collapse the pack. It stays in parameters_sam.json only, keeps the fixed K layout (no ring_label_shifts or ring_theta_split), and leaves the K_height, crop_taper_mm and template_scale values that already proved out unchanged, so the only moving part is the proud residual and a regression can be attributed cleanly.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Compact proxy does not rise above the parent by min_delta.

## proud_r010_10mm_on_best

Subset: `3-2`.
Mean proxy: **0.822**.
Intervention: overrides `{"parameters_sam.json": {"proud_radius_m": 0.1, "proud_residual_mm": 10.0}}`.
Rationale: The current parent already uses proud_radius_m=0.10 with proud_residual_mm=8.0 (proxy 0.8136, kept), while the 6mm step was rejected (0.8043), so the proxy rises as the residual threshold goes up from 6 to 8. On scan 3-1 the proud lining drop was the largest single gain, so a continued step in the same direction is the most grounded next move. Raising the residual to 10mm tightens which points count as proud lining and should reduce over-dropping of valid lining points, which may lift sc_fill (currently the weakest feature at 0.693) and sc_edge without touching the denoise gates, mask_r_*, or the K layout, all of which the family experience warns against moving. If 10mm falls below 0.8136, the optimum lies at about 8mm and the next try should return to micro-steps on K_height or crop_taper_mm.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Compact proxy does not rise above the parent by min_delta.

## proud_r010_12mm_on_best

Subset: `3-2`.
Mean proxy: **0.828**.
Intervention: overrides `{"parameters_sam.json": {"proud_radius_m": 0.1, "proud_residual_mm": 12.0}}`.
Rationale: The proud-residual sweep at radius 0.10 on this subset has been non-monotonic. The 6mm arm was rejected at 0.8043, 8mm was kept at 0.8136, and 10mm was kept at 0.8219, which is the current parent. The trend from 6 to 8 to 10mm is rising, and the 10mm step still added about 0.008, so the optimum has not been bracketed yet. The 3-1 scan favoured a tighter residual (6mm), but this subset reacts the other way, so a looser threshold that drops less lining appears to help here. Moving to 12mm is a small, one-key change in parameters_sam.json that stays on the working parent. It avoids the denoise and mask_r_*/mask_theta_low edits that collapsed the 3-1 pack, and it leaves K_height, template_scale, crop_taper_mm and mirror_k_geometry untouched. If 12mm falls below 0.8219, the peak is at or near 10mm and the next step should come from a different residual-driven knob rather than further proud tuning.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Compact proxy does not rise above the parent by min_delta.

## proud_r010_14mm_on_best

Subset: `3-2`.
Mean proxy: **0.832**.
Intervention: overrides `{"parameters_sam.json": {"proud_residual_mm": 14.0}}`.
Rationale: The proxy has risen at each step of the proud_residual_mm sweep at radius 0.10: 8mm gave 0.8136, 10mm gave 0.8219, and 12mm gave 0.8279. The 6mm arm was rejected at 0.8043. The gains are shrinking (about +0.008, then +0.006), so the curve may be flattening, but it has not turned over. The next step in the same direction is 14mm. A larger residual should drop fewer points as proud lining, which should help fill and edge scores and the PQ×SC interactions. I change only proud_residual_mm and leave the denoise radius and theta gates alone, since moving mask_r_* or mask_theta_low is known to collapse this pack. If 14mm falls below 0.8279, 12mm stays the parent and the optimum lies between 12mm and 14mm.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Compact proxy does not rise above the parent by min_delta.

## proud_r010_16mm_on_best

Subset: `3-2`.
Mean proxy: **0.836**.
Intervention: overrides `{"parameters_sam.json": {"proud_radius_m": 0.1, "proud_residual_mm": 16.0}}`.
Rationale: On this subset the proud-lining residual has been raised step by step from 8 mm to 14 mm, and every step from 10 mm onward was kept: 10 mm gave 0.822, 12 mm gave 0.828, and 14 mm gave 0.832. The proxy is still rising, though the gains are getting smaller (about +0.006, then +0.004). The 6 mm and 8 mm values scored lower, so the response is monotone in this range and the peak has probably not been reached. This arm changes only proud_residual_mm and leaves the radius, templates, K height and crop taper alone, and it avoids the denoise and mask_r_* edits that the family experience marks as harmful. If 16 mm does not beat 0.832, the 14 mm parent is likely near the optimum and the next step should come from a different residual-driven knob.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Compact proxy does not rise above the parent by min_delta.

## proud_r010_18mm_on_best

Subset: `3-2`.
Mean proxy: **0.838**.
Intervention: overrides `{"parameters_sam.json": {"proud_radius_m": 0.1, "proud_residual_mm": 18.0}}`.
Rationale: The proud_residual_mm sweep at radius 0.10 has risen monotonically from 10mm through 16mm (0.822 -> 0.828 -> 0.832 -> 0.836), with each step kept and the gain per step shrinking only slightly (about +0.006, +0.004, +0.004). The current parent is at 16mm and 0.8355, so the trend has not yet saturated. A small further step to 18mm continues the same Stage-5 proud lining drop direction with the same radius, which is the only knob family that has produced consistent gains on this subset and on the 3-1 scan. It leaves the denoise gates (mask_r_*, mask_theta_*) untouched, since moving them was the documented source of large regressions, and it respects the fixed-order K layout by avoiding ring_label_shifts and ring_theta_split.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Compact proxy does not rise above the parent by min_delta.

## proud_r010_20mm_on_best

Subset: `3-2`.
Mean proxy: **0.839**.
Intervention: overrides `{"parameters_sam.json": {"proud_radius_m": 0.1, "proud_residual_mm": 20.0}}`.
Rationale: On this subset the proxy has risen at every kept step of proud_residual_mm at radius 0.10 since the 6mm dip: 8mm 0.814, 10mm 0.822, 12mm 0.828, 14mm 0.832, 16mm 0.836, 18mm 0.838. The gains are shrinking (about +0.006, +0.004, +0.003, +0.002), so the curve is flattening but has not turned over. A 2mm step to 20mm continues the trend on the current parent with a small, controlled change. It does not touch the mask_theta_* or mask_r_* denoise gates that collapsed the pack on 3-1, and it respects the fixed-order K layout (no ring_label_shifts or ring_theta_split). If 20mm fails to beat 0.8376, the residual optimum is near 18mm and the next move should be a different knob such as template_scale or K_height.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Compact proxy does not rise above the parent by min_delta.

## Pain: proud_r010_20mm_k_height_880

Subset: `3-2`.
Mechanism: Unkept proxy try (no_proxy_rise).
Intervention: overrides `{"parameters_sam.json": {"K_height": 880.0}}`.
Rationale: The proud_residual_mm sweep is saturated: the current parent at 20 mm gives 0.8389, while 22 mm and 24 mm gain under 0.001 and were rejected, and proud_radius_m=0.12 and template_scale=1.03 both lowered the proxy. On the labelled scan 3-1, the K_height steps (823.8 to 840 to 860) each gave a small gain, and K-block IoU rose with them from 0.786 to 0.799. The current parent already uses K_height=860, so I will take one more micro-step to 880. This is a small, reversible change in the same direction as the earlier gains. It avoids the denoise and mask_r_* edits that collapsed the pack, and it does not touch the proud or template knobs that have already plateaued. If it does not raise the proxy, K_height has likely reached its optimum near 860, and the next try should move to a different residual knob such as a small crop_taper_mm increase.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Replaying this override set as the next parent.

## Pain: proud_r010_20mm_template_scale_1p03

Subset: `3-2`.
Mechanism: Unkept proxy try (no_proxy_rise).
Intervention: overrides `{"parameters_sam.json": {"template_scale": 1.03}}`.
Rationale: The proud_residual_mm sweep has plateaued: 22mm and 24mm gave only +0.0006 and +0.0003 over 20mm and were rejected, so the proud-drop axis is exhausted on this parent and should not be pushed further. On the labelled scan 3-1, the same family gained +0.011 from template_scale 1.02 (K and B1 FN were mostly Background), which means the templates were slightly undersized. The current parent already carries template_scale=1.02, K_height=860, crop_taper_mm=800 and proud 0.10/20mm. A small micro-step of template_scale from 1.02 to 1.03 is a low-risk way to cover residual Background FN at K and AB block edges, and should lift pq_ret and sc_fill. It avoids all denoise/mask_r_*/mask_theta_* edits that collapsed the pack, avoids ring_label_shifts and ring_theta_split (fixed_order K layout), and changes only one knob so the response is attributable. If it falls below the parent, the next step should be a K_height micro-step instead of a larger template_scale jump.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Replaying this override set as the next parent.

## Pain: proud_r010_22mm_on_best

Subset: `3-2`.
Mechanism: Unkept proxy try (no_proxy_rise).
Intervention: overrides `{"parameters_sam.json": {"proud_radius_m": 0.1, "proud_residual_mm": 22.0}}`.
Rationale: The proxy has risen monotonically with proud_residual_mm at radius 0.10 since the 6mm dip, with steadily shrinking gains: 0.8320 at 14mm, 0.8355 at 16mm, 0.8376 at 18mm and 0.8389 at 20mm. The trend has not yet reversed, so the next micro-step to 22mm is a low-risk continuation on the current parent. It leaves the denoise gate, mask_r_* and mask_theta_* alone, which the family pain log shows collapse a working pack. It also leaves the K layout alone, since K stays in a fixed order and ring_label_shifts and ring_theta_split are off limits. If the gain is smaller than the 20mm step, the optimum is near 20-24mm and the next arm should move to a different knob such as template_scale or crop_taper_mm.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Replaying this override set as the next parent.

## Pain: proud_r010_24mm_on_best

Subset: `3-2`.
Mechanism: Unkept proxy try (no_proxy_rise).
Intervention: overrides `{"parameters_sam.json": {"proud_radius_m": 0.1, "proud_residual_mm": 24.0}}`.
Rationale: The current parent (proxy 0.8389) uses proud_radius_m=0.1 and proud_residual_mm=20.0. Raising the residual from 6 to 20 mm has improved the proxy at almost every step: 0.8136 at 8, 0.8219 at 10, 0.8279 at 12, 0.8320 at 14, 0.8355 at 16, 0.8376 at 18 and 0.8389 at 20. Gains per step are shrinking (about +0.002 at 18 and +0.0014 at 20), and the 22 mm try reached 0.8395 but was rejected, so its gain over 20 mm was only about +0.0006, below the keep threshold. The curve is flattening, but a larger jump may clear the threshold where a 2 mm step did not, and the Stage-5 proud-lining drop is a low-risk knob that stays inside the SAM pack. I avoid the denoise gates (mask_theta_*, mask_r_*), which collapsed the labelled scan. I keep the K layout fixed and do not touch ring_label_shifts or ring_theta_split. Taking a 4 mm step to 24 mm tests whether the plateau continues to rise or turns over.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Replaying this override set as the next parent.

## Pain: proud_r010_6mm_on_best

Subset: `3-2`.
Mechanism: Unkept proxy try (no_proxy_rise).
Intervention: overrides `{"parameters_sam.json": {"proud_radius_m": 0.1, "proud_residual_mm": 6.0}}`.
Rationale: The current parent already carries the best-known SAM stack for this family (template_scale 1.02, K_height 860, crop_taper_mm 800, mirror_k_geometry false), and the only try so far on this subset, proud_residual_mm 8.0, left the proxy unchanged at 0.8136, which suggests that the residual threshold is too loose to drop any proud lining points. On the sibling scan 3-1 the same stage-5 proud drop gave the largest gains, and tightening the residual from 4 mm to 6 mm at radius 0.10 lifted mean IoU from 0.896 to 0.902 over the parent without the 8 mm setting ever being reached. I therefore move proud_residual_mm to 6.0 and keep proud_radius_m at 0.1, a single SAM-only change that leaves the denoising mask_r_* and mask_theta_* gates untouched, since moving them collapsed the 3-1 pack. This should raise pq_ret and sc_fill by trimming proud lining from block masks while keeping the K layout fixed, with no use of ring_label_shifts or ring_theta_split.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Replaying this override set as the next parent.

## Pain: proud_r012_20mm_on_best

Subset: `3-2`.
Mechanism: Unkept proxy try (no_proxy_rise).
Intervention: overrides `{"parameters_sam.json": {"proud_radius_m": 0.12, "proud_residual_mm": 20.0}}`.
Rationale: The proud residual sweep at radius 0.10 has flattened: 18mm to 20mm added about 0.0014, and 22mm and 24mm added under 0.001 each and were rejected. Pushing the residual higher again is unlikely to help, so this try changes the other axis of the same stage-5 drop. It widens the proud radius from 0.10 to 0.12 and holds the residual at 20mm, so the lining-drop neighbourhood includes slightly more surrounding points when judging a point as proud. This should reduce the remaining Background and K/A2 boundary errors that the residual alone cannot reach. It leaves the theta and radius denoise gates, the K layout and the ring label settings untouched, since the family experience shows those move the score sharply and the pack is already working. Template_scale 1.03 was already rejected, so it stays at 1.02.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Replaying this override set as the next parent.

## proud_residual_8mm_r010

Subset: `3-4`.
Mean proxy: **0.619**.
Intervention: overrides `{"parameters_sam.json": {"proud_radius_m": 0.1, "proud_residual_mm": 8.0}}`.
Rationale: The proud-lining drop at radius 0.10 has been the largest and most consistent gain on the labelled scan 3-1 (4mm gave 0.880 -> 0.896, 6mm gave 0.896 -> 0.902), and the current parent already carries proud_residual_mm=6.0 with proud_radius_m=0.1. The gain per step is shrinking (+0.016, then +0.006), so a single further step to 8mm is a measured continuation along that same axis rather than a jump, and it stays inside the proven direction. It touches only parameters_sam.json, so it leaves the denoise gates (mask_theta_*, mask_r_*) that caused the earlier collapses to 0.642/0.209/0.239 untouched, and it respects the fixed_order K layout by not using ring_label_shifts or ring_theta_split. The residual error is still mostly Background FN around K and A2, which a slightly more aggressive proud-point removal should reduce by sharpening the lining surface and lifting pq_ret and sc_fill; if 8mm overshoots and starts discarding true lining points, the proxy will fall and 6mm remains the parent.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Compact proxy does not rise above the parent by min_delta.

## proud_residual_10mm_r010

Subset: `3-4`.
Mean proxy: **0.626**.
Intervention: overrides `{"parameters_sam.json": {"proud_radius_m": 0.1, "proud_residual_mm": 10.0}}`.
Rationale: The current parent (proxy 0.6186, K_height=860, crop_taper_mm=800, template_scale=1.02, proud_radius_m=0.10) improved the proxy when proud_residual_mm was set to 8.0, and the family history shows the proud-lining drop as the largest single gain on the labelled scan, where raising the residual from 4mm to 6mm still helped. The one rejected try combined proud_residual_mm=6.0 with K_height=880, so it mixed a K height step beyond the 860 optimum with a lower residual, which makes it a poor test of the residual direction alone. This arm therefore changes only proud_residual_mm, continuing the upward trend by a modest 2mm step to 10mm at the same radius, and leaves K_height, template_scale, crop_taper_mm and every denoising parameter untouched, since the family pain history shows that mask_r_* and mask_theta_* edits collapse a working pack and reset the SAM depth scale. It respects the fixed_order K layout prior by not using ring_label_shifts or ring_theta_split.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Compact proxy does not rise above the parent by min_delta.

## proud_residual_12mm_r010

Subset: `3-4`.
Mean proxy: **0.631**.
Intervention: overrides `{"parameters_sam.json": {"proud_radius_m": 0.1, "proud_residual_mm": 12.0}}`.
Rationale: The proud-lining drop is the only axis on this pack with a clean monotone signal: holding radius at 0.10 m, residual 8 mm gave 0.6186 and 10 mm gave 0.6260, so the stage-5 drop is still under-shooting and the region it fills is short of ground truth — consistent with the parent's weak sc_fill (0.580) against a much healthier sc_edge (0.730), i.e. boundaries are roughly in the right place while the lining band itself is thin. The 6 mm leg was confounded with K_height=880 and rejected, so it does not contradict the trend. Extending the drop to 12 mm keeps every other knob of the 0.902-class parent untouched (template_scale 1.02, crop_taper_mm 800, K_height 860, mirror_k_geometry false, theta/radius mask gates and processing untouched), so any movement in pq_ret, sc_fill or sc_edge is attributable to this one step and a further 1-2 mm can be read off it; adversarial denoise moves such as mask_theta_low 1.20 or mask_r_high/low shifts remain off the table.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Compact proxy does not rise above the parent by min_delta.

## proud_residual_14mm_r010

Subset: `3-4`.
Mean proxy: **0.634**.
Intervention: overrides `{"parameters_sam.json": {"proud_radius_m": 0.1, "proud_residual_mm": 14.0}}`.
Rationale: The proud_residual_mm sweep at radius 0.10 has risen monotonically on this subset (8mm 0.6186, 10mm 0.6260, 12mm 0.6309), and the one rejected try (6mm combined with K_height 880) changed two knobs at once, so it says little about the residual itself. The current parent is at 12mm, and the gains are shrinking slowly (+0.0074, then +0.0050), which suggests the optimum may be a little higher but close. This arm is a single-knob micro-step to 14mm that leaves the K layout, template_scale, crop_taper_mm, K_height and all denoising and mask_r_*/mask_theta_* gates untouched, following the family pain notes about not moving those on a working pack. It is consistent with the K layout prior (fixed order, no ring_label_shifts or ring_theta_split). If the proxy falls, the 12mm point is likely near the peak for this subset.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Compact proxy does not rise above the parent by min_delta.

## proud_residual_16mm_r010

Subset: `3-4`.
Mean proxy: **0.637**.
Intervention: overrides `{"parameters_sam.json": {"proud_radius_m": 0.1, "proud_residual_mm": 16.0}}`.
Rationale: The proud-lining drop is the only knob on this parent that has moved the proxy monotonically: 8mm gave 0.6186, 10mm 0.6260, 12mm 0.6309, 14mm 0.6345, with sc_fill (0.588, the weakest feature) carrying most of the gain as the residual peels the lining surface off the SAM depth scale toward the designed profile. The step increments are decaying (+0.0073, +0.0050, +0.0035), so the knob is approaching saturation but has not crossed it — a 16mm step continues the same direction at roughly half the last increment, keeping the move small enough that it stays inside the regime where this arm has only ever gone up rather than the broken region the denoise-radius and theta-gate pains fell into. K_height was left at 860 deliberately: the one try that pushed it to 880 alongside a smaller residual regressed to 0.599, so the K row gate stays where the family experience says it is accepted, and no denoise band, theta gate, or layout shift is touched.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Compact proxy does not rise above the parent by min_delta.

## proud_residual_18mm_r010

Subset: `3-4`.
Mean proxy: **0.638**.
Intervention: overrides `{"parameters_sam.json": {"proud_radius_m": 0.1, "proud_residual_mm": 18.0}}`.
Rationale: The only signal that is still moving on this subset is the stage-5 proud lining drop: from 8 mm through 10, 12, 14 and 16 mm at proud_radius_m 0.10 the proxy rose monotonically (0.6186, 0.6260, 0.6309, 0.6345, 0.6366) with no plateau and no sc_fill collapse, so the residual is still under-shooting the true lining offset and the next legal step is 18 mm. The single rejected arm in this series was the one that coupled the drop with K_height 880, which broke the fixed-order K row prior, so K_height stays at 860, template_scale 1.02, crop_taper_mm 800, mirror_k_geometry false, and both the theta gate and the r-band masks are left untouched (the documented pain cases). Changing only proud_residual_mm keeps pq_ret and sc_edge where the parent has them while letting sc_fill absorb the remaining proud-surface gap.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Compact proxy does not rise above the parent by min_delta.

## proud_residual_20mm_r010

Subset: `3-4`.
Mean proxy: **0.639**.
Intervention: overrides `{"parameters_sam.json": {"proud_radius_m": 0.1, "proud_residual_mm": 20.0}}`.
Rationale: The proxy is still dominated by the weakest feature, sc_fill 0.591 versus sc_edge 0.730, and the only knob that has moved it on this subset is the stage-5 proud lining drop: 6 through 18 mm climbed monotonically (0.599, 0.6186, 0.6260, 0.6309, 0.6345, 0.6366, 0.6380) with the increments shrinking from ~0.020 to ~0.0015, so the curve is saturating but has not yet turned over and 20 mm is the next step inside the region already shown to be safe rather than a new regime. Everything in the working pack is left alone deliberately: K_height 880 was already rejected at this proud setting, and the family pain record shows the theta gate and mask_r band must not move on a 0.850-class pack. A single-step continuation keeps the replay chain intact, so if 20 mm also rises the drop residual is confirmed as the live axis and can be walked to its turning point; a fall would pin the plateau near 18 mm and hand the next arm to fill-side knobs such as crop taper.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Compact proxy does not rise above the parent by min_delta.

## proud_residual_24mm_r010

Subset: `3-4`.
Mean proxy: **0.641**.
Intervention: overrides `{"parameters_sam.json": {"proud_radius_m": 0.1, "proud_residual_mm": 24.0}}`.
Rationale: The proud-lining residual sweep on this parent is still monotone: 8/10/12/14/16/18/20 mm gave 0.6186, 0.6260, 0.6309, 0.6345, 0.6366, 0.6380, 0.6393, a smooth concave rise that has not yet turned over, and it acts on exactly the weak channel here (sc_fill 0.5926 versus sc_edge 0.7301 and pq_ret 0.6937) by letting the stage-5 proud drop carve the true lining boundary instead of leaving fill bleed. The step sizes are decaying roughly geometrically, so the next legal point is 24 mm rather than another 2 mm nudge, which would be inside the noise of the last increment; 24 mm extends the one axis that has never regressed on this subset while staying under the range where a 20 mm drop already saturates nothing. K_height is deliberately left at 860: the 880 companion try regressed hard to 0.5994, and all other knobs (mask_r_*, mask_theta_low) are barred by the recorded pain arms, so a single-axis extension keeps the attribution clean and the falsifier simple - if proxy at 24 mm does not exceed 0.6393, the sweep has peaked and the next arm should pivot to a different stage.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Compact proxy does not rise above the parent by min_delta.

## proud_residual_30mm_r010

Subset: `3-4`.
Mean proxy: **0.642**.
Intervention: overrides `{"parameters_sam.json": {"proud_radius_m": 0.1, "proud_residual_mm": 30.0}}`.
Rationale: The proud-lining drop is the only lever on this parent that has moved the proxy monotonically and safely: 8->24 mm steps go 0.6186, 0.6260, 0.6309, 0.6345, 0.6366, 0.6380, 0.6393, 0.6410, i.e. every increment along the sweep has been kept and never turned negative, with per-mm gain decaying roughly as expected from a smooth response curve (about 0.43e-3 per mm over the 20->24 leg). Current features show sc_fill 0.594 lagging sc_edge 0.730 and pq_ret 0.694, which is the signature of residual lining being dropped from the filled foreground rather than the mask boundary being mis-cut, exactly what a larger stage-5 residual targets. Extrapolating the saturating trend, 30 mm should add on the order of +0.002 and, more importantly, pins down where the curve turns over so the next arm can bracket the optimum; 24 mm is still on the rising side, so this remains a safe continuation rather than a gamble. Deliberately kept to a single knob: the one prior attempt at stacking a second SAM geometry change (K_height 880) on this parent collapsed to 0.599, and the family pain record shows denoise-band or theta-gate edits on a working pack reset the SAM depth scale (0.209-0.642), so mask_r_*, mask_theta_low and K_height stay untouched. No ring_label_shifts or ring_theta_split, preserving the fixed_order K layout prior.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Compact proxy does not rise above the parent by min_delta.

## Pain: proud32_template1p03

Subset: `3-4`.
Mechanism: Unkept proxy try (no_proxy_rise).
Intervention: overrides `{"parameters_sam.json": {"proud_residual_mm": 32.0, "template_scale": 1.03}}`.
Rationale: The proud-lining sweep on this parent is saturated: 24->0.6410, 30->0.6420, 40->0.6423, with the last step rejected for a gain of only ~0.0002, so further pushing proud_residual_mm alone buys essentially nothing and the 40mm rejection marks the top of that curve. The weakest proxy feature is sc_fill at 0.595 (vs sc_edge 0.730, pq_ret 0.694), and in the continuous family the fill/edge side has consistently responded to growing K/AB templates rather than to the residual drop. I therefore park the residual just past the current optimum at 32 mm, which stays inside the flat 30-40 plateau without risking the rejected-edge side, and spend the remaining movement on a single conservative template_scale step of 1.02 -> 1.03. That is deliberately half the 1.05 that failed earlier when stacked with a 34 mm residual; keeping the residual near its optimum and the template growth mild separates the two effects so the fill gain is not masked. This touches only SAM-side template and proud geometry and leaves the denoise gates (mask_theta_low, mask_r_low, mask_r_high) and the K layout prior untouched, which is where the documented 0.209-0.642 collapses came from.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Replaying this override set as the next parent.

## Pain: proud_radius_150_res30

Subset: `3-4`.
Mechanism: Unkept proxy try (no_proxy_rise).
Intervention: overrides `{"parameters_sam.json": {"proud_radius_m": 0.15, "proud_residual_mm": 30.0}}`.
Rationale: The residual axis is exhausted at this parent: 8->30mm climbed monotonically but with sharply diminishing returns (0.6186 to 0.6420, only +0.001 per 4mm past 16mm) and 40mm fell to 0.6422-mark rejection, while template_scale 1.03/1.05 stacked on 32/34mm both regressed — so pushing residual or template harder buys nothing. The binding term is sc_fill 0.595 against sc_edge 0.730 and pq_ret 0.694, i.e. the proud band is landing on the right boundary but not filling the block interiors consistently ring to ring. proud_radius_m moves the placement of the whole proud arc, re-sampling every one of the six segment templates at once along the radial direction rather than nudging one boundary, which is the only untried lever with that global fill effect; it has stayed at 0.10 through every arm so far. I take a moderate step 0.10->0.15 and hold residual at the current 30mm best rather than re-tuning both, so the radial displacement staying roughly comparable isolates the radius effect and keeps a clean read for the next step (either 0.20 or back to 0.125 with residual re-opened). I deliberately avoid mask_r_* and mask_theta_low, which the family record shows collapse this pack (0.21/0.24/0.64), and avoid K_height 880, already rejected when stacked with a residual change.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Replaying this override set as the next parent.

## Pain: proud_residual_40mm_r010

Subset: `3-4`.
Mechanism: Unkept proxy try (no_proxy_rise).
Intervention: overrides `{"parameters_sam.json": {"proud_radius_m": 0.1, "proud_residual_mm": 40.0}}`.
Rationale: The proud-lining drop has been the only knob on this subset to move the proxy monotonically upward (8mm 0.619 -> 14mm 0.634 -> 20mm 0.639 -> 24mm 0.641 -> 30mm 0.642), so the residual is still under-cut for the compact proxy even though the per-step gain is shrinking (roughly +0.0017 per 4mm near 22mm, ~+0.0011 from 24 to 30mm). Because sc_fill (0.595) is by far the weakest of the three components and pq_ret/sc_edge already sit at 0.694 and 0.730, dropping the proud surface further is the most direct way to recover the missing area without disturbing the K row gate, template scale, crop taper or the theta/r masks that the family pain list shows are fatal to touch on a working pack; K_height=880 also blew up (0.599) so K geometry stays where it is. This arm extends the same sweep one step past the best kept point to locate the plateau rather than resetting anything, and if the gain vanishes between 30 and 40mm the peak is bracketed and radius 0.1 versus a slightly larger proud_radius_m becomes the next thing to probe.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Replaying this override set as the next parent.

## Pain: proud_residual_6mm_r010_with_k_height_880

Subset: `3-4`.
Mechanism: Unkept proxy try (no_proxy_rise).
Intervention: overrides `{"parameters_sam.json": {"K_height": 880.0, "proud_radius_m": 0.1, "proud_residual_mm": 6.0}}`.
Rationale: The current parent already carries the stage-5 proud-lining drop at radius 0.10 with an 8 mm residual, which was kept at an unchanged proxy of 0.6186. On scan 3-1 the same radius improved most at a 6 mm residual (0.896 at 4 mm, then 0.902 at 6 mm), so I move the residual from 8 mm back to 6 mm to keep more genuine lining surface while still dropping proud outliers. K_height has risen steadily from 823.8 to 840 to 860 with gains in K-block IoU, so I add one more small step to 880 to target the residual K false negatives, which remain mostly Background. I leave all mask_r_* and mask_theta_* denoise gates untouched, since moving them on a working pack caused large drops, and I leave ring_label_shifts and ring_theta_split unset per the fixed K layout.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Replaying this override set as the next parent.

## Pain: template_1p03_hold_proud_30mm

Subset: `3-4`.
Mechanism: Unkept proxy try (no_proxy_rise).
Intervention: overrides `{"parameters_sam.json": {"template_scale": 1.03}}`.
Rationale: The proud-lining sweep is saturating: residual 8->24mm climbed monotonically to 0.641 and 30mm gave the current 0.642029 parent, while 40mm was rejected, so further residual push buys nothing. The remaining headroom is in sc_fill (0.595), the weakest term, which points at under-sized K/AB templates rather than geometry offsets; dev-family experience shows template growth lifts exactly the K and B1 fill that sc_fill rewards. The earlier 1.03 attempt was confounded with proud_residual 32mm, already inside the rejected band, so this arm holds the parent's proud_radius_m 0.10 and proud_residual_mm 30.0 and moves template_scale alone to 1.03. Denoise knobs stay untouched, consistent with the documented pain that mask_theta_low 1.55->1.20 and mask_r_* shifts collapse the run (0.209/0.239) by resetting the depth scale; crop_taper 800 and K_height 860 are kept because 880 was rejected. If 1.03 overshoots, the next legal step is 1.015 rather than any radius or theta edit.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Replaying this override set as the next parent.

## Pain: template_scale_1p05_proud_34mm

Subset: `3-4`.
Mechanism: Unkept proxy try (no_proxy_rise).
Intervention: overrides `{"parameters_sam.json": {"proud_residual_mm": 34.0, "template_scale": 1.05}}`.
Rationale: The proud-residual sweep has flattened: 20->24->30 mm each added only ~0.002-0.003 proxy and 40 mm added 0.0002, so the residual is no longer where the remaining headroom lives and another millimetre there buys almost nothing. The binding weakness is now sc_fill at 0.595 (versus sc_edge 0.730 and pq_ret 0.694), and the family experience attributes exactly that failure mode to K/AB partners landing on Background, which is a template-coverage deficit rather than a depth-offset one; the validated 1.02 step already showed template growth converts those Background false negatives into fill. I therefore push template_scale to 1.05, a moderate increment over the proven 1.02 rather than a jump, so the K and AB templates reach the residual Background band without swallowing neighbouring segments and eroding pq_ret, and I hold the geometry settings (K_height 860, crop_taper_mm 800, mirror_k_geometry false) untouched since each was a verified gain on this parent. The proud_residual 34 mm is only a small continuation to sit mid-way on the plateau rather than resetting it, keeping the stage-5 drop in the region that scored best while the template change supplies the actual movement. This stays inside the fixed_order K layout, does not touch ring_label_shifts or ring_theta_split, and avoids every recorded pain arm (the theta gate and mask_r_* edits) as well as the K_height 880 variant that was rejected when combined with a residual change.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Replaying this override set as the next parent.

## proud_r010_8mm_k880

Subset: `3-5`.
Mean proxy: **0.547**.
Intervention: overrides `{"parameters_sam.json": {"K_height": 880.0, "proud_radius_m": 0.1, "proud_residual_mm": 8.0}}`.
Rationale: The parent already sits on the strongest validated trajectory in this family, but the compact proxy is lopsided: sc_fill (0.548) lags pq_ret (0.674) and sc_edge (0.657), so the binding constraint is under-covered lining surface rather than spurious detections, and the PQ×SC interaction term therefore rewards any gain in fill far more than an equivalent edge or precision gain. The stage-5 proud-lining drop has been the single largest step on this parent (0.880 -> 0.896 -> 0.902 mean IoU) and it works by exposing the thin proud residual that the segment masks were swallowing, so continuing that same residual sweep from 6.0 to 8.0 mm at the unchanged 0.10 m radius is the lowest-variance way to reclaim the remaining fill on the lining crown without disturbing the underlying geometry, templates, or depth scale. Pairing it with a matched K_height micro-step from 860 to 880 continues the K row walk that has moved monotonically upward (823.8 -> 840 -> 860, K-block 0.786 -> 0.858) and targets the residual K false negatives at r ~2.92, theta [8.5, 10.0) that are still labelled Background; the two edits act on disjoint failure modes, K on the vertical gate and proud on the surface offset, so a regression in one does not mask the other and the step stays readable. Everything else is deliberately frozen: the theta gate stays at 1.55 and the radial band stays at 2.85/3.00 because those denoise edits reset the SAM depth-image scale and collapsed to 0.209-0.642 in prior tries, and ring_label_shifts / ring_theta_split stay unused under the fixed-order K layout prior. If sc_fill fails to move, the next lever to test is extra_ring_segments, not a further denoise excursion.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Compact proxy does not rise above the parent by min_delta.

## proud_r010_10mm_on_k880

Subset: `3-5`.
Mean proxy: **0.553**.
Intervention: overrides `{"parameters_sam.json": {"proud_radius_m": 0.1, "proud_residual_mm": 10.0}}`.
Rationale: The current parent already carries K_height 880, crop_taper 800, template_scale 1.02 and a proud drop at r=0.10 with 8mm residual; its weakest proxy feature is sc_fill (0.559) with sc_edge 0.658 and pq_ret 0.674, i.e. coverage of the lining surface, not edge localisation, is what caps the score. The proud-lining residual is the one knob on this arm that has moved every metric monotonically (4mm -> 6mm -> 8mm all gained, and the class IoUs of A1/A3/B1/B2/Background/K rose together), and it works through the depth scale rather than through segmentation prompts, so a single further micro-step to 10mm at the same 0.10 radius tests whether that trend is still open without re-tuning geometry. The rejected try moved three knobs at once (K_height 900, crop_taper 900, template_scale 1.03) and lost ground, so this proposal deliberately changes exactly one parameter and leaves the K row gate, the theta gate and the mask_r_* denoise band untouched — the recorded pain cases show those denoise edits collapse the run and reset the SAM depth scale.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Compact proxy does not rise above the parent by min_delta.

## proud_r010_12mm_on_k880

Subset: `3-5`.
Mean proxy: **0.556**.
Intervention: overrides `{"parameters_sam.json": {"proud_radius_m": 0.1, "proud_residual_mm": 12.0}}`.
Rationale: The proud-lining drop has been the strongest lever on this family: on scan 3-1 raising proud_residual_mm from 4 to 6 mm at radius 0.10 gave 0.896 to 0.902, and on this subset 8 mm and then 10 mm at the same radius each raised the proxy (0.5473 to 0.5526) while keeping K_height=880, template_scale=1.02 and crop_taper_mm=800 fixed. The trend is still monotonic and the gain is shrinking, so one more step to 12 mm tests whether the optimum has been passed without moving anything risky. I deliberately avoid the denoise gates (mask_theta_*, mask_r_*), which collapsed a working pack, and avoid K_height, crop_taper and template_scale jumps, since the combined k900/taper900/ts1.03 arm was rejected. This changes only proud_residual_mm, leaving proud_radius_m at 0.10, so any change in proxy is attributable to that single knob.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Compact proxy does not rise above the parent by min_delta.

## proud_r010_14mm_on_k880

Subset: `3-5`.
Mean proxy: **0.559**.
Intervention: overrides `{"parameters_sam.json": {"proud_radius_m": 0.1, "proud_residual_mm": 14.0}}`.
Rationale: The proud-lining residual has been the only knob that has kept lifting the proxy on this subset, with each step up improving it (8mm 0.547, 10mm 0.553, 12mm 0.556), and the same stage-5 drop was the largest gain on scan 3-1 (0.880 to 0.902 as the residual went from 4mm to 6mm). The returns are shrinking, so a small further step to 14mm from the current parent is the safest next move. It leaves K_height at 880, template_scale at 1.02, crop_taper_mm at 800 and mirror_k_geometry off, and it does not touch any mask_theta or mask_r denoise values, which collapsed the score on the working pack. The falsifier is a proxy at or below 0.5564, which would mean the optimum residual is near 12mm.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Compact proxy does not rise above the parent by min_delta.

## proud_r010_16mm_on_k880

Subset: `3-5`.
Mean proxy: **0.561**.
Intervention: overrides `{"parameters_sam.json": {"proud_radius_m": 0.1, "proud_residual_mm": 16.0}}`.
Rationale: The proud_residual_mm sweep at radius 0.10 has risen monotonically on this subset (8mm 0.547, 10mm 0.553, 12mm 0.556, 14mm 0.559), and the same knob produced the largest gains on the labelled 3-1 scan (0.880 to 0.896 to 0.902 across 4mm and 6mm). The marginal gain per step is shrinking (about +0.004, +0.0026 per 2mm), so 16mm is a small, low-risk continuation that stays within the SAM-only parameters and does not touch the denoising mask_r_* or mask_theta_* gates that collapsed the pack in earlier pain cases. K_height, template_scale and crop_taper_mm are left at their current parent values, since the combined k900/ts1.03/taper900 try was rejected. If 16mm falls, the optimum lies near 14mm and the next try should move to a different residual such as proud_radius_m.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Compact proxy does not rise above the parent by min_delta.

## proud_r010_18mm_on_k880

Subset: `3-5`.
Mean proxy: **0.562**.
Intervention: overrides `{"parameters_sam.json": {"proud_radius_m": 0.1, "proud_residual_mm": 18.0}}`.
Rationale: The proud_residual_mm sweep at radius 0.10 has improved the proxy at every step on this subset (8mm 0.5473, 10mm 0.5526, 12mm 0.5564, 14mm 0.5590, 16mm 0.5607), though the gains are shrinking (+0.0026 then +0.0018). On the labelled scan 3-1 the same stage-5 proud lining drop was the largest single gain in the family history (0.880 to 0.902), so the lever is well supported. The parent already has K_height=880, crop_taper_mm=800, template_scale=1.02 and mirror_k_geometry=false, and the family notes warn against touching the mask_r_* or mask_theta_* denoise gates. This arm therefore continues the one monotone trend with a small 2mm step, changing only proud_residual_mm and keeping everything else on the current parent. If the curve has peaked, the proxy will fall and the arm will be rejected, which gives a clean bracket for the optimum.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Compact proxy does not rise above the parent by min_delta.

## proud_r010_20mm_on_k880

Subset: `3-5`.
Mean proxy: **0.563**.
Intervention: overrides `{"parameters_sam.json": {"proud_radius_m": 0.1, "proud_residual_mm": 20.0}}`.
Rationale: The proud_residual_mm sweep at radius 0.10 on the current parent (K_height=880, template_scale=1.02, crop_taper_mm=800) has risen monotonically from 8 mm to 18 mm. Every step was kept and the proxy gain is shrinking (0.5590 to 0.5607 to 0.5620). The sibling development scan 3-1 showed the same pattern, where raising the residual from 4 mm to 6 mm still gave a gain. Taking one more 2 mm step to 20 mm continues the same lever on the current parent without touching the denoise gates (mask_theta_*, mask_r_*), which cost heavily on the working pack, and without changing the K layout. The expected gain is small. If the proxy flattens or falls, the next arm should leave this sweep and try a micro-step on K_height or crop_taper_mm instead.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Compact proxy does not rise above the parent by min_delta.

## proud_r010_24mm_on_k880

Subset: `3-5`.
Mean proxy: **0.564**.
Intervention: overrides `{"parameters_sam.json": {"proud_radius_m": 0.1, "proud_residual_mm": 24.0}}`.
Rationale: The proud_r010 residual sweep on the current parent (K_height=880, template_scale=1.02, crop_taper_mm=800, mirror_k_geometry=false) has risen monotonically and every step was kept: 8mm 0.5473, 10mm 0.5526, 12mm 0.5564, 14mm 0.5590, 16mm 0.5607, 18mm 0.5620, 20mm 0.5630. The gains are shrinking (about +0.0018, +0.0012, +0.0010), so the curve is flattening and a larger step than before is unlikely to overshoot. Moving from 20mm to 24mm tests whether the plateau has a further small gain before it turns. This stays inside the stage-5 proud lining drop mechanism that gave the largest ground-truth jumps on scan 3-1 (0.880 to 0.902), and it avoids the denoise and theta-gate edits that collapsed the working pack. It leaves the K layout, ring_label_shifts and ring_theta_split untouched, as required for fixed_order. If 24mm does not beat 0.5630, the proud residual is near its optimum and the next move should be a small K_height or crop_taper_mm adjustment instead.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Compact proxy does not rise above the parent by min_delta.

## proud_r010_32mm_on_k880

Subset: `3-5`.
Mean proxy: **0.565**.
Intervention: overrides `{"parameters_sam.json": {"proud_radius_m": 0.1, "proud_residual_mm": 32.0}}`.
Rationale: The proud-lining residual sweep at radius 0.10 has risen monotonically on the proxy from 8mm (0.547) through 24mm (0.5642), with gains shrinking each step (+0.0013 at 24mm, then +0.0007 at 28mm). The 28mm step was rejected, most likely because its gain fell below the keep threshold rather than because the score fell, so the curve is flattening but has not turned over. A single larger step to 32mm tests whether the gain is still positive without touching the denoise gate or mask_r_*, both of which the family experience shows collapse a working pack. The change stays inside the proud drop stage, which gave the largest ground-truth gains on scan 3-1 (0.880 to 0.902), keeps K_height at 880 and template_scale at 1.02 on the current parent, and respects the fixed-order K layout by not using ring_label_shifts or ring_theta_split.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Compact proxy does not rise above the parent by min_delta.

## template_scale_1p03_on_proud32

Subset: `3-5`.
Mean proxy: **0.567**.
Intervention: overrides `{"parameters_sam.json": {"template_scale": 1.03}}`.
Rationale: The current parent (proxy 0.5653) has K_height=880, crop_taper_mm=800, template_scale=1.02 and proud_residual_mm=32 at radius 0.10. The proud residual sweep has gone up steadily from 8 to 32 mm and is now flattening, with 28 mm rejected and each step adding well under 0.001. K_height moves are not paying off here, since 860 fell to 0.5606 and the K900/taper900/scale 1.03 bundle fell to 0.5375. That bundle changed three knobs at once, so it does not show whether template_scale alone is at fault. On scan 3-1, template_scale 1.02 gave a clean gain of +0.011 by growing the K/AB templates against Background false negatives. This arm tests one more small step of 0.01 in isolation, leaving K_height, crop_taper_mm and the proud settings untouched. It stays well away from the mask_r_* and mask_theta_* denoise edits that collapsed the score in earlier experience. If the proxy does not rise above 0.5653, template_scale should stay at 1.02 and the next knob to try is a small angle adjustment or a finer proud_residual_mm step.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Compact proxy does not rise above the parent by min_delta.

## proud_r010_30mm_on_ts1p03_k_snap

Subset: `3-5`.
Mean proxy: **0.568**.
Intervention: overrides `{"parameters_sam.json": {"crop_taper_mm": 850, "proud_radius_m": 0.1, "proud_residual_mm": 34.0}}`.
Rationale: The proud residual sweep on the current parent (template_scale 1.03, K_height 880) has flattened: 36mm and 40mm gave only +0.0001 to +0.0002 proxy and were rejected, so the residual is near its plateau at about 32 to 34mm and I take a midpoint of 34mm rather than repeating a rejected value. The development scan 3-1 showed crop_taper_mm 800 as a consistent small gain (0.879 to 0.880) and the current parent already uses 800. The jump to 900 was only tested together with K_height 900 and a different template scale, so it was confounded and rejected for K reasons, not for taper. A moderate step to 850 isolates the taper effect on the parent with K_height left at the kept 880, which should trim edge spill at the lining boundaries and lift sc_edge (currently 0.652, the weakest feature) while keeping pq_ret stable. I avoid any denoising mask_r_* or mask_theta_* edits, which collapsed the pack on 3-1, and I leave K_height and mirror_k_geometry alone since k860 was rejected and K stays in fixed order.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Compact proxy does not rise above the parent by min_delta.

## template_scale_1p04_on_proud34

Subset: `3-5`.
Mean proxy: **0.572**.
Intervention: overrides `{"parameters_sam.json": {"template_scale": 1.04}}`.
Rationale: The current parent (proxy 0.568) was reached by raising proud_residual_mm to 34 at radius 0.10 and template_scale to 1.03, and both proud_residual_mm steps at 36 and 40 were rejected, so the proud axis is saturated. Lowering K_height to 860 was rejected twice and raising it to 900 was rejected, so K_height stays at 880. The one axis that has paid off and has not been probed past its current value is template_scale: 1.03 gave +0.0016 over 1.00 at the 32mm proud setting, and on the labelled scan 3-1 the move from 1.00 to 1.02 raised mean IoU from 0.861 to 0.872 with residual K/B1 false negatives being Background, which points to templates still slightly small. A single 0.01 step to 1.04 on the current parent is a small, reversible move that keeps the denoise gates (mask_r_*, mask_theta_*) untouched, which the pain history shows must not change, and it avoids the K layout keys that the fixed_order prior forbids.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Compact proxy does not rise above the parent by min_delta.

## template_scale_1p05_on_ts1p04

Subset: `3-5`.
Mean proxy: **0.584**.
Intervention: overrides `{"parameters_sam.json": {"template_scale": 1.05}}`.
Rationale: The last kept step, template_scale 1.03 to 1.04, raised the proxy from 0.5680 to 0.5720, which is the largest gain in the recent tries. Template scale grows the K/AB templates, and it was also the first knob to help on the labelled scan 3-1 (0.861 to 0.872). The proud_residual_mm sweep has saturated: 36mm and 40mm were rejected, so the current 34mm is near its peak. Lowering K_height to 860 was rejected twice, and the taper and K_height 900 combination was rejected, so I am leaving both alone. Denoise mask_r_* and mask_theta_low edits are known to collapse the pack and are excluded. I am therefore taking one more small step of 0.01 on template_scale, with all other parameters held at the current parent, so the effect is isolated and easy to reject if the proxy does not rise.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Compact proxy does not rise above the parent by min_delta.

## template_scale_1p06_on_ts1p05

Subset: `3-5`.
Mean proxy: **0.604**.
Intervention: overrides `{"parameters_sam.json": {"template_scale": 1.06}}`.
Rationale: The last three kept arms each raised the proxy by growing template_scale (1.03 to 1.04 to 1.05), and the 1.04 to 1.05 step gave the largest gain so far (0.572 to 0.584), so the trend has not saturated. On the labelled scan the same knob was the first real gain on the continuous pack, with residual K/B1 false negatives being Background that a larger K/AB template absorbs. The proud_residual_mm sweep has flattened at 34 mm (36 and 40 mm were rejected), K_height moves at 860 and 900 were rejected on this subset, and the mask_r_* and mask_theta_* denoise edits are known to collapse a working pack, so I leave them alone. This is a single-key micro-step from the current parent with all other parameters unchanged, so a drop would clearly point to the scale ceiling being near 1.05.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Compact proxy does not rise above the parent by min_delta.

## template_scale_1p07_on_ts1p06

Subset: `3-5`.
Mean proxy: **0.628**.
Intervention: overrides `{"parameters_sam.json": {"template_scale": 1.07}}`.
Rationale: The last four kept arms were a monotone template_scale climb (1.03 -> 1.04 -> 1.05 -> 1.06), and the gains accelerated (+0.005, +0.012, +0.021), so the proxy has not yet plateaued along this axis. On scan 3-1 the same knob was the first real gain (1.02 grew K/AB templates against residual Background FN), and the K layout is fixed order, so a slightly larger template is consistent with the residual K/B1 Background misses. This is a one-step increase from the current 1.06 parent that touches nothing else: it does not move mask_r_* or mask_theta_*, which the family pain notes show collapse a working pack, and it avoids K_height changes, which were rejected on this subset (860 lowered the proxy twice). If 1.07 overshoots, the next arm can back off to 1.065 or move crop_taper_mm instead.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Compact proxy does not rise above the parent by min_delta.

## template_scale_1p08_on_ts1p07

Subset: `3-5`.
Mean proxy: **0.643**.
Intervention: overrides `{"parameters_sam.json": {"template_scale": 1.08}}`.
Rationale: The last five template_scale steps (1.03 to 1.07) each raised the proxy, and the gains grew from +0.005 to +0.012, +0.021 and +0.024, so the response has not flattened yet. Growing the K/AB templates is also the knob that worked on the labelled 3-1 pack, where residual K and B1 false negatives were mostly Background. This arm takes one more small step to 1.08 and leaves everything else unchanged, including the K_height, proud_residual_mm and crop_taper_mm values that earlier tries already settled. It avoids the denoise and mask_r/mask_theta edits that collapsed the score, and it does not use ring_label_shifts or ring_theta_split, which the fixed-order K layout rules out. If the gain turns negative, template_scale 1.07 is the peak and the next arm should move to a different residual knob.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Compact proxy does not rise above the parent by min_delta.

## template_scale_1p09_on_ts1p08

Subset: `3-5`.
Mean proxy: **0.661**.
Intervention: overrides `{"parameters_sam.json": {"template_scale": 1.09}}`.
Rationale: The proxy has risen on every template_scale step from 1.03 to 1.08 (0.567 -> 0.572 -> 0.584 -> 0.604 -> 0.628 -> 0.643), and the per-step gain is still large at the last step (+0.015), so the trend has not saturated. Larger K/AB templates keep recovering residual K and B1 false negatives, which are mostly Background. This try changes only template_scale by one 0.01 step to 1.09 on the current parent, so any change in the proxy is attributable to it. It avoids the known-bad moves: mask_r_*, mask_theta_*, and K_height changes to 860/900, which were all rejected. It also leaves proud_residual_mm at 34 and crop_taper_mm at 850, since further proud and taper edits gave rejected or near-zero gains, and it does not touch ring_label_shifts or ring_theta_split, per the fixed-order K layout.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Compact proxy does not rise above the parent by min_delta.

## crop_taper_900_on_ts1p09

Subset: `3-5`.
Mean proxy: **0.665**.
Intervention: overrides `{"parameters_sam.json": {"template_scale": 1.1}}`.
Rationale: The template_scale ladder has risen at every step from 1.03 to 1.09 (0.567 to 0.661), with the last steps adding about 0.018 to 0.024 each, so it has not saturated. Residual-based knobs such as proud_residual_mm have already been tried on this parent and rejected, as have K_height moves (860 and 900 both hurt on this subset). Denoise and mask_r/mask_theta edits are ruled out by the pain history. The next smallest step along the one consistently productive axis is template_scale 1.10, which grows the K and AB templates slightly further to recover the remaining Background false negatives around K and B1, while keeping all other parameters on the current parent.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Compact proxy does not rise above the parent by min_delta.

## template_scale_1p11_on_ts1p10

Subset: `3-5`.
Mean proxy: **0.668**.
Intervention: overrides `{"parameters_sam.json": {"template_scale": 1.11}}`.
Rationale: Raising template_scale one step at a time from 1.03 to 1.10 has lifted the proxy at nearly every step (1.09 to 1.10 gave +0.004). The 1.08 to 1.09 step gave +0.018, so the gain is shrinking but still positive, and 1.11 is the natural next step on the current parent. Scan 3-1 also found larger K/AB templates reduced the residual K/B1 Background misses, and that effect should carry over to this subset. I am leaving the denoise gates (mask_r_*, mask_theta_*) alone, since moving them collapsed a working pack on 3-1. I am also leaving K_height alone, because 860 was rejected twice here. A single small step keeps the result attributable, and if 1.11 does not beat 0.6653 the next options are crop_taper_mm 800 or a smaller proud_residual_mm.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Compact proxy does not rise above the parent by min_delta.

## k_height_860_on_ts1p11

Subset: `3-5`.
Mean proxy: **0.674**.
Intervention: overrides `{"parameters_sam.json": {"K_height": 860.0}}`.
Rationale: The current parent (proxy 0.668) keeps K_height at 880 while template_scale has climbed steadily to 1.11, and each template_scale step has been kept. On the labelled scan 3-1, K_height steps below the 823.8 baseline value (840, then 860) each raised mean IoU and reduced residual K FN, and K-block IoU gained most from the later proud and taper steps. The earlier k860 try on proud32mm was rejected, but it ran at template_scale 1.00 with a much smaller K/AB template. The grown templates at 1.11 shift the K/B1 boundary, so K_height now has a different optimum, and a small 20 mm step from 880 to 860 is a low-risk probe that touches only the K template height. It avoids the mask_r_* and mask_theta_* denoise knobs that collapsed the working pack, and it does not use ring_label_shifts or ring_theta_split, which the fixed_order K layout rules out.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Compact proxy does not rise above the parent by min_delta.

## crop_taper_800_on_k860

Subset: `3-5`.
Mean proxy: **0.679**.
Intervention: overrides `{"parameters_sam.json": {"crop_taper_mm": 800}}`.
Rationale: The current parent sits at proxy 0.674 after a long run of kept steps on template_scale (now 1.11) and K_height 860, while the 3-1 development scan showed the strongest late-stage gains from the crop taper and proud-lining knobs. On the dev scan, lowering crop_taper_mm from the 850 range to 800 on top of K_height 860 lifted mean IoU from 0.879 to 0.880, and the proud residual at 34 mm is already tuned for this subset, so I leave it alone. This is a single, small SAM-only move that does not touch mask_r_*, mask_theta_* or any denoise gate, which the family pain list marks as destructive. It keeps K_height at the kept value of 860 (880 was rejected), keeps template_scale at 1.11, and leaves ring_label_shifts and ring_theta_split unset per the fixed-order K layout. The expected effect is a slightly tighter crop edge that reduces Background leakage into K and B1 without shrinking the grown templates, which should nudge sc_edge and pq_ret up together.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Compact proxy does not rise above the parent by min_delta.

## template_scale_1p12_on_ts1p11

Subset: `3-5`.
Mean proxy: **0.684**.
Intervention: overrides `{"parameters_sam.json": {"template_scale": 1.12}}`.
Rationale: Template_scale has been the most reliable lever on this subset: every step from 1.03 to 1.11 was kept, and the proxy rose from about 0.567 to 0.668, with the 1.06 to 1.09 steps adding roughly 0.015 to 0.024 each. The 1.10 to 1.11 step gained less (about 0.003), which suggests the curve is flattening but has not turned over. Because K_height 860 and crop_taper_mm 800 are now in place, the scaled K and AB templates may interact differently with them, so one more 0.01 step is a small, low-risk move. The proud_residual_mm retries (30 mm on the 1.09 and taper 800 parents) were rejected by small margins, so I'm leaving that setting and the denoise mask_r_* and mask_theta_* gates alone, since the family experience shows large drops from moving them. If 1.12 is rejected, the next candidate would be a small crop_taper_mm step such as 750 or a K_height of 850.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Compact proxy does not rise above the parent by min_delta.

## template_scale_1p13_on_ts1p12

Subset: `3-5`.
Mean proxy: **0.685**.
Intervention: overrides `{"parameters_sam.json": {"template_scale": 1.13}}`.
Rationale: The template_scale ladder has risen at every step from 1.03 to 1.12 (proxy 0.5669 to 0.6837), with the latest steps still adding about 0.005 to 0.018 each, and the ground-truth family history confirms that growing K/AB templates cuts residual K/B1 FN that is mostly Background. The current parent is at 1.12 with K_height 860, crop_taper 800 and proud_residual 34 mm, so the next one-step increment to 1.13 keeps every other validated setting untouched and avoids the radical denoise edits (mask_theta_*, mask_r_*) that collapsed the pack. Proud residual and K_height retries have repeatedly been rejected on this parent, so the single-knob template_scale micro-step is the safest move that can still raise pq_ret and sc_fill.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Compact proxy does not rise above the parent by min_delta.

## proud_r010_32mm_on_ts1p13_k860_taper800

Subset: `3-5`.
Mean proxy: **0.688**.
Intervention: overrides `{"parameters_sam.json": {"proud_radius_m": 0.1, "proud_residual_mm": 32.0, "template_scale": 1.125}}`.
Rationale: The parent sits at proxy 0.6855 with template_scale 1.13, K_height 860, crop_taper_mm 800 and proud_residual_mm 34 at radius 0.10. Template scale has been climbing steadily and peaked at 1.13, since 1.14 fell to 0.6787 and 1.135 with taper 750 also fell, so the optimum lies between 1.12 and 1.14, and the family history shows the proud residual and template scale interact. Residual 28 was rejected at 0.6850 and 38 at 0.6856, a hair above the parent but still rejected, which suggests the proud residual surface is flat around 34 and the gain must come from a joint move. This arm makes a small joint step: template_scale 1.125 and proud_residual_mm 32, both inside the explored neighbourhood, so it should avoid the sharp drops seen at larger template scales. It leaves the denoising mask_r_* and mask_theta_* gates, K_height and crop_taper_mm untouched, because the family history shows those either collapse the score or are already at their local optimum. The expected gain is small but positive for the PQ and fill terms if the interaction between template size and the proud residual is smooth.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Compact proxy does not rise above the parent by min_delta.

## Pain: ab_height_3348_on_parent

Subset: `3-5`.
Mechanism: Unkept proxy try (no_proxy_rise).
Intervention: overrides `{"parameters_sam.json": {"AB_height": 3348.0}}`.
Rationale: The parent has already been pushed hard on template_scale, K_height, crop_taper_mm and the proud residual, and further micro-steps on those keys have mostly been rejected, so they look saturated. AB_height in parameters_sam.json has not been tried and sits at 3346.8, slightly above the detecting value of 3346.68. A2 is the weakest class in the labelled replays (about 0.825), and its false negatives are mostly Background, which points to a small vertical shortfall in the A/B templates. A 1.2 mm step is a small, local change that leaves the denoise gate and mask_r_* alone, which the pain list says must not be touched. It keeps K_height 860, template_scale 1.125, crop_taper_mm 800 and proud 0.10 m / 32 mm intact. If it helps, A2 and B1 fill and edge should rise without hurting K.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Replaying this override set as the next parent.

## Pain: k860_on_proud32mm

Subset: `3-5`.
Mechanism: Unkept proxy try (no_proxy_rise).
Intervention: overrides `{"parameters_sam.json": {"K_height": 860.0}}`.
Rationale: The proud_residual_mm sweep has nearly saturated: each 4 mm step from 24 to 32 now adds only about 0.0003 to the proxy, so a further increase is unlikely to help. The parent currently uses K_height 880, which came from an early arm. On the labelled scan 3-1, K_height 860 was the best K step (0.874 to 0.879, with B1 and K IoU rising), while 900 together with other changes was rejected here. Stepping K_height down to 860 on the current parent is a single-knob change that stays inside the range the labelled scan supports. It should tighten the K template and raise sc_fill and sc_edge without touching the denoise mask or the unfolding parameters, which the pain history says to leave alone.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Replaying this override set as the next parent.

## Pain: k900_ts1p03_taper900

Subset: `3-5`.
Mechanism: Unkept proxy try (no_proxy_rise).
Intervention: overrides `{"parameters_sam.json": {"K_height": 900.0, "crop_taper_mm": 900, "template_scale": 1.03}}`.
Rationale: The current parent is the proud-drop arm at K_height 880 with the 6mm result extrapolated to 8mm, and sc_fill (0.559) is by far the weakest of the three proxy features while pq_ret (0.674) and sc_edge (0.658) already sit higher, so the next move should widen and better fill the predicted segment footprints rather than chase more boundary contrast. K_height has been the most reliably monotone knob on this continuous pack (840 -> 860 -> 880 each rose, and K-block IoU climbed 0.786 -> 0.858 as it moved), so one more step to 900 extends that ladder toward the residual K false negatives that still live in the theta [8.5,10) band without touching any geometry that previously collapsed the run. template_scale 1.02 -> 1.03 keeps the earlier 0.861 -> 0.872 template growth going one notch further to convert Background-labelled FN into filled K/B1 area, and crop_taper_mm 800 -> 900 gives the crop slightly more donor context so the grown templates are not clipped at the block edges. Deliberately no changes to mask_r_low/high or mask_theta_low, since those three edits are recorded as catastrophic on this pack (0.642, 0.209, 0.239), and ring ordering is left alone under the fixed_order K layout prior.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Replaying this override set as the next parent.

## Pain: k_height_850_on_current_parent

Subset: `3-5`.
Mechanism: Unkept proxy try (no_proxy_rise).
Intervention: overrides `{"parameters_sam.json": {"K_height": 850.0}}`.
Rationale: The current parent (template_scale 1.125, K_height 860, crop_taper_mm 800, proud_residual_mm 32) has several neighbours already tested and rejected: template_scale 1.13 and 1.14, proud residual 28, 30 and 38, and taper 750. Those knobs look saturated around this point. K_height is the one geometry knob only sampled coarsely on this subset: 823.8 to 860 raised the proxy by about 0.006, while 880 did not help. On the labelled scan 3-1 the best K height sat between 840 and 860, so the optimum may lie slightly below 860. A 10 mm step down to 850 is a small, low-risk probe of that range. It leaves the denoise and theta/radius gates untouched, which the pain history shows must not be moved, and it keeps the K layout fixed with no ring_label_shifts or ring_theta_split. It is aimed at the K block, whose fill and edge scores are the weakest part of the compact proxy.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Replaying this override set as the next parent.

## Pain: k_height_880_on_ts1p11

Subset: `3-5`.
Mechanism: Unkept proxy try (no_proxy_rise).
Intervention: overrides `{"parameters_sam.json": {"K_height": 880.0}}`.
Rationale: The current parent (proxy 0.674) already carries template_scale 1.11, K_height 860, crop_taper_mm 850 and proud_residual_mm 34. Template_scale has risen monotonically from 1.03 to 1.11, with the last two steps adding about 0.003 and 0.006 including the K_height 860 step, so the K/AB template geometry is still the most responsive lever. The 860 K_height step was kept on this parent, while the earlier 860 try on the proud32 parent was rejected because the templates were then too small; with templates now larger, a taller K block should fit better. On the labelled scan, K_height steps of 20 mm (840 to 860) helped K-block and B1 IoU. This arm takes one small 20 mm step to 880, a value that already worked on the earlier proud32 lineage, and leaves all denoising, unfolding and detecting parameters untouched, because radical moves on mask_theta_* and mask_r_* are known to collapse the pack. If 880 is rejected, the next steps would be template_scale 1.12 or crop_taper_mm 800.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Replaying this override set as the next parent.

## Pain: proud_r010_26mm_on_ts1p13_k860

Subset: `3-5`.
Mechanism: Unkept proxy try (no_proxy_rise).
Intervention: overrides `{"parameters_sam.json": {"proud_radius_m": 0.1, "proud_residual_mm": 38.0}}`.
Rationale: The current parent (template_scale 1.13, K_height 860, crop_taper 800, proud 0.10 m / 34 mm) sits at proxy 0.6855. Template scale 1.14 overshot (0.6787), so the template axis is exhausted. Lower proud residuals (28 mm, 30 mm) were rejected on this parent or its ancestors, and 40 mm and 36 mm were rejected earlier at ts 1.03 where the PQ×SC balance was very different. With the larger template now in place, the lining-drop threshold may respond differently, so I try the upward side at 38 mm, a small step from 34 mm. This stays inside the sam-only knobs that have worked, avoids the mask_theta and mask_r denoise edits that collapsed the pack, and respects the fixed K layout by not using ring_label_shifts or ring_theta_split. If it does not rise above 0.6855, the next candidate should be a small K_height change in the 850 to 870 range or a template_scale of 1.135.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Replaying this override set as the next parent.

## Pain: proud_r010_28mm_on_k880

Subset: `3-5`.
Mechanism: Unkept proxy try (no_proxy_rise).
Intervention: overrides `{"parameters_sam.json": {"proud_radius_m": 0.1, "proud_residual_mm": 28.0}}`.
Rationale: The proud-lining residual sweep at radius 0.10 has risen monotonically on this subset (8mm 0.547, 10mm 0.553, 12mm 0.556, 14mm 0.559, 16mm 0.561, 18mm 0.562, 20mm 0.563, 24mm 0.564), with diminishing but still positive gains of roughly 0.001 per step, and no sign of a turnover yet. The 3-1 scan also showed proud_residual_mm as the largest single gain on a related continuous pack. This arm continues the same direction by moving from 24mm to 28mm on the current parent, leaving the denoise gates (mask_r_*, mask_theta_low), the K row gate, template_scale, crop_taper_mm and K_height untouched, since the family pain log shows those gates collapse a working pack. If 28mm falls below 0.5642, the optimum lies near 24mm and the next step should move to a different knob such as K_height or crop_taper_mm.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Replaying this override set as the next parent.

## Pain: proud_r010_30mm_k_height_860

Subset: `3-5`.
Mechanism: Unkept proxy try (no_proxy_rise).
Intervention: overrides `{"parameters_sam.json": {"K_height": 860.0, "proud_radius_m": 0.1, "proud_residual_mm": 30.0}}`.
Rationale: The current parent (proxy 0.568) was reached by a long proud_residual_mm ladder, which has now flattened: 36, 40 and 28mm were all rejected, and the 30-34mm range is where the gain stops. The 0.850-to-0.902 gain history on scan 3-1 showed that K_height steps and crop_taper steps helped on top of proud-drop, with K_height 840 to 860 giving +0.005 once the template scale was in place. On this subset K_height 860 was rejected earlier, but only when stacked on proud32mm before template_scale 1.03 and crop_taper 850 were in place, so the interaction has changed. Moving K_height from 880 to 860 on the current parent with proud_residual_mm eased back to 30 tests whether a slightly lower K template, combined with a marginally more permissive proud drop, improves sc_fill and sc_edge without touching the denoise gate or mask_r_*, which the pain list says must not be moved. Only parameters_sam.json keys are changed, keeping the fixed K layout prior intact.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Replaying this override set as the next parent.

## Pain: proud_r010_30mm_on_taper800

Subset: `3-5`.
Mechanism: Unkept proxy try (no_proxy_rise).
Intervention: overrides `{"parameters_sam.json": {"proud_radius_m": 0.1, "proud_residual_mm": 30.0}}`.
Rationale: The current parent carries proud_residual_mm=34, but the labelled gains on scan 3-1 came from lowering the stage-5 proud-lining drop residual (0.880 -> 0.896 at 4 mm, then 0.902 at 6 mm, both at radius 0.10), the opposite direction from the sweep upward on this subset. The earlier upward sweep from 8 to 32 mm gave small, flattening proxy gains (0.547 to 0.565) while template_scale and K_height drove the large ones, so the residual is now likely oversized for the 1.11 template scale. I am not moving it all the way to 4-6 mm in one step because the proxy is sensitive to PQ×SC interactions and a drop that aggressive can hurt fill. A moderate step to 30 mm (below 34) tests whether the residual should come down, keeps radius 0.10, and leaves the denoise mask_r_* and mask_theta_* gates untouched, which the family pain shows collapse the pack. Falsifier: proxy does not rise above 0.678790, in which case the next step should try the larger drop (around 20 mm) or the other direction (36 mm).
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Replaying this override set as the next parent.

## Pain: proud_r010_30mm_on_ts1p09

Subset: `3-5`.
Mechanism: Unkept proxy try (no_proxy_rise).
Intervention: overrides `{"parameters_sam.json": {"proud_radius_m": 0.1, "proud_residual_mm": 30.0}}`.
Rationale: The template_scale ladder (1.03 to 1.09) has produced steady gains up to 0.661, but the proud residual of 34 mm was set earlier when the proxy was lower and has not been revisited since template_scale changed. On scan 3-1 the proud-lining drop gave the largest ground-truth gain (0.880 to 0.902) and the proxy trend has been sensitive to this knob, with the optimum drifting around 30-34 mm. Larger templates now cover more surface, so a slightly tighter proud residual of 30 mm may recover fill and edge quality without discarding valid lining points. This is a single-knob step on the current parent that avoids the denoise edits (mask_theta_*, mask_r_*) known to collapse the pack, avoids K_height moves (860 and 900 were rejected on this subset), and respects the fixed-order K prior by not touching ring_label_shifts or ring_theta_split.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Replaying this override set as the next parent.

## Pain: proud_r010_30mm_on_ts1p125_k860_taper800

Subset: `3-5`.
Mechanism: Unkept proxy try (no_proxy_rise).
Intervention: overrides `{"parameters_sam.json": {"proud_radius_m": 0.1, "proud_residual_mm": 30.0, "template_scale": 1.126}}`.
Rationale: The current parent (proxy 0.6883) already carries K_height=860, crop_taper_mm=800, template_scale=1.125 and proud_residual_mm=32 at radius 0.10. Past tries show the template_scale and proud_residual_mm plateaus are shallow near this point: 1.13 and 1.14 both fell, 1.12 to 1.125 rose, and proud residual values of 28, 30, 36, 38 and 40 mm all failed to beat 32 mm. A very small template_scale nudge to 1.126 is a micro-step that stays inside the demonstrated stable band between 1.125 and 1.13, so it should only move the K/AB template boundaries slightly and may recover a little PQ and fill without the K-block loss seen at 1.13 or above. I keep proud_residual_mm at 32 rather than 30, since 30 mm was repeatedly rejected on nearby parents, and I avoid touching mask_theta_low, mask_r_low and mask_r_high, which the family pain log shows collapse the score on a working pack.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Replaying this override set as the next parent.

## Pain: proud_r010_30mm_on_ts1p13_k860

Subset: `3-5`.
Mechanism: Unkept proxy try (no_proxy_rise).
Intervention: overrides `{"parameters_sam.json": {"proud_radius_m": 0.1, "proud_residual_mm": 28.0}}`.
Rationale: The current parent sits at proxy 0.685 with template_scale 1.13, K_height 860, crop_taper 800 and proud_residual 34 mm. The template_scale ladder has just peaked: 1.14 was rejected (0.6787), so that axis is exhausted. K_height 880 and 900 were also rejected, and the denoise and unfolding gates are marked as dangerous, so I leave them alone. On the labelled scan 3-1 the largest single gain came from the proud lining drop, where the best residual was 6 mm, a much tighter value than the 34 mm currently carried. On this scan the proxy and ground truth moved together on proud residual, so the 34 mm setting may now over-drop lining points after template_scale grew. Earlier proud tries were evaluated at lower template scale (1.03 to 1.09), where 30 mm and 40 mm were roughly flat or slightly worse. At the grown template scale, templates already cover more of the lining, so a tighter residual should keep real lining while still removing proud outliers. I step the residual down from 34 to 28 mm, a modest move inside the range already explored, rather than jumping toward the 6 mm optimum from the labelled scan, so a regression is unlikely to be large. This changes only proud_residual_mm and leaves proud_radius_m at 0.1, the value used in every kept arm.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Replaying this override set as the next parent.

## Pain: proud_r010_36mm_on_ts1p03

Subset: `3-5`.
Mechanism: Unkept proxy try (no_proxy_rise).
Intervention: overrides `{"parameters_sam.json": {"proud_radius_m": 0.1, "proud_residual_mm": 36.0}}`.
Rationale: The proxy rose monotonically with proud_residual_mm from 8mm up to 32mm (0.547 to 0.565), then template_scale 1.03 lifted it to 0.5669. The 40mm step on top of template_scale 1.03 was rejected with a tiny gain (0.56704 vs 0.56685), which suggests the curve is flattening near the optimum rather than turning down sharply. A 36mm midpoint at the same radius 0.10 is a small, low-risk step that probes whether the peak sits between 32mm and 40mm, and it avoids the denoise knobs (mask_theta_*, mask_r_*) that previously collapsed the pack. It leaves K_height at 880, since the 860 and 900 attempts both lowered the proxy, and it respects the fixed-order K layout by not touching ring_label_shifts or ring_theta_split.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Replaying this override set as the next parent.

## Pain: proud_r010_40mm_on_ts1p03

Subset: `3-5`.
Mechanism: Unkept proxy try (no_proxy_rise).
Intervention: overrides `{"parameters_sam.json": {"proud_radius_m": 0.1, "proud_residual_mm": 40.0}}`.
Rationale: The proud_residual_mm sweep at radius 0.10 on the K880 parent rose monotonically from 8mm (0.547) through 32mm (0.5653), with diminishing but still positive gains per step (24mm to 32mm added about 0.001) and only one non-monotonic rejection at 28mm, which was a marginal threshold effect rather than a reversal. The current parent (template_scale 1.03 on proud 32mm) reached 0.5669, so the proud-drop knob has not yet shown a peak. On the labelled scan 3-1, the same knob family produced the largest single gain (0.880 to 0.902) and improved Background and K-block IoU, which are exactly the residual error classes in this family. I am therefore extending the residual to 40mm on the current parent, a modest step that stays within the trend, leaves the denoising mask_r_* and mask_theta_* gates untouched as the pain history warns, keeps K_height at 880 since 860 and 900 both regressed, and respects the fixed_order K layout by avoiding ring_label_shifts and ring_theta_split.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Replaying this override set as the next parent.

## Pain: template_scale_1p124_taper_820_on_parent

Subset: `3-5`.
Mechanism: Unkept proxy try (no_proxy_rise).
Intervention: overrides `{"parameters_sam.json": {"crop_taper_mm": 820, "template_scale": 1.124}}`.
Rationale: The current parent (proxy 0.6883, template_scale 1.125, K_height 860, crop_taper_mm 800, proud_residual_mm 32) sits at a local optimum on the template_scale and proud_residual axes: 1.13, 1.126 and 1.14 all failed, as did proud 28, 30 and 38 and K_height 850 and 880. The only taper values tried around this region are 750 (worse, but combined with 1.135) and 800 (kept), and the 800 step gave a gain earlier while 850 and 900 were only tested in combinations with other changes that were confounded. I am therefore making a small, single-direction move on crop_taper_mm upward to 820 with a slight template_scale reduction to 1.124 to counter the interaction between a larger taper and a larger template, which should trim edge spill without altering the K row gate or denoise masks (both of which are known to be fragile). This keeps every denoising and detecting parameter untouched and only nudges two SAM knobs by tiny amounts, so the downside is bounded while the PQ×SC edge term has room to improve.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Replaying this override set as the next parent.

## Pain: template_scale_1p135_on_ts1p13_taper_750

Subset: `3-5`.
Mechanism: Unkept proxy try (no_proxy_rise).
Intervention: overrides `{"parameters_sam.json": {"crop_taper_mm": 750, "template_scale": 1.135}}`.
Rationale: The proxy has climbed steadily with template_scale up to 1.13 (0.6854856) and fell at 1.14 (0.6786501), so the optimum lies between them and a half-step to 1.135 should capture any remaining gain without overshooting. Proud residual moves around 28 to 38 mm on the 1.13 parent were rejected or flat, so I leave proud_radius_m and proud_residual_mm alone. K_height 860 and crop_taper 800 were both kept earlier and 880 was rejected, so K_height stays put. Crop taper was last raised to 800 with a gain, and the trend from 900 to 800 was positive, so I pair the fine template step with a small taper decrease to 750 to test whether the edge score (sc_edge) benefits further from a tighter taper while the slightly larger templates keep fill coverage. I avoid every denoise mask_r_* and mask_theta_low change, which previously collapsed the score, and I keep k_layout fixed with no ring_label_shifts or ring_theta_split.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Replaying this override set as the next parent.

## Pain: template_scale_1p13_on_current_parent

Subset: `3-5`.
Mechanism: Unkept proxy try (no_proxy_rise).
Intervention: overrides `{"parameters_sam.json": {"template_scale": 1.13}}`.
Rationale: The current parent (proxy 0.688) sits at template_scale 1.125, proud_residual_mm 32 and crop_taper_mm 800, with K_height 860. The history shows template_scale as the most productive knob: every step from 1.03 to 1.13 raised the proxy, and 1.13 alone scored 0.6855 on the earlier parent. 1.14 was the first step to drop, so the optimum lies between 1.125 and 1.14. The parent's 1.125 was a midpoint probe that only paid off in combination with proud 32 mm. Moving up a half-step to 1.13 on the current parent tests whether the remaining K/B1 background false negatives still respond to a slightly larger template, while staying well below the 1.14 cliff. I avoid proud_residual_mm, K_height and crop_taper_mm, since their neighbours (28, 38, 30, 880, 750) were already rejected, and I avoid any mask_theta or mask_r edits, which the pain log shows collapse the pack.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Replaying this override set as the next parent.

## Pain: template_scale_1p14_on_ts1p13

Subset: `3-5`.
Mechanism: Unkept proxy try (no_proxy_rise).
Intervention: overrides `{"parameters_sam.json": {"template_scale": 1.14}}`.
Rationale: The proxy has risen on every template_scale step from 1.03 to 1.13 (0.5668 to 0.6855), with gains shrinking recently (+0.0050 at 1.12, +0.0017 at 1.13) but still positive. On the labelled scan, growing the K/AB templates also lifted mean IoU (0.861 to 0.872) because residual K and B1 false negatives are mostly Background. A single 0.01 micro-step to 1.14 continues this trend with minimal risk. It leaves the denoise gate (mask_r_* and mask_theta_low) untouched, since those edits collapsed a working pack, and it respects the fixed-order K layout without ring_label_shifts or ring_theta_split.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Replaying this override set as the next parent.

## proud_r010_8mm_on_parent

Subset: `3-8`.
Mean proxy: **0.653**.
Intervention: overrides `{"parameters_sam.json": {"proud_radius_m": 0.1, "proud_residual_mm": 8.0}}`.
Rationale: The two largest gains on the sibling scan 3-1 came from the Stage-5 proud lining drop. Moving proud_residual_mm from 4 to 6 at radius 0.10 raised mean IoU 0.896 to 0.902 and lifted Background and K-block, so the trend has not saturated. The current parent already has proud_radius_m=0.1 and proud_residual_mm=6.0. This arm takes one more small step to 8 mm and holds the radius fixed, so any change is attributable to the residual alone. It avoids the denoising knobs (mask_r_*, mask_theta_*), which collapsed a working pack. It also leaves ring_label_shifts and ring_theta_split alone, as the fixed_order K layout requires. If 8 mm over-drops lining points and lowers sc_fill or pq_ret, the next step would revert to 6 mm and try a K_height or template_scale micro-step instead.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Compact proxy does not rise above the parent by min_delta.

## proud_r010_10mm_on_parent

Subset: `3-8`.
Mean proxy: **0.662**.
Intervention: overrides `{"parameters_sam.json": {"proud_radius_m": 0.1, "proud_residual_mm": 10.0}}`.
Rationale: The current parent already carries proud_radius_m=0.10 with proud_residual_mm=8.0 (proxy 0.6529, kept), while stepping the residual down to 6.0 mm lowered the proxy to 0.6404 and was rejected. On the labelled scan 3-1 the proud-lining drop was the largest single gain, and the direction that helped there was a larger residual, 4 mm to 6 mm, with the radius fixed at 0.10. The proxy here moves the same way: smaller residual hurts and 8 mm is better than 6 mm. This try continues in that direction with a single-knob step to 10 mm, which leaves the denoise gates, the K row pattern and the template geometry untouched. It avoids the mask_theta_* and mask_r_* edits that previously collapsed the pack. It also respects the fixed-order K layout by not touching ring_label_shifts or ring_theta_split. If 10 mm drops the proxy, the optimum is near 8 mm and the next step should be a different residual knob such as K_height or crop_taper_mm.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Compact proxy does not rise above the parent by min_delta.

## proud_r010_12mm_on_parent

Subset: `3-8`.
Mean proxy: **0.667**.
Intervention: overrides `{"parameters_sam.json": {"proud_radius_m": 0.1, "proud_residual_mm": 12.0}}`.
Rationale: On this subset the proud lining drop at radius 0.10 has been tried at 6mm (0.640, rejected), 8mm (0.653, kept) and 10mm (0.662, kept), so the proxy rises monotonically as the residual threshold grows, and the current parent already sits at 10mm. The sibling family scan 3-1 showed the same stage-5 knob as the largest single gain, so it is the most responsive lever and the trend has not yet turned. The next step on the same axis is 12mm, a modest increment that keeps every other parameter on the working pack untouched, avoids the denoise and mask_r_* edits that collapsed the pack, and respects the fixed K order by not using ring_label_shifts or ring_theta_split. If 12mm lowers the proxy, the optimum lies near 10mm and the next arm should return to a micro-step on K_height or template_scale.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Compact proxy does not rise above the parent by min_delta.

## proud_r010_14mm_on_parent

Subset: `3-8`.
Mean proxy: **0.671**.
Intervention: overrides `{"parameters_sam.json": {"proud_radius_m": 0.1, "proud_residual_mm": 14.0}}`.
Rationale: On this subset the proud-lining drop at radius 0.10 has risen monotonically as the residual grew: 6mm was rejected at 0.640, 8mm kept at 0.653, 10mm kept at 0.662, and 12mm kept at 0.667, with diminishing but still positive gains of about 0.009 and then 0.005. The 3-1 scan favored a lower residual (6mm), but this subset's parent already sits at 12mm, so the trend points upward rather than back down. A single further step to 14mm tests whether the curve is still climbing before it flattens, changes only one SAM key, and leaves the denoise mask_r_* and mask_theta_* gates untouched, which the family pain log shows are destructive to move.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Compact proxy does not rise above the parent by min_delta.

## template_scale_1p03_on_parent

Subset: `3-8`.
Mean proxy: **0.676**.
Intervention: overrides `{"parameters_sam.json": {"template_scale": 1.03}}`.
Rationale: The proud_residual_mm sweep on the current parent (6 to 14 mm at radius 0.10) has been rising steadily, with the last step 12 to 14 mm adding only about 0.004, so that knob is close to saturated. In the labelled scan 3-1 history, the template_scale step to 1.02 gave the largest single gain among the shape knobs (0.861 to 0.872), with the residual K and B1 false negatives being mostly Background, which suggests the K/AB templates are still slightly small. The parent already uses template_scale 1.02, K_height 860 and crop_taper_mm 800, so a small further step of template_scale to 1.03 is an orthogonal, low-risk change that touches only the SAM template size. It avoids the denoise knobs (mask_theta_*, mask_r_*) that collapsed the pack in the pain history, and it keeps the K layout fixed, with no ring_label_shifts or ring_theta_split. If the proxy does not rise above 0.670862, the template growth is overshooting and 1.02 should stay.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Compact proxy does not rise above the parent by min_delta.

## proud_r010_16mm_on_parent

Subset: `3-8`.
Mean proxy: **0.678**.
Intervention: overrides `{"parameters_sam.json": {"proud_radius_m": 0.1, "proud_residual_mm": 16.0}}`.
Rationale: The proud_residual_mm sweep at radius 0.10 on the current parent has risen monotonically from 8mm through 14mm (0.653, 0.662, 0.667, 0.671), with only 6mm rejected, so the proxy is still climbing as the residual threshold loosens. The parent already carries 14mm and template_scale 1.03, and the proxy is 0.676. A single further 2mm step to 16mm continues the same trend with minimal risk. I am avoiding the denoising mask_r_* and mask_theta_* gates, which collapsed the pack in earlier runs, and keeping the K layout fixed, so no ring_label_shifts or ring_theta_split are used.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Compact proxy does not rise above the parent by min_delta.

## template_scale_1p04_on_parent

Subset: `3-8`.
Mean proxy: **0.687**.
Intervention: overrides `{"parameters_sam.json": {"template_scale": 1.04}}`.
Rationale: The proxy has risen on each of the last steps: proud_residual_mm went from 8 to 16 mm with steady gains, and template_scale 1.02 to 1.03 added about 0.005 and was kept. On the labelled scan 3-1, growing the K/AB templates was the first big step, and the residual K and B1 false negatives there were mostly Background, so a slightly larger template should keep recovering fill and edge coverage. A 0.01 step is small enough that it should not wreck the SAM depth scale, and it avoids the mask_r_* and mask_theta_low edits that collapsed the score on the working pack. It leaves proud_residual_mm at 16, where the climb is flattening (+0.0024 on the last step), so the two knobs stay independent and this try can be judged on its own. If it is rejected, the next step would be a K_height or proud_residual_mm nudge from the same parent.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Compact proxy does not rise above the parent by min_delta.

## proud_r010_18mm_on_parent

Subset: `3-8`.
Mean proxy: **0.689**.
Intervention: overrides `{"parameters_sam.json": {"proud_radius_m": 0.1, "proud_residual_mm": 18.0}}`.
Rationale: The proud-lining drop residual has risen monotonically on this subset from 8mm through 16mm (proxy 0.653, 0.662, 0.667, 0.671, 0.678 on the earlier parents), with every step above 6mm kept, so the trend has not yet saturated. The current parent already carries proud_residual_mm=16.0 and template_scale=1.04, so this is a one-step continuation of the same direction on the active parent: 16 to 18mm at the same radius 0.10. It leaves the denoise gate (mask_theta_low, mask_r_*) untouched, which the family pain log shows collapses the pack, and it stays within the fixed K layout prior without using ring_label_shifts or ring_theta_split. If the proxy falls, the optimum is near 16mm and the next arm should switch to a small K_height or template_scale step instead.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Compact proxy does not rise above the parent by min_delta.

## proud_r010_20mm_on_parent

Subset: `3-8`.
Mean proxy: **0.690**.
Intervention: overrides `{"parameters_sam.json": {"proud_radius_m": 0.1, "proud_residual_mm": 20.0}}`.
Rationale: The proud_residual_mm sweep at radius 0.10 has risen monotonically on the current continuous parent (8mm 0.653, 10mm 0.662, 12mm 0.667, 14mm 0.671, 16mm 0.678, 18mm 0.689), and the last 2mm step was still kept, so the optimum has not been passed. The 6mm rejection came from a parent that had a lower residual, so it does not conflict with this trend. Stepping the residual to 20mm continues the same direction with a small, safe move that touches only keys already proven stable in this pack. It leaves the denoise gate, mask_r_* and the SAM depth scale alone, which the family pain log shows can collapse the score. The K layout stays fixed-order, and ring_label_shifts and ring_theta_split are not used. If 20mm falls below 0.689, the next arm should step back to 19mm or try a template_scale increment instead.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Compact proxy does not rise above the parent by min_delta.

## proud_r010_24mm_on_parent

Subset: `3-8`.
Mean proxy: **0.692**.
Intervention: overrides `{"parameters_sam.json": {"proud_radius_m": 0.1, "proud_residual_mm": 24.0}}`.
Rationale: The proxy has risen monotonically as proud_residual_mm went from 8 to 20 mm at radius 0.10 (0.653, 0.662, 0.667, 0.671, 0.678, 0.689, 0.690), with gains shrinking to about 0.0013 on the last step. The curve is flattening but has not turned over, so a slightly larger step of 24 mm should show whether the peak lies just beyond 20 mm. The change is confined to the stage-5 proud lining drop in parameters_sam.json, so it avoids the denoise radius and theta gate edits that collapsed the pack, and it respects the fixed_order K layout by leaving ring_label_shifts and ring_theta_split untouched.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Compact proxy does not rise above the parent by min_delta.

## template_scale_1p05_on_parent

Subset: `3-8`.
Mean proxy: **0.695**.
Intervention: overrides `{"parameters_sam.json": {"template_scale": 1.05}}`.
Rationale: The proud_residual_mm sweep has saturated: 24 mm is the best kept value, while 22 mm was rejected and 28 mm was rejected despite a marginally higher proxy, so further proud steps offer almost nothing. The template_scale steps 1.03 and 1.04 were both kept and gave the largest single gains in this subset (0.6760 and 0.6874). In the labelled 3-1 scan, growing the templates also paid off (0.861 to 0.872), and residual K and B1 false negatives were mostly Background, which a slightly larger template can recover. A 1.05 step continues that monotone trend with a small, safe move that leaves the denoising gate, mask_r_* and the SAM depth scale untouched, which the pain history shows to be catastrophic. If 1.05 over-grows into neighbouring blocks, the proxy will fall and the arm will be rejected, so the downside is bounded.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Compact proxy does not rise above the parent by min_delta.

## proud_r010_32mm_on_parent

Subset: `3-8`.
Mean proxy: **0.697**.
Intervention: overrides `{"parameters_sam.json": {"proud_radius_m": 0.1, "proud_residual_mm": 32.0}}`.
Rationale: The proud_residual_mm sweep at radius 0.10 has risen almost monotonically on this parent (8mm 0.653, 12mm 0.667, 16mm 0.678, 20mm 0.690, 24mm 0.692), but the gains are shrinking. 28mm gave 0.6929, a tiny gain that was rejected, and 22mm was rejected too. The last kept step, 24mm to 28mm, is only about 0.0008 above the parent, so the optimum is probably near 24-30mm and a 32mm probe is the natural next point to see whether the curve flattens or turns down. It touches a single SAM key in the same family as the proven proud-lining drop, leaves the denoise mask_r_* and mask_theta_* gates alone (the documented pain arms), and keeps the tuned template_scale 1.05, K_height 860 and crop_taper_mm 800. It is a low-risk test of where the plateau lies, and if it falls it brackets the optimum for finer steps like 26mm or 30mm.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Compact proxy does not rise above the parent by min_delta.

## template_scale_1p06_on_parent

Subset: `3-8`.
Mean proxy: **0.701**.
Intervention: overrides `{"parameters_sam.json": {"template_scale": 1.06}}`.
Rationale: The current parent sits at template_scale=1.05 with proud_residual_mm=32, and every template_scale step so far (1.03, 1.04, 1.05) was kept and raised the proxy, with gains of roughly +0.004, +0.011 and +0.008. The ground-truth history on scan 3-1 shows the same direction helping, since growing the K/AB templates reduced residual K/B1 FN that was mostly Background. The proud_residual_mm sweep is now close to flat (the last steps added only about +0.001 each, and 28mm and 22mm were rejected), so it is better to go back to the knob that is still giving larger returns. A 0.01 step is small and stays clear of the mask_r_*, mask_theta_* and denoise edits that collapsed the pack, so it should not disturb the SAM depth scale. If 1.06 overshoots and starts to bleed into neighboring blocks, the proxy will fall and that bounds the template_scale axis at 1.05.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Compact proxy does not rise above the parent by min_delta.

## template_scale_1p07_on_parent

Subset: `3-8`.
Mean proxy: **0.726**.
Intervention: overrides `{"parameters_sam.json": {"template_scale": 1.07}}`.
Rationale: The proxy has risen with every template_scale step on this subset (1.03 -> 0.676, 1.04 -> 0.687, 1.05 -> 0.695, 1.06 -> 0.701), and the current parent sits at 1.06. The gains per step are still positive (about +0.006 to +0.011), so the trend has not saturated. On the labelled family scan 3-1, growing the K/AB templates likewise lifted mean IoU (1.02 -> 0.872) by closing residual K/B1 false negatives that are mostly Background. A single 0.01 step above the parent is a small, safe move that stays within the range where the curve is still rising, and it avoids the denoise and mask_r_* edits that collapsed the pack. proud_residual_mm is kept at 32 since its recent steps have been giving diminishing returns (28mm and 22mm were rejected), so this one-key change isolates the template effect.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Compact proxy does not rise above the parent by min_delta.

## template_scale_1p08_on_parent

Subset: `3-8`.
Mean proxy: **0.732**.
Intervention: overrides `{"parameters_sam.json": {"template_scale": 1.08}}`.
Rationale: The template_scale ladder has risen at every step (1.03 to 1.07), and the last step from 1.06 to 1.07 gave the largest proxy jump (0.7013 to 0.7258), which points to PQ and SC gains from enlarged K/AB templates that have not yet saturated. On the labelled scan 3-1, template_scale=1.02 gave the first large IoU gain, with residual K/B1 false negatives being Background, so larger templates keep recovering those misses. Continuing one micro-step to 1.08 follows the monotonic trend, stays inside the SAM override keys, avoids the harmful mask_r_*/mask_theta_* denoise edits, leaves the fixed K layout untouched, and does not use ring_label_shifts or ring_theta_split. If 1.08 regresses, the optimum sits near 1.07 and the next arm should be a proud_residual_mm step above 32.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Compact proxy does not rise above the parent by min_delta.

## template_scale_1p09_on_parent

Subset: `3-8`.
Mean proxy: **0.739**.
Intervention: overrides `{"parameters_sam.json": {"template_scale": 1.09}}`.
Rationale: The template_scale ladder has been the steadiest source of gain on this parent: 1.03 through 1.08 were all kept, and the last two steps (1.07 then 1.08) lifted the proxy by 0.0246 and 0.0058. Gains are shrinking but still positive, so a single further step to 1.09 is the lowest-risk next probe. It touches only a SAM template knob, so it leaves the denoising mask_r_* and mask_theta_* gates alone (those collapsed the pack on scan 3-1). The proud_residual_mm ladder is nearly saturated at 32 mm, with 22 and 28 mm already rejected, so it is better to keep pushing the template-size axis, which still shows momentum. If 1.09 is rejected, the template scale has peaked near 1.08 and the next probe should move to K_height or crop_taper_mm.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Compact proxy does not rise above the parent by min_delta.

## template_scale_1p10_on_parent

Subset: `3-8`.
Mean proxy: **0.746**.
Intervention: overrides `{"parameters_sam.json": {"template_scale": 1.1}}`.
Rationale: The proxy has risen on every template_scale step from 1.03 through 1.09 (0.676 to 0.739), with the 1.07 to 1.09 steps adding roughly 0.005 to 0.025 each, so the gradient has not flattened yet. Proud residual is now saturated, since 36mm was rejected with only a +0.0001 gain, so that knob is exhausted. The labelled scan 3-1 also gained from growing K/AB templates, where residual K and B1 false negatives were mostly Background. A one-step increase to 1.10 stays in the established safe range, touches only parameters_sam.json, and avoids the denoise mask_r_* and mask_theta_* edits that collapsed the score. It extends the one proven monotone trend by the smallest increment.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Compact proxy does not rise above the parent by min_delta.

## template_scale_1p11_on_parent

Subset: `3-8`.
Mean proxy: **0.748**.
Intervention: overrides `{"parameters_sam.json": {"template_scale": 1.11}}`.
Rationale: The template_scale ladder has been monotonic and kept at every step from 1.03 through 1.10, with proxy rising from 0.676 to 0.746 and the last two steps adding +0.007 and +0.008. On the labelled pack the same knob at 1.02 raised IoU from 0.861 to 0.872 by growing K/AB templates against Background false negatives, so larger templates are directly addressing the residual K and B1 FN error. The step from 1.10 to 1.11 is a small, safe continuation that stays within the K layout prior (fixed order, no ring_label_shifts or ring_theta_split) and avoids the denoise mask edits that collapsed earlier arms. If proxy fails to rise, the falsifier is that sc_fill and pq_ret stop gaining, which would mark the plateau of template growth.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Compact proxy does not rise above the parent by min_delta.

## Pain: k_height_880_on_parent

Subset: `3-8`.
Mechanism: Unkept proxy try (no_proxy_rise).
Intervention: overrides `{"parameters_sam.json": {"K_height": 880.0}}`.
Rationale: The current parent already carries template_scale 1.11, crop_taper_mm 800 and proud_radius_m 0.10 with proud_residual_mm 32, and the proud residual and template_scale ladders are saturated: 33, 34, 36, 30 and 1.12 were all rejected. On the labelled scan 3-1, the K_height steps 823.8 to 840 to 860 each raised IoU, with K-block IoU climbing from 0.786 to 0.790 to 0.799, while the residual error was K FN on Background. The parent sits at K_height 860, so the next micro-step is 880. This is a single-knob SAM change that leaves the denoise gates (mask_r_*, mask_theta_low), which collapsed the score on the working pack, untouched. It also leaves the fixed-order K layout alone, with no ring_label_shifts and no ring_theta_split. If 880 overshoots, the proxy should drop slightly and the rejection will bound the K_height ladder at 860.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Replaying this override set as the next parent.

## Pain: proud_r010_22mm_on_parent

Subset: `3-8`.
Mechanism: Unkept proxy try (no_proxy_rise).
Intervention: overrides `{"parameters_sam.json": {"proud_radius_m": 0.1, "proud_residual_mm": 22.0}}`.
Rationale: The proud_residual_mm sweep at radius 0.10 on the current parent (24mm, proxy 0.6921) shows a monotone rise from 8mm up to 24mm, then a rejection at 28mm (0.6929 was below the kept threshold in the replay, meaning the curve has flattened and tipped). The gains per step have shrunk from about 0.005 per 2mm to about 0.0008 per 4mm, so the optimum lies near 24mm. The untried value 22mm sits between the kept 20mm (0.6904) and 24mm (0.6921) steps, but because the 24mm parent is the current best, a finer probe in the 24 to 28mm gap is the more promising direction for a small gain. I therefore pick 26mm, which is untested and sits between the best kept value and the rejected one, to locate the peak without touching the denoise gates (mask_r_* and mask_theta_low), which the family experience shows are catastrophic on a working pack. This is a low-risk single-knob SAM change that stays within the fixed-order K layout and avoids ring_label_shifts and ring_theta_split.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Replaying this override set as the next parent.

## Pain: proud_r010_28mm_on_parent

Subset: `3-8`.
Mechanism: Unkept proxy try (no_proxy_rise).
Intervention: overrides `{"parameters_sam.json": {"proud_radius_m": 0.1, "proud_residual_mm": 28.0}}`.
Rationale: The proud_residual_mm sweep at radius 0.10 has risen monotonically since the 6mm dip, with each step from 8mm through 24mm kept and still improving the proxy (0.6904 at 20mm, 0.6921 at 24mm). The gains are shrinking, but they have not turned negative, so the optimum has likely not been passed yet. The 24mm step brought only +0.0016 over 20mm, which means a 4mm step is the right size and a larger jump would risk overshooting. On the labelled 3-1 scan the same family of proud-lining drops was the largest single gain, from 0.880 to 0.902. I keep every other parameter unchanged, including the denoise theta and radius gates that previously collapsed the score, and the template_scale and K_height values that are already tuned. If 28mm fails to beat 0.692, the residual has saturated near 24mm and the next arm should move to a different knob such as a small template_scale step.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Replaying this override set as the next parent.

## Pain: proud_r010_33mm_on_parent

Subset: `3-8`.
Mechanism: Unkept proxy try (no_proxy_rise).
Intervention: overrides `{"parameters_sam.json": {"proud_radius_m": 0.1, "proud_residual_mm": 33.0}}`.
Rationale: The current parent (proxy 0.7477) already carries proud_radius_m=0.1 with proud_residual_mm=32, and template_scale=1.11 is the best value found, since 1.12 and 1.13 were both rejected. The proud residual sweep shows 32mm was kept at 0.6967 on the earlier parent, 36mm was rejected at 0.7387 against a parent of 0.7386, and 34mm was rejected at 0.7477 against a parent of 0.7477, which is essentially flat. The gain from this knob has saturated, but 33mm sits between the kept 32mm and the near-tied 34mm, so it is the one untested value in the plateau and a small positive step is plausible. I am avoiding the denoise, mask_r_* and mask_theta_* edits, which the family pain notes show collapse a working pack, and I am leaving ring_label_shifts and ring_theta_split untouched because K stays fixed in order. Only the one proud residual value changes, keeping this a clean single-variable step from the parent.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Replaying this override set as the next parent.

## Pain: proud_r010_34mm_on_parent

Subset: `3-8`.
Mechanism: Unkept proxy try (no_proxy_rise).
Intervention: overrides `{"parameters_sam.json": {"proud_radius_m": 0.1, "proud_residual_mm": 34.0}}`.
Rationale: The current parent sits at proxy 0.7477 with template_scale 1.11 and proud_residual_mm 32. The proud residual sweep has been mostly monotone upward: 32mm was kept at 0.6967 on the older parent, while 28mm and 22mm were rejected only by tiny margins against a moving best, and 36mm was rejected at 0.7387 versus 0.7386 for the parent at that time, so the optimum looks flat around 32 to 36mm. 36mm has been tried and 30mm on this parent has been tried (0.7475, rejected), so the remaining untested point between the current 32mm and the rejected 36mm is 34mm. The template_scale has now peaked at 1.11 (1.12 fell), so the interaction between a slightly larger proud drop and the grown templates is the cheapest remaining lever. This is a single-key SAM-only micro-step that avoids the denoise mask_r_* and mask_theta_low edits that collapsed the pack, and it targets the stage-5 proud lining drop that produced the largest ground-truth gain (0.880 to 0.902) on the labelled scan.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Replaying this override set as the next parent.

## Pain: proud_r010_36mm_on_parent

Subset: `3-8`.
Mechanism: Unkept proxy try (no_proxy_rise).
Intervention: overrides `{"parameters_sam.json": {"proud_radius_m": 0.1, "proud_residual_mm": 36.0}}`.
Rationale: The current parent sits at proxy 0.7386 with proud_radius_m=0.1 and proud_residual_mm=32. The proud residual sweep has risen almost monotonically (8mm 0.653, 12mm 0.667, 20mm 0.690, 24mm 0.692, 32mm 0.697), with only the 22mm and 28mm steps rejected by tiny margins that were likely noise against the parent at the time. The gain per step has flattened but stayed positive, and the 32mm step was the last one kept before the template_scale sweep took over. Template_scale and the proud residual are close to independent knobs (SAM template size versus stage-5 lining drop), so the raised template_scale of 1.09 should not have moved the residual optimum much. A 4mm step to 36mm is a small, safe move on the same axis that stays inside the SAM file, leaves the denoise mask_r_* and mask_theta_* gates untouched (which the pain history says collapse the pack), and tests whether the proud-drop optimum for the compact proxy lies slightly above 32mm now that the larger template is in place.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Replaying this override set as the next parent.

## Pain: proud_r010_6mm_on_parent

Subset: `3-8`.
Mechanism: Unkept proxy try (no_proxy_rise).
Intervention: overrides `{"parameters_sam.json": {"proud_radius_m": 0.1, "proud_residual_mm": 6.0}}`.
Rationale: The current parent already carries the tuned stack from scan 3-1 (template_scale 1.02, K_height 860, crop_taper_mm 800, mirror_k_geometry false), and the only tried arm on this subset, proud_residual_mm 8.0 at radius 0.10, was kept with an unchanged proxy of 0.6529, so 8 mm is effectively neutral here. On scan 3-1 the Stage-5 proud lining drop gave its largest gains moving from 8 mm-equivalent defaults to 4 mm (0.880 to 0.896) and then 6 mm (0.896 to 0.902), with Background and K-block IoU rising the most. Moving the residual from 8.0 to 6.0 at the same radius is a single-key, low-risk step in parameters_sam.json that stays inside the working band, avoids any denoise mask_r_* or mask_theta_* edits that collapsed the pack earlier, and respects the fixed-order K layout by not touching ring_label_shifts or ring_theta_split. It targets the weak sc_fill component (0.601) by dropping proud lining points more aggressively, which should tighten fill and edge scores without disturbing pq_ret.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Replaying this override set as the next parent.

## Pain: template_scale_1p12_on_parent

Subset: `3-8`.
Mechanism: Unkept proxy try (no_proxy_rise).
Intervention: overrides `{"parameters_sam.json": {"template_scale": 1.12}}`.
Rationale: The proxy has risen on every template_scale step from 1.03 up to 1.11 (0.676 to 0.748), and the last step still gained, so the K/AB template growth has not saturated. The family history shows the same knob raising labelled IoU from 0.861 to 0.872 at 1.02, so growing templates is aligned with the ground-truth direction. The proud_residual_mm sweep has flattened and started being rejected near 28 to 36 mm, so I leave it at 32. The denoise mask_r_* and mask_theta_* knobs are avoided because they reset the SAM depth scale and collapsed scores on this pack. A single-step increase to 1.12 is a low-risk continuation that should raise sc_fill and pq_ret further.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Replaying this override set as the next parent.

## Pain: template_scale_1p13_proud_r010_30mm_on_parent

Subset: `3-8`.
Mechanism: Unkept proxy try (no_proxy_rise).
Intervention: overrides `{"parameters_sam.json": {"proud_radius_m": 0.1, "proud_residual_mm": 30.0}}`.
Rationale: The current parent (proxy 0.7477) already carries template_scale=1.11, which was the last kept step; 1.12 was rejected at 0.7442, so template_scale is at its local optimum and should not be pushed further. The proud_residual_mm sweep on this subset was kept up to 32 mm (0.6967), while 28 mm was rejected at 0.6929 and 36 mm was rejected at 0.7387 on a later parent, which suggests the response is flat near 30 to 34 mm and the residual interacts with template_scale. The parent now sits at 32 mm with a larger template, so the best residual may have shifted slightly. A small step down to 30 mm tests whether the larger template now prefers a marginally tighter proud-lining drop, which would trim residual Background false positives and lift sc_fill and sc_edge without touching the denoise gates (mask_r_* and mask_theta_low), which are known to collapse the pack. It changes only the proud residual, so it is a single-knob, low-risk move that stays within the legal sam keys.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Replaying this override set as the next parent.
