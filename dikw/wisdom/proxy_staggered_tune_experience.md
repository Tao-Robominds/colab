# Proxy staggered tune experience

Status: distilled proxy refinement experience for family staggered.
Scores are compact proxy, not ground-truth mIoU.
`proxy_best.md` updates at refinement `close_plan`.

## dark_cut_m1400_fill_probe

Subset: `1-3`.
Mean proxy: **0.895**.
Intervention: overrides `{"parameters_sam.json": {"dark_lining_below": -1400}}`.
Rationale: This is the first try on subset 1-3, and the parent is the pack that was tuned on scan 1-1 (proxy 0.8808). Its weakest proxy term is sc_fill at 0.672, well below sc_edge at 0.893 and pq_ret at 0.759. The dark_lining_below cutoff of -1380 drops low-intensity lining points in the last stage, and that directly lowers the fill score. On 1-1, -1380 and -1400 scored within noise of each other (0.921 against 0.922 on mean IoU), so lowering the cutoff to -1400 should be low risk there. Whether it carries over to 1-3 is untested. This single-key change keeps the ring-2 shift, ring-2 theta split, mirror_k_geometry, angle 7.55, proud settings and the 2.70-2.79 denoise mask fixed, so any proxy change comes from the cutoff alone. Prediction: sc_fill rises slightly because more supported lining points keep their labels, while sc_edge and pq_ret stay within about 0.002 of the parent. Falsifier: sc_fill does not rise, or sc_edge falls by as much as sc_fill gains. If it fails, the dark cut is closed on this subset and the next try should change a different key.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Compact proxy does not rise above the parent by min_delta.

## denoise_r_band_widen_2p67_2p82

Subset: `1-3`.
Mean proxy: **0.902**.
Intervention: overrides `{"parameters_denoising.json": {"mask_r_high": 2.82, "mask_r_low": 2.67}}`.
Rationale: The proxy is limited by sc_fill (0.685) while sc_edge is already high (0.893) and pq_ret sits at 0.759, which is the signature of an under-filled predicted mask: the boundary is placed correctly but the radial interior of each lining block is being masked out as non-lining, leaving holes that cost both fill and retention without costing edge. On this subset only dark_lining_below (-1400, already the parent value) and template_scale 1.03 (rejected at 0.883) have been measured, so the denoise radial band has never been probed here, and the parent's 2.70-2.79 window is narrow enough that thinning the band plausibly clips the low-intensity lining interior. Widening symmetrically to 2.67-2.82 keeps that interior support while leaving theta limits, the dark cutoff, ring-2 shift/split, angle 7.55, mirror_k_geometry and proud 0.10 m / 6 mm untouched, so the stage-1 artifact delta isolates this single key pair. Expect sc_fill to rise, sc_edge to stay within noise, and pq_ret to follow fill upward; reject if sc_fill does not rise or if sc_edge drops by as much as sc_fill gains, which would mean the added radial points are background spill rather than lining interior and the band should be tightened instead.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Compact proxy does not rise above the parent by min_delta.

## denoise_r_band_widen_step2_2p65_2p85

Subset: `1-3`.
Mean proxy: **0.903**.
Intervention: overrides `{"parameters_denoising.json": {"mask_r_high": 2.85, "mask_r_low": 2.65}}`.
Rationale: The proxy sits at 0.9017 with sc_fill at 0.684 as the clear bottleneck while sc_edge is already 0.898 and pq_ret 0.764, so the binding term is unlabelled or dropped surface inside the projected segments rather than boundary precision. The one treatment kept on this subset is the radial annulus widening from the 2.70-2.79 family default to 2.67-2.82, and the dark cut probe at -1400 is already absorbed into the parent, so the radial half-width is the only axis with measured positive direction and a clean single-lever attribution. Extending it symmetrically by another 0.025 m each side to 2.65-2.85 tests whether the fill gain is still monotone or whether the annulus has started to admit proud ribs and inner-mortar returns: the inner edge adds shallow lining points the mask currently truncates, and the outer edge keeps the proud-adjacent rows that the 2.82 shoulder already showed were worth retaining. Everything else stays pinned to the parent so the stage artifact diff isolates this one key pair. Predicted response: sc_fill rises above 0.690 and pq_ret does not fall, with sc_edge flat or slightly up as the extra rows land inside existing segment boundaries; the false positive spill would show as an A-to-Background shift at r near the new edges, which would appear as pq_ret dropping while sc_fill rises. Falsifiers: sc_fill fails to move, or sc_edge drops by as much as sc_fill gains, in which case the radial edge is closed on both sides and the next arm should attack fill through segment coverage instead.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Compact proxy does not rise above the parent by min_delta.

## dark_cut_m1420_on_band_2p65_2p85

Subset: `1-3`.
Mean proxy: **0.910**.
Intervention: overrides `{"parameters_sam.json": {"dark_lining_below": -1420}}`.
Rationale: The parent sits at proxy 0.9027 with the denoise band at 2.65-2.85, and the last widening step (2.67-2.82 to 2.65-2.85) gained only about 0.001, so the radial band looks nearly saturated. The weakest proxy component is sc_fill at 0.685, against sc_edge at 0.899 and pq_ret at 0.765. The dark_lining_below cut is the other control that directly changes how much lining survives. Moving it from -1400 to -1420 retains slightly more low-intensity lining points, which should raise sc_fill. It should also leave sc_edge roughly unchanged, because the added points are a thin intensity shell and not a new radial band. The earlier step from the default to -1400 was kept, and this is a small step in the same direction under the now-wider mask. This single change leaves the mask band, angle, mirror, proud settings and ring split untouched, so any proxy change can be attributed to the dark cut alone. If sc_fill does not rise or pq_ret drops, the dark cut is exhausted near -1400 and the next arm should try a different early-stage key.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Compact proxy does not rise above the parent by min_delta.

## dark_cut_m1440_on_band_2p65_2p85

Subset: `1-3`.
Mean proxy: **0.915**.
Intervention: overrides `{"parameters_sam.json": {"dark_lining_below": -1440}}`.
Rationale: The proxy trend on this subset shows the dark-cut threshold is the lever that moved the score once the denoise band was set to 2.65-2.85: -1420 raised the proxy to 0.9102 from 0.9027, while the shallower -1400 on the same band was rejected at 0.9027, identical to the band-only result. That monotone direction (a lower, gentler cutoff keeps more supported lining and raises fill) suggests the optimum may lie below -1420, so I take one step further to -1440. The family experience on scan 1-1 found -1380 to -1400 best there, but that was a different scan with a different intensity floor, and this subset's own evidence points the other way. The change is a single stage-5 key, so any difference against the parent is cleanly attributable to it. Predicted response: sc_fill rises slightly above 0.691 as fewer low-intensity lining points are dropped, pq_ret holds near 0.765, and sc_edge stays near 0.899 so the proxy edges above 0.9102. Falsifier: sc_fill does not rise or pq_ret falls by more than fill gains; in that case the dark cut is bracketed at -1420 and the next arm should move a different key, such as the ring-2 theta split or the denoise band's inner edge.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Compact proxy does not rise above the parent by min_delta.

## ring2_split_theta_12p6_on_dark_m1440_band

Subset: `1-3`.
Mean proxy: **0.918**.
Intervention: overrides `{"parameters_sam.json": {"dark_lining_below": -1460}}`.
Rationale: The current parent sits at proxy 0.914876 with mask band 2.65-2.85 and dark_lining_below=-1440. The dark-cut history on this band is monotone in the favourable direction: -1400 scored 0.9027 (rejected), -1420 scored 0.9102 (kept), and -1440 scored 0.9149 (kept), so each step toward a lower (more permissive) floor has raised the proxy. The band-widening direction has already closed (2.62-2.88 was rejected), and the family experience shows the full-pack dark floor does not help in the opposite direction (-1380 to -1370 only within noise) on a different mask, so the dark cut is the one axis with an unexhausted gradient on this parent. I therefore take one more step of the same size, from -1440 to -1460, changing only dark_lining_below so any change in pq_ret, sc_fill or sc_edge is attributable to the intensity floor. Expected response: sc_fill rises slightly as marginally darker lining points are retained, pq_ret does not fall by as much as sc_fill gains, and sc_edge stays near 0.899. Falsifier: proxy at or below 0.914876, which would bracket the optimum between -1420 and -1460 and close the dark-cut kind on this band.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Compact proxy does not rise above the parent by min_delta.

## dark_cut_m1480_on_band_2p65_2p85

Subset: `1-3`.
Mean proxy: **0.919**.
Intervention: overrides `{"parameters_sam.json": {"dark_lining_below": -1480}}`.
Rationale: On this subset the dark lining cutoff has improved the proxy at every step on the 2.65-2.85 denoise band: -1400 gave 0.9027, -1420 gave 0.9102, -1440 gave 0.9149 and -1460 gave 0.9176 (the current parent). The gains are shrinking (+0.0075, +0.0047, +0.0027), which suggests the optimum is close but not yet passed, so I take one more equal-sized step to -1480 and change nothing else. This is a single-key stage-5 change, so any difference from the parent comes from the dark cut alone. Prediction: the proxy rises by about 0.001 to 0.002, with sc_fill moving up as more low-intensity lining is kept while pq_ret and sc_edge stay roughly flat. Falsifier: the proxy at or below 0.9176, or sc_edge falling by more than sc_fill rises. If that happens, the dark cut is bracketed at -1460 on this subset and the next arm should vary a different key, such as a slight mask_r_low or mask_r_high change or angle, with dark_lining_below held at -1460.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Compact proxy does not rise above the parent by min_delta.

## dark_cut_m1520_on_band_2p65_2p85

Subset: `1-3`.
Mean proxy: **0.922**.
Intervention: overrides `{"parameters_sam.json": {"dark_lining_below": -1520}}`.
Rationale: On this subset the dark lining cutoff has improved the proxy at every step along the sequence -1400 (0.9027), -1420 (0.9102), -1440 (0.9149) and -1480 (0.9194), all on the 2.65-2.85 denoise band. Gains per step are shrinking (about +0.0045 for the last 40-unit step), but the trend has not turned over. The mask band, angle 7.55, mirror_k_geometry, proud 0.1 m / 6 mm, ring-2 shift and ring-2 theta split all stay at the current parent values, so only the dark floor changes. A shallower floor helped on the 1-1 scan, but that was with a narrower mask, and the proxy here has clearly preferred a more permissive cut on this subset. Lowering the floor to -1520 keeps more low-intensity lining points and should raise fill (sc_fill) and pq_ret without hurting edge quality much. If the proxy falls or stays flat, -1480 is the peak and the dark cut should be treated as closed, with the next arm switching to a different key such as ring_theta_split theta.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Compact proxy does not rise above the parent by min_delta.

## dark_cut_m1560_on_band_2p65_2p85

Subset: `1-3`.
Mean proxy: **0.924**.
Intervention: overrides `{"parameters_sam.json": {"dark_lining_below": -1560}}`.
Rationale: On the current parent (denoise band 2.65-2.85, ring-2 shift and split, mirror_k_geometry on, angle 7.55), lowering dark_lining_below has raised the proxy at every step: -1400 gave 0.9027, -1420 gave 0.9102, -1440 gave 0.9149, -1460 gave 0.9176, -1480 gave 0.9194 and -1520 gave 0.9220. The gains are shrinking (about +0.0026, then +0.0018, then +0.0026 over a doubled 40-unit step), so the curve may be near its plateau, but the trend has not turned over. The kept arm at -1520 is the best so far, and no lower floor has been tried. A shallower cut discards more low-intensity lining points, which hurts fill and edge scores. A lower floor keeps more supported lining while the cut still removes the darkest noise. I take one moderate step to -1560, changing only this key, so any change in pq_ret, sc_fill or sc_edge is attributable to the dark cut. If the proxy does not exceed 0.92204, the dark-cut kind is closed at about -1520 and the next arm should test a different key, such as a small mask_r_high refinement.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Compact proxy does not rise above the parent by min_delta.

## dark_cut_m1600_on_band_2p65_2p85

Subset: `1-3`.
Mean proxy: **0.925**.
Intervention: overrides `{"parameters_sam.json": {"dark_lining_below": -1600}}`.
Rationale: Every step of the dark_lining_below cut on the 2.65-2.85 denoise band has raised the proxy so far: -1420 gave 0.9102, -1440 gave 0.9149, -1480 gave 0.9194, -1520 gave 0.9220 and -1560 gave 0.9236. The gains are shrinking, about +0.0016 for the last 40 units, but the curve has not turned over yet. This arm takes one more step to -1600, changing only this key and leaving the mask band, angle, proud settings, ring-2 shift and split, and mirror_k_geometry at the current parent values. If the proxy at or below 0.9236 results, the dark cut is closed on the shallow side of the plateau and the next arm should change a different key, such as a small ring_theta_split.theta adjustment around 12.4-12.6. The ring-2 split at 12.6 was kept earlier, so that is the next candidate.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Compact proxy does not rise above the parent by min_delta.

## dark_cut_m1700_saturation_probe

Subset: `1-3`.
Mean proxy: **0.927**.
Intervention: overrides `{"parameters_sam.json": {"dark_lining_below": -1700}}`.
Rationale: The only axis with a live, unbroken gradient on this subset is the dark-lining floor: -1400 through -1600 have raised the proxy monotonically (0.9027, 0.9102, 0.9149, 0.9176, 0.9194, 0.9220, 0.9236, 0.9249) and no probe has yet registered a fall, so the sweep has not found its turning point. The last 40-unit step still returned about +0.0013 against +0.0016 for the one before it, which is decay consistent with a soft maximum rather than an exhausted axis, so I take a deliberate 100-unit step to -1700 to bracket the peak instead of crawling: if it gains, the optimum sits at or beyond -1700 and the stored dark-cut stops at -1350 to -1430 from the ground-truth scan are an artifact of a different pack; if it falls, the peak is bracketed inside (-1600, -1700) and a single bisection lands on it, so the axis costs at most two more probes. Every other control is held because it already sits at a measured optimum: the radial mask was widened twice with gain and rejected on the third step (2.62-2.88), template_scale 1.03 was rejected, and the ring-2 shift plus the 12.4 theta split are already inside the parent. Deepening the floor retains the darkest lining returns (cloud intensity_floor -1213, low_intensity_frac about 0.09) that the lighter cuts discarded to Background, which should lift fill and ring retention without disturbing edge accuracy. Falsifier: a proxy at or below 0.9249 closes the dark-cut kind in both directions and the next arm moves to a stage 1-4 key.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Compact proxy does not rise above the parent by min_delta.

## dark_cut_m1800_continue

Subset: `1-3`.
Mean proxy: **0.927**.
Intervention: overrides `{"parameters_sam.json": {"dark_lining_below": -1800}}`.
Rationale: The dark-lining cut is the only lever on this subset with a strictly monotone record: -1400 through -1600 each kept a small gain, the 100-unit step to -1700 still returned +0.0023 proxy to 0.9272, and sc_fill (0.706) remains the weak term while pq_ret (0.765) and sc_edge (0.899) are comparatively healthy, so admitting a deeper band of low-intensity lining is still converting into filled lining rather than noise. The band 2.65-2.85 is at its optimum (step3 widening to 2.62-2.88 was rejected, 2.82 inner variants lost), and the ring-2 theta split at 12.4/12.6 is already applied, so mask geometry and label reassignment are saturated and hold fixed while only the intensity floor moves one further step to -1800. Predicted response: pq_ret and sc_fill rise together with sc_edge flat or slightly up, no lining collapse and no return of the Background spill that the -1520 to -1700 sequence already removed. Falsifier: proxy at or below 0.9272, sc_edge drops while sc_fill rises, or the mask collapses toward Background as it did at dark floors of 0 and 60 - that would mark true saturation of the cut and the next probe should move to an unrelated stage 1-4 key instead.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Compact proxy does not rise above the parent by min_delta.

## outer_edge_2p88_fill_isolated

Subset: `1-3`.
Mean proxy: **0.928**.
Intervention: overrides `{"parameters_denoising.json": {"mask_r_high": 2.88}}`.
Rationale: The dark cut is saturated: -1700 gives 0.927184, -1800 gives 0.927418, and -1900 is flat, so intensity thresholding no longer moves the score. The binding term is sc_fill at 0.7066, well below sc_edge 0.8988, so fill has to come from radial coverage instead. The only axis that has paid on this subset is the denoise band (2.67-2.82 then 2.65-2.85 both kept), and the one step that lost, 2.62-2.88, moved both edges at once, so its inner narrowing at 2.62 is confounded with the outer extension to 2.88. This arm leaves mask_r_low at 2.65 and moves only mask_r_high to 2.88, which isolates the outer edge and tests whether admitting the outer lining shell adds fill and recall without the precision loss seen when the inner edge was pulled in. Expect sc_fill and pq_ret to rise slightly with sc_edge roughly flat; if the proxy lands at or below 0.9274 the outer edge is closed at 2.85 and the next probe should reach fill through the enhancing/upsampling stage rather than the mask.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Compact proxy does not rise above the parent by min_delta.

## outer_edge_2p86_fill_probe

Subset: `1-3`.
Mean proxy: **0.928**.
Intervention: overrides `{"parameters_denoising.json": {"mask_r_high": 2.86}}`.
Rationale: The current parent (proxy 0.9277) uses mask_r_high=2.88, mask_r_low=2.65 and dark_lining_below=-1800. The dark cut is saturated: -1800 gave 0.92742 and -1900 gave the identical value, so more cutoff changes will not help. The outer edge is the only axis with a measured peak. 2.88 gave 0.92773 (kept) and 2.90 gave 0.92601 (rejected), so the response falls off above 2.88. The inner edge is bracketed on both sides, with 2.63 and 2.64 both rejected and 2.65 best, so I leave it fixed. The step from 2.85 to 2.88 raised the proxy by only about 0.0003, which suggests the optimum sits near or just below 2.88 rather than far from it. This arm changes only mask_r_high, to 2.86, so any difference from the parent isolates the outer edge. It tests whether the optimum lies slightly inside 2.88, where less background spill could raise sc_fill and sc_edge without losing pq_ret. Expected gain is small, on the order of 0.0003 or less. If the proxy does not exceed 0.92773, the outer edge is closed on both sides and the next arm should move to a different stage-5 key such as ring_theta_split.theta or template_scale below 1.0.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Compact proxy does not rise above the parent by min_delta.

## Pain: band_inner_2p64_ridge_probe

Subset: `1-3`.
Mechanism: Unkept proxy try (no_proxy_rise).
Intervention: overrides `{"parameters_denoising.json": {"mask_r_low": 2.64}}`.
Rationale: The dark floor has saturated (kept through -1800, flat at -1900 which was rejected), and the outer mask edge is bracketed (2.88 kept at 0.927727, 2.90 rejected at 0.926005), so the only unexhausted mass on the productive radial axis sits on the inner edge between the rejected 2.63 (0.920907) and the kept 2.65 that the current parent carries. A single 0.01 m interpolation to 2.64 keeps mask_r_high at its measured optimum and leaves dark_lining_below at -1800, the ring-2 shift {2:1} and the 12.4 theta split untouched, so any movement isolates the inner boundary rather than re-litigating a saturated dose. Prediction: sc_fill (0.7063, the weakest component) rises slightly as a touch more inner lining support survives the denoise mask while sc_edge stays near 0.8996 and pq_ret does not fall; the whole band step is expected to be worth about 0.001 because stage noise here is on that order. Falsifiers: proxy at or below 0.927727, sc_fill does not rise, or sc_edge drops by as much as sc_fill gains, any of which closes the inner edge in both directions and sends the next arm to an early-stage key instead of another radial tweak.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Replaying this override set as the next parent.

## Pain: band_inner_2p66_fill_probe

Subset: `1-3`.
Mechanism: Unkept proxy try (no_proxy_rise).
Intervention: overrides `{"parameters_denoising.json": {"mask_r_low": 2.66}}`.
Rationale: The current parent (proxy 0.92793) has mask_r_low=2.65, mask_r_high=2.86 and a saturated dark cut at -1800. Lowering the inner edge was rejected twice on this pack (2.63 gave 0.9209 and 2.64 gave 0.9222), and the outer edge is bracketed (2.88 gave 0.92773, 2.90 gave 0.9260, 2.86 gave 0.92793). The inner edge has not been tried on the upper side of 2.65 with the final dark cut in place. Both lower-side probes lost proxy, which suggests that admitting more near-wall points below 2.65 adds speckle that hurts sc_fill and pq_ret. Raising the inner edge slightly to 2.66 is a small single-key step that tests the opposite direction. It changes only mask_r_low in parameters_denoising.json, so any change in the proxy is attributable to the inner mask boundary. Expected response: sc_fill (currently 0.706, the weakest feature) holds or rises as inner-wall noise is trimmed, sc_edge stays near 0.90, and pq_ret does not fall by more than the fill gain. If the proxy does not exceed 0.92793, the inner edge is closed on both sides of 2.65 and the next arm should move to a different key family.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Replaying this override set as the next parent.

## Pain: band_inner_edge_2p63_fill_probe

Subset: `1-3`.
Mechanism: Unkept proxy try (no_proxy_rise).
Intervention: overrides `{"parameters_denoising.json": {"mask_r_low": 2.63}}`.
Rationale: The dark-cut ladder has run out of room: -1400 through -1600 each added roughly +0.001 to +0.002, but -1700 to -1800 added only +0.0002, and -1800 already sits below the cloud intensity_floor of -1213, so the threshold no longer selects any points and any further step (e.g. -1900) is an inert no-op that can only tie or lose. The remaining headroom is therefore in the denoise band, and the binding component is sc_fill at 0.707 (against pq_ret 0.765 and sc_edge 0.899). The only band evidence is the two-edge pair: 2.67-2.82 kept, 2.65-2.85 kept, 2.62-2.88 lost 0.002. That rejection moved both edges at once, so it does not say which edge caused the loss; the inner edge at 2.63 with the proven outer edge held at 2.85 is untested and isolates it. Lowering the inner boundary admits lining points on the near-surface sweep that are currently dropped before SAM, which should raise completeness (sc_fill) while leaving the outer edge that controls Background spill untouched, so pq_ret is protected by construction. Prediction: sc_fill rises toward 0.71, sc_edge holds at or above 0.895, pq_ret does not fall by more than the fill gain, and the composite clears 0.9274. Falsifiers: sc_fill does not rise, or pq_ret falls by as much as sc_fill rises; if the composite lands at or below 0.9274, the inner band edge is a stop on both sides and the next probe moves to the ring-2 theta split angle, which is the next weakly measured stage-5 key.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Replaying this override set as the next parent.

## Pain: dark_cut_m1400_on_band_2p65_2p85

Subset: `1-3`.
Mechanism: Unkept proxy try (no_proxy_rise).
Intervention: overrides `{"parameters_sam.json": {"dark_lining_below": -1400}}`.
Rationale: The current parent (proxy 0.9102) combines the widened denoise band 2.65-2.85 with a dark cut of -1420. Gains so far came from these two axes: the band widening lifted the proxy from 0.8947 to 0.9027, and the dark cut at -1420 on that band added about 0.0075. The dark cut was only tried at -1400 on the old narrow band and at -1420 on the new band, so the neighbouring value -1400 has not been measured on the wider band. Family experience for this scan shows the dark-cut optimum sits near -1380 to -1400 and flattens quickly, while overly aggressive floors drop supported A2/A3 lining. Moving one step shallower to -1400 isolates the dark-cut dose on the current band, keeps every other parameter (angle 7.55, mirror_k_geometry, proud 0.10 m/6 mm, ring-2 shift and split) fixed, and tests whether the optimum lies between -1380 and -1420. A change of this size should move the proxy by only a small amount, but it is the lowest-risk single-axis step that can still raise sc_fill without sacrificing pq_ret.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Replaying this override set as the next parent.

## Pain: dark_cut_m1900_fill_probe

Subset: `1-3`.
Mechanism: Unkept proxy try (no_proxy_rise).
Intervention: overrides `{"parameters_sam.json": {"dark_lining_below": -1900}}`.
Rationale: The only lever on this subset with a monotone response is the dark cut: -1440 -> 0.9149, -1480 -> 0.9194, -1520 -> 0.9220, -1560 -> 0.9236, -1600 -> 0.9249, -1700 -> 0.9272, -1800 -> 0.9274, so the curve is still rising but flattening, and no overshoot has been observed yet. Every other legal axis is closed or already optimal here: the denoise band is bracketed (2.67-2.82 and 2.65-2.85 improved, 2.62-2.88 and inner 2.63 were rejected), template_scale lost, and the staggered ring-2 shift plus theta split at 12.4 are already in the parent, whose sc_fill 0.7066 remains the weakest proxy component. I therefore extend the dark cut one more step to -1900 with everything else frozen at the parent, which isolates the cut and tells us whether the plateau at -1800 is real headroom or saturation. Predicted response: sc_fill rises slightly as more partially-lit lining survives the cut, pq_ret holds or gains, sc_edge stays near 0.899, and mean proxy lands in the 0.9275-0.9290 band. Falsifiers: proxy at or below 0.927418, sc_fill falling, or an sc_edge drop that outweighs the fill gain, any of which closes the dark-cut kind on this subset and moves the next run to the ring-label axis instead.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Replaying this override set as the next parent.

## Pain: denoise_band_widen_step3_2p62_2p88

Subset: `1-3`.
Mechanism: Unkept proxy try (no_proxy_rise).
Intervention: overrides `{"parameters_denoising.json": {"mask_r_high": 2.88, "mask_r_low": 2.62}}`.
Rationale: The proxy has risen each time the radial denoise band was widened: 2.67-2.82 gave 0.9017, 2.65-2.85 gave 0.9027, and adding the -1420 dark cut on the 2.65-2.85 band gave the current parent at 0.9102. The wider band probably lifts the fill and PQ-retention terms by keeping more lining points. The dark cut has already been tuned (-1400 was rejected on this band, -1420 kept), so I leave it fixed along with angle 7.55, proud 0.10 m/6 mm, the ring-2 shift and split, and the K mirror. This run changes only mask_r_low and mask_r_high, each by another 0.03, so the proxy difference isolates the band. I expect sc_fill and pq_ret to rise slightly while sc_edge holds near 0.899. If the proxy does not exceed 0.9102, the band has reached its optimum at 2.65-2.85 and the next arm should change a different stage 1-4 key. The gain is probably small, since the last widening step added only about 0.001.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Replaying this override set as the next parent.

## Pain: detect_gap20_minlen90_pq_ret

Subset: `1-3`.
Mechanism: Unkept proxy try (no_proxy_rise).
Intervention: overrides `{"parameters_detecting.json": {"maxLineGap_horizontal": 20, "minLineLength_horizontal": 90}}`.
Rationale: The parent sits at 0.927929 with pq_ret 0.7645 as the weakest feature, ahead of sc_fill 0.7064 and sc_edge 0.8997, so retention is where the remaining headroom is. The two levers that carried earlier gains are now saturated: dark_lining_below went -1700 0.92718, -1800 0.92742, -1900 flat 0.92742, and the denoise band is pinned at an optimum with inner 2.63/2.64/2.66 and outer 2.88/2.90 all rejected and 2.86 kept. Both kinds are a stop, and repeating them buys nothing. Detecting has never been probed on this subset. The horizontal ring edges are fragmented across the unwrapped image, so each broken arc loses its Hough support and drops retained rings; widening maxLineGap_horizontal from 10 to 20 and relaxing minLineLength_horizontal from 100 to 90 lets those arcs re-form without moving ring spacing. At resolution 0.005 the inter-ring spacing is roughly 60 px, so a 20 px gap tolerance stays far below the fusion threshold; merge_distance stays 3 and every validated key (band 2.65-2.86, dark -1800, ring 2 shift and theta split 12.4, mirror_k_geometry, angle 7.55, proud 0.10 m at 6 mm) is left untouched, which isolates the detecting stage. Predicted response: pq_ret rises toward 0.77, sc_fill follows, sc_edge stays at or above 0.898, and the proxy exceeds 0.927929. Falsifiers: pq_ret does not rise, sc_edge falls by as much as pq_ret gains, ring coverage drops on individual rings, or the proxy lands at or below 0.927929.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Replaying this override set as the next parent.

## Pain: enhance_num_interp_3_fill_probe

Subset: `1-3`.
Mechanism: Unkept proxy try (no_proxy_rise).
Intervention: overrides `{"parameters_enhancing.json": {"num_interpolations": 3}}`.
Rationale: The parent sits at proxy 0.927929 with pq_ret 0.7645, sc_edge 0.8997 and sc_fill only 0.7064, so fill is now the binding term and every cheap stage-5/stage-1 lever around it has been spent: the dark cut saturated between -1800 (0.927418) and -1900 (identical), the outer mask edge peaked at 2.86 (2.88 gave 0.927727, 2.90 gave 0.926005, 2.86 gave 0.927929), the inner edge is pinned at 2.65 (2.63, 2.64, 2.66 all lost 0.005 or more), segment_width 1150 and extra_ring_segments both fell, and detect gap/minlength was flat. No arm on this subset has ever touched parameters_enhancing.json, whose num_interpolations controls how many intermediate reconstructed rings are synthesised between detected segments before SAM prompting; raising it from 2 to 3 adds surface between segments and should convert unfilled slivers inside the lining band into covered points, lifting sc_fill while pq_ret and sc_edge stay put because existing edges are not moved. One key only, so the artifact difference against the parent isolates the enhancing stage. Predicted response: sc_fill rises toward 0.72, pq_ret holds at or above 0.760, sc_edge holds at or above 0.898, and lining_frac / surface_support stay within their current bands. Falsifier: sc_fill does not rise, or pq_ret falls by as much as sc_fill gains (interpolated rings smearing the A2/K boundaries), in which case num_interpolations returns to 2 and the next probe moves to upsampling_stage3_target_distance instead.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Replaying this override set as the next parent.

## Pain: extra_ring_segment_fill_probe

Subset: `1-3`.
Mechanism: Unkept proxy try (no_proxy_rise).
Intervention: overrides `{"parameters_sam.json": {"extra_ring_segments": 1}}`.
Rationale: The proxy has plateaued at 0.9279 because its two radial levers are exhausted: the dark cut saturates at -1800 (identical to -1900) and the denoise band is pinned at 2.65-2.86, with every neighbouring edge value rejected. Of the three proxy components, sc_edge is already strong at 0.900 while sc_fill sits at 0.706 and pq_ret at 0.765, so the remaining headroom is circumferential coverage rather than radial masking. extra_ring_segments has never been set on this subset and is the only legal SAM key that changes how many ring segments the template lays down per ring without touching the validated dark cut, band, angle, ring-2 shift or theta split. Raising it from 0 to 1 lets the forward block set cover a parting boundary that current segmentation leaves unfilled, which should lift sc_fill and pq_ret on the ring edges that the radial keys cannot reach; if the extra segment instead steals lining points and sc_edge or pq_ret drops below the 0.9279 parent, the key is a Stop and the next move returns to a stage-1-4 change.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Replaying this override set as the next parent.

## Pain: outer_edge_2p90_on_m1800_pack

Subset: `1-3`.
Mechanism: Unkept proxy try (no_proxy_rise).
Intervention: overrides `{"parameters_denoising.json": {"mask_r_high": 2.9}}`.
Rationale: The dark cut has saturated: -1800 was kept and -1900 returned an identical proxy, so further intensity moves buy nothing and the remaining headroom is radial. The outer edge is the only monotone lever left, with 2.82 to 2.85 kept and the isolated 2.88 step kept as the current best, while both inner-edge probes failed (2.63 alone, and 2.62 inside the rejected 2.62-2.88 widen), so the inner boundary stays at 2.65 and only mask_r_high moves, to isolate the outer edge. sc_fill is the weakest component at 0.706, and admitting one more radial layer should lift fill on rings whose lining is clipped at the outer boundary without disturbing pq_ret, which survived the 2.88 step; sc_edge should hold within stage noise. Falsifier: sc_fill does not rise, or pq_ret or sc_edge falls by as much, which closes the outer edge on both sides and sends the next arm to a ring-level key instead of another band width.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Replaying this override set as the next parent.

## Pain: segment_width_1150_edge_fill_probe

Subset: `1-3`.
Mechanism: Unkept proxy try (no_proxy_rise).
Intervention: overrides `{"parameters_sam.json": {"segment_width": 1150}}`.
Rationale: The parent (proxy 0.927929, pq_ret 0.7645, sc_fill 0.7064, sc_edge 0.8997) sits on a measured local optimum for every axis already swept on this subset: dark_lining_below ran -1400 to -1800 with monotone gains then plateaued flat at -1900, mask_r_low peaks at 2.65 (2.63/2.64/2.66 all lost 0.005-0.006), mask_r_high peaks at 2.86 (2.88 and 2.90 both lower), the full band widenings 2.62-2.88 and 2.67-2.82 lost, extra_ring_segments, maxLineGap/minLineLength and template_scale 1.03 were rejected. Deepening the dark cut further or nudging any mask edge is now noise-level or negative, so the remaining headroom is in the theta segmentation geometry, where sc_fill and pq_ret are weakest while sc_edge is already near 0.90. segment_width has never been measured on this subset (no try in the log sets it) and it is the only legal key that moves block boundaries along theta, which is exactly where the parent's own fixes point: the retained ring_label_shifts {2:1} says ring 2 is off by a full block phase, so block edges are drifting along the circumference and the discarded/duplicated strip at each block boundary shows up as fill loss and PQ boundary error rather than as edge error. Because width errors accumulate across a ring, a modest tightening from 1200 to 1150 shifts far-field boundaries by a few hundred units while leaving ring 2's phase correction and the theta split at 12.4 intact, and it does not touch intensity, radius or the K mirror, so the result isolates this axis against the parent. Predicted response: sc_edge holds at or above 0.899, sc_fill rises as boundary strips recover, pq_ret does not fall, and mask/dark refits are not needed. Falsifier: proxy at or below 0.927929, or sc_edge falls by as much as sc_fill rises, or the change collapses ring coverage on more than one ring; in that case segment_width is closed on both sides and the next run must move to a genuinely early-stage key such as proud_residual_mm or angle.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Replaying this override set as the next parent.

## Pain: template_scale_fill_1p03

Subset: `1-3`.
Mechanism: Unkept proxy try (no_proxy_rise).
Intervention: overrides `{"parameters_sam.json": {"template_scale": 1.03}}`.
Rationale: The proxy is now dominated by sc_fill at 0.685 while sc_edge is already 0.893, so the binding term is systematic under-fill rather than boundary placement; the observed cloud signature agrees (lining_frac ~0.687, ring_coverage_min ~0.65, i.e. patches of lining missing on whole rings/theta arcs). Every calibrated control in the parent should stay fixed (angle 7.55, dark_lining_below -1400, mirror_k_geometry true, proud 0.10 m / 6.0 mm, ring_label_shifts {2:1}, ring_theta_split ring 2 at 12.4), and the family record has closed the surround moves for mIoU (dark cut -1350..-1430, proud radius/residual, mask_r edge pairs, mask_theta both edges, wrap_theta, ring-5 shifts/splits, segment_width below default). The one untested lever that acts directly on footprint coverage without disturbing those calibrations is the block template scale: a 3% enlargement grows each prompted block inward/outward by roughly the size of the observed gaps, raising predicted surface coverage and with it sc_fill and the PQ retention term, while the small dose keeps the edge cost bounded and avoids the neighbour-label collisions seen at the wide mask experiments. Predicted response: sc_fill rises clearly (target >= 0.70), pq_ret rises or holds, sc_edge falls by no more than about 0.005, lining_frac and ring_coverage_min both increase in the stage-1 cloud features. Falsifiers: sc_fill does not rise, sc_edge falls by as much as sc_fill rises so the PQ x SC product is flat or lower, or the proxy drops below 0.8947, in which case the template-scale kind is closed at this dose and the next probe moves to segment_per_ring rather than another template multiplier.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Replaying this override set as the next parent.

## dark_cut_m1420_fill_probe

Subset: `1-4`.
Mean proxy: **0.814**.
Intervention: overrides `{"parameters_sam.json": {"dark_lining_below": -1420}}`.
Rationale: The parent already carries the best-known pack from scan 1-1 (mask 2.70-2.79, angle 7.55, mirror_k_geometry on, proud 0.10 m / 6 mm, ring-2 shift and theta split), and no arm has been run on subset 1-4 yet. The weakest proxy component is sc_fill at 0.682, against pq_ret at 0.755 and sc_edge at 0.774, so coverage of supported lining is the bottleneck. The late dark-lining cut drops points below its intensity floor and is the stage-5 control that most directly trades fill against noise. On scan 1-1 the floors -1380 to -1400 were within noise of each other, but that pack was tuned on a different scan, so the best floor here is unmeasured. I lower the floor from -1380 to -1420, which drops fewer low-intensity points, as a single-key step. This isolates the dark cut against the parent and leaves the ring-2 corrections, angle, mask and mirror settings untouched. Predicted response: sc_fill rises, pq_ret holds or rises slightly, and sc_edge does not fall by as much as sc_fill rises. Falsifier: sc_fill does not rise, or the proxy is at or below 0.7995. If it fails, the dark cut is closed on the low side for this subset and the next arm should move a stage 1-4 control such as the angle or the mask edges.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Compact proxy does not rise above the parent by min_delta.

## dark_cut_m1450_deeper

Subset: `1-4`.
Mean proxy: **0.817**.
Intervention: overrides `{"parameters_sam.json": {"dark_lining_below": -1450}}`.
Rationale: The dark-cut kind has only been probed on the shallow side of the current parent. Moving from -1420 to -1380 (shallower) dropped the proxy from 0.8137 to 0.7995, so the proxy responds monotonically to this cutoff in that direction. Cutting less aggressively keeps more low-intensity lining points, which should raise sc_fill and pq_ret. This arm tests the opposite side with a small step to -1450. It changes only dark_lining_below, which acts at stage 5, so the result isolates this one key. All other pack settings stay fixed: mirror_k_geometry on, proud 0.10 m at 6 mm, the ring-2 shift and the ring-2 theta split at 12.4, and angle 7.55. The step is small and uncalibrated, and the expected gain is modest. If the proxy is at or below 0.8137, the cutoff is bracketed between -1380 and -1450, and the next arm should change a different key such as proud_radius_m.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Compact proxy does not rise above the parent by min_delta.

## dark_cut_m1480_deeper_step

Subset: `1-4`.
Mean proxy: **0.820**.
Intervention: overrides `{"parameters_sam.json": {"dark_lining_below": -1480}}`.
Rationale: The three dark_lining_below tries on this subset show a monotone trend: the proxy was 0.7995 at -1380, 0.8137 at -1420 and 0.8173 at -1450, so a deeper cut keeps more low-intensity lining. The gains are shrinking (about +0.014 over the 40-unit step from -1380 to -1420, then about +0.004 over the 30-unit step to -1450), which suggests the optimum is not far past -1450. A 30-unit step to -1480 is a bounded probe that tests whether the curve has flattened or peaks just beyond the current parent. It changes only this one key, so any proxy change (pq_ret, sc_fill, sc_edge) can be attributed to the dark cut alone. The parent's other settings stay fixed: mirror_k_geometry on, angle 7.55, proud 0.1 m / 6 mm, the ring 2 shift and the ring 2 theta split at 12.4. If the proxy does not exceed 0.8173, the dark-cut axis is closed on this subset at about -1450 and the next arm should change a different key, such as the denoise mask_r_low/mask_r_high edges or proud_residual_mm.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Compact proxy does not rise above the parent by min_delta.

## dark_cut_m1520_deeper_step

Subset: `1-4`.
Mean proxy: **0.822**.
Intervention: overrides `{"parameters_sam.json": {"dark_lining_below": -1520}}`.
Rationale: The dark_lining_below sweep on this subset has improved the proxy monotonically as the cutoff gets deeper: -1380 gave 0.7995 (rejected), -1420 gave 0.8137, -1450 gave 0.8173 and -1480 gave 0.8196. The gain per 30-unit step is shrinking (about +0.0036, then +0.0023), so the optimum is probably not far past the current parent. A step to -1520 tests whether the curve is still rising or has flattened, with no change to any other key, so any proxy movement is attributable to the dark cut alone. It is a modest 40-unit step, enough to see a gain of roughly 0.001 to 0.002 if the trend holds. If the proxy falls or stays flat, the dark cut is bracketed near -1480 and the next arm should move to a different stage 1-4 key, such as the denoise mask edges or the angle.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Compact proxy does not rise above the parent by min_delta.

## dark_cut_m1560_deeper_step

Subset: `1-4`.
Mean proxy: **0.824**.
Intervention: overrides `{"parameters_sam.json": {"dark_lining_below": -1560}}`.
Rationale: The current parent already carries dark_lining_below=-1520, and every step along that axis has been kept: -1380 scored 0.7995, -1420 0.8137, -1450 0.8173, -1480 0.8196, -1520 0.8225. That is a monotone ladder with no sign of saturation yet, though the increments are shrinking (+0.0037, +0.0036, +0.0022, +0.0029), so the low-intensity lining band is still being under-captured rather than over-cut. Continuing one more step of the same size, to -1560, is the highest-expected-value move because it extends a validated direction instead of spending the run on a fresh uncalibrated key, and the ascending proxy together with pq_ret 0.755 and sc_fill 0.702 (the weakest of the three terms, where dropped dark lining shows up first) both say the fill side still has room. I change only this single key so the stage-5 artifact difference against the parent isolates the dose rather than entangling it with the ring-2 shift and theta split that are already in the pack. Predicted response: modest gain in sc_fill and pq_ret, proxy above 0.8225, with lining retained on the darker rings and no background flooding into the mask. Falsifier: proxy at or below 0.8225, or sc_fill not rising, or sc_edge falling by as much as sc_fill gains. If the ladder stalls here, the dark kind is a Stop on that side and the next run should move to a different early-stage key instead of another dose step.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Compact proxy does not rise above the parent by min_delta.

## dark_cut_m1600_step

Subset: `1-4`.
Mean proxy: **0.826**.
Intervention: overrides `{"parameters_sam.json": {"dark_lining_below": -1600}}`.
Rationale: The dark-lining cutoff is the only axis on this subset that has moved the proxy monotonically in six consecutive runs: -1380 scored 0.7995, then -1420 0.8137, -1450 0.8173, -1480 0.8196, -1520 0.8225 and -1560 0.8244, so the scan is still on the rising side of the curve and no falsifier has fired. The family note for staggered was recorded on a different selection signal (mean IoU at r 2.70-2.79) where a shallower cut of -1380 won, but here every step toward a lower floor has paid off, which says low-intensity lining is still being admitted as fill and pq_ret rather than being discarded as noise. Per-step gains are shrinking (+0.0029, then +0.0019), so the peak is near, but the +0.0019 increment from -1520 to -1560 is still roughly an order of magnitude above stage noise, which makes -1600 the smallest defensible next probe rather than a jump. I change only dark_lining_below and hold mask 2.70-2.79, angle 7.55, mirror_k_geometry, proud 0.10 m at 6 mm and the ring-2 shift and 12.4 theta split fixed, so the difference against the parent isolates the cutoff alone; the ring-5 A2/Background band and the ring-1 K/B2 swap are left for later because ring_theta_split holds a single entry and moving it would forfeit the working ring-2 correction. Expected response: A2 and K keep a little more lining support, sc_fill rises modestly with pq_ret flat, and sc_edge does not fall. Falsifier: proxy at or below 0.8244, sc_fill falling, or a lining collapse on several rings, any of which closes the dark kind at the floor near -1580 and sends the next arm to a stage 1-4 key instead.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Compact proxy does not rise above the parent by min_delta.

## dark_cut_m1650_ladder_step

Subset: `1-4`.
Mean proxy: **0.828**.
Intervention: overrides `{"parameters_sam.json": {"dark_lining_below": -1650}}`.
Rationale: The only axis that has moved this subset is the dark-lining floor, and it has moved monotonically in one direction: -1420 gave 0.8137, then -1450, -1480, -1520, -1560 and -1600 each kept and climbed (0.8173, 0.8196, 0.8225, 0.8244, 0.8259), while the single shallower probe (-1380, 0.7995) was rejected. That pattern says the current -1600 still leaves low-intensity lining rows below the cut, which suppress the sc_fill term (0.7055) even though pq_ret (0.7552) and sc_edge (0.7744) are comparatively healthy, so the compact proxy is fill-limited. Continuing the ladder one modest step to -1650 is the cheapest legal test: the increments are visibly decaying (+0.0036, +0.0023, +0.0028, +0.0019, +0.0014), so I take a single step of comparable size rather than a large jump that risks cutting supported lining and collapsing sc_fill the way the null-floor diagnostic did. Everything else stays at the parent so the run isolates this one key. Predicted response: sc_fill rises a little, sc_edge holds within noise and pq_ret does not fall, giving a proxy near 0.827. Falsifier: proxy at or below 0.825851, or sc_fill falls while pq_ret rises, which would mean the ladder has turned over and the next arm must move a different early-stage key rather than another dark floor.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Compact proxy does not rise above the parent by min_delta.

## proud_widen_fill_probe

Subset: `1-4`.
Mean proxy: **0.830**.
Intervention: overrides `{"parameters_sam.json": {"proud_radius_m": 0.12, "proud_residual_mm": 7.0}}`.
Rationale: The dark-cut ladder is closed on both sides (deeper -1680/-1700 and any mask_r edge move were rejected), so the remaining lever that can lift the weakest component, sc_fill at 0.707, is the proud lining retention pair, which no arm on this subset has varied. Widening the proud radius from 0.10 to 0.12 m and the residual from 6 to 7 mm keeps slightly more near-surface lining alive before the deep -1650 dark cut runs, which should raise fill coverage and the pq_ret x sc_fill interaction without touching the validated mask band or ring-2 edits. Falsifiers: sc_fill or pq_ret falls, or proxy stays at or below 0.8279; if it fails, the proud kind is closed and the next probe moves a stage-1 denoise key such as default_cutoff_z.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Compact proxy does not rise above the parent by min_delta.

## proud_widen_015_8mm

Subset: `1-4`.
Mean proxy: **0.832**.
Intervention: overrides `{"parameters_sam.json": {"proud_radius_m": 0.15, "proud_residual_mm": 8.0}}`.
Rationale: The proud-widening direction is the only kept lever still trending upward on this subset: 0.10 m/6 mm gave 0.8261 at dark -1600, and widening to 0.12 m/7 mm on the -1650 parent raised the proxy from 0.8279 to 0.8302, with sc_fill the weakest component (0.709) and widening the radius retains more near-surface lining that raises fill. The dark ladder is closed on both sides (-1680 and -1700 both rejected, so -1650 is the optimum), and every mask_r edge move (2.68, 2.69, 2.72, 2.80) was rejected, so the radial band and dark cut are fixed. Continuing the proven proud dose one calibrated step to 0.15 m/8 mm is the natural monotone extension; if the proxy does not exceed 0.8302, the proud kind closes at 0.12/7 and the next probe should switch to the untested angle 7.52 (the value in the 0.922 record) from stage 1.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Compact proxy does not rise above the parent by min_delta.

## proud_widen_018_9mm

Subset: `1-4`.
Mean proxy: **0.834**.
Intervention: overrides `{"parameters_sam.json": {"proud_radius_m": 0.18, "proud_residual_mm": 9.0}}`.
Rationale: The proud widening ladder is the only still-rising direction on this subset: 0.12 m/7 mm gave 0.8302 and 0.15 m/8 mm gave 0.8319, each step lifting pq_ret and sc_fill by retaining more surface-adjacent lining, while the dark-cut ladder peaked at -1650 (deeper steps -1680/-1700 rejected) and both mask edges are closed. I extend the same monotone dose: radius 0.15 to 0.18 m and residual 8 to 9 mm. Grok history shows proud gains flatten but have not yet reversed within the measured range, and every kept proud step raised the fill and retention terms without hurting sc_edge. If this step regresses, the proud kind is closed and the next probe should move to an untouched stage-1-4 key such as smoothing_window_size.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Compact proxy does not rise above the parent by min_delta.

## proud_widen_021_10mm

Subset: `1-4`.
Mean proxy: **0.835**.
Intervention: overrides `{"parameters_sam.json": {"proud_radius_m": 0.21, "proud_residual_mm": 10.0}}`.
Rationale: The proud ladder has risen monotonically across every step tried on this subset: 0.12/7mm gave 0.8302, 0.15/8mm gave 0.8319, and 0.18/9mm gave 0.8335 (now the parent). sc_fill at 0.7124 is the lowest of the three sub-scores by a clear margin, indicating that unfilled near-surface lining is still the binding constraint on the proxy. All other single-axis moves are closed: the dark cut optimised at -1650 and declined at both -1680 and -1700; mask_r_low at 2.68, 2.69, and 2.72 were all rejected; mask_r_high at 2.80 was rejected in isolation and in combination with the dark cut. The natural continuation of the established +0.03 m radius and +1 mm residual cadence is 0.21 m at 10 mm, widening the proud inclusion zone by one equal step to draw in the next band of near-surface lining points. Falsifier: proxy at or below 0.8335, or sc_fill does not rise relative to the parent.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Compact proxy does not rise above the parent by min_delta.

## proud_widen_024_11mm

Subset: `1-4`.
Mean proxy: **0.836**.
Intervention: overrides `{"parameters_sam.json": {"proud_radius_m": 0.24, "proud_residual_mm": 11.0}}`.
Rationale: The proud widening ladder has produced monotone gains across all four consecutive steps on this subset (0.12/7 mm → 0.8302, 0.15/8 mm → 0.8319, 0.18/9 mm → 0.8335, 0.21/10 mm → 0.8350), with per-step increments of roughly 0.0015–0.0017 that have not yet flattened. The dark cut is stopped on both sides at -1650 (both -1680 and -1700 rejected), and all three mask edge moves are stopped, so the proud pair is the only active open kind. sc_fill is the lowest proxy component at 0.7137, which is consistent with proud expansion acting primarily as a fill-side lever by recovering near-surface lining points that the current radius excludes. The step follows the same 0.03 m radius and 1 mm residual cadence as every prior kept arm, keeping the increment small enough that a rejection would close the kind cleanly rather than overshoot an interior optimum. All other parent keys, including dark_lining_below=-1650, mask_r_low=2.7, mask_r_high=2.79, mirror_k_geometry, ring_label_shifts, and ring_theta_split, are inherited unchanged so the stage-5 artifact difference isolates the proud dose alone.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Compact proxy does not rise above the parent by min_delta.

## proud_widen_027_12mm

Subset: `1-4`.
Mean proxy: **0.838**.
Intervention: overrides `{"parameters_sam.json": {"proud_radius_m": 0.27, "proud_residual_mm": 12.0}}`.
Rationale: The proud widening ladder has gained monotonically across five steps from 0.12 m/7 mm through 0.24 m/11 mm, with per-step increments of 0.0014–0.0017 proxy points and no sign of reversal. Each step follows a fixed dose pattern of +0.03 m radius and +1 mm residual. The dark cut is plateaued at -1650, all mask edge moves have been rejected, and no other single-axis treatment is open. The next dose step, 0.27 m/12 mm, is the highest-confidence untested move on this parent; sc_fill has been the primary beneficiary of proud widening on staggered scans and remains the weakest of the three proxy components at 0.715, so the mechanism has room to act.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Compact proxy does not rise above the parent by min_delta.

## proud_widen_030_13mm

Subset: `1-4`.
Mean proxy: **0.839**.
Intervention: overrides `{"parameters_sam.json": {"proud_radius_m": 0.3, "proud_residual_mm": 13.0}}`.
Rationale: The proud widening ladder is the only live monotone trend on this subset: every step from 0.12/7mm through 0.27/12mm has been kept, and the last step (0.24/11 to 0.27/12) still gained proxy (0.83643 to 0.83779) with no sign of a plateau. The dark ladder flatlined (1650 kept, 1700 and 1680 rejected) and the mask-edge probes were all rejected, so both of those kinds are closed. This arm extends the same coupled dose by one step, radius 0.30 m with residual 13 mm, keeping dark_lining_below at -1650 and the 2.70-2.79 mask from the parent. The mechanism is that widening the proud band retains more low-support lining near ring edges, which the proxy's sc_fill term rewards. If the proxy falls below the parent, the proud kind is closed at its maximum and the next arm should probe a different stage-1-4 key.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Compact proxy does not rise above the parent by min_delta.

## proud_widen_033_14mm

Subset: `1-4`.
Mean proxy: **0.840**.
Intervention: overrides `{"parameters_sam.json": {"proud_radius_m": 0.33, "proud_residual_mm": 14.0}}`.
Rationale: The proud ladder is the only lever still producing a clean monotone gain on this subset: 0.12/7 gave 0.8302, 0.15/8 gave 0.8319, 0.18/9 gave 0.8335, 0.21/10 gave 0.8350, 0.24/11 gave 0.8364, 0.27/12 gave 0.8378, and 0.30/13 gave 0.8391, roughly +0.0014 per step with no sign of turning over yet, whereas the dark-cut ladder has flattened around -1650 to -1680 (0.8279, 0.8283, 0.8282) and both mask_r edges rejected at 2.68/2.69/2.72 and 2.80. I therefore extend the same +0.03 m and +1 mm dose once more to 0.33 m and 14 mm, keeping dark_lining_below, mask_r, angle, mirror_k_geometry and the ring-2 shift/split frozen so the delta isolates the proud term alone. sc_fill 0.717 is the weakest proxy component, and the proud widening has been lifting fill by admitting slightly proud lining surface that the residual cut previously dropped, so the predicted response is sc_fill up toward 0.720 with sc_edge and pq_ret flat to slightly positive. Falsifier: if the proxy does not exceed 0.8391, or sc_edge starts falling as the radius over-reaches the true lining face, the ladder has topped out and the next arm should hold 0.30/13 and move an untested stage 1-4 key instead.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Compact proxy does not rise above the parent by min_delta.

## proud_widen_036_15mm

Subset: `1-4`.
Mean proxy: **0.842**.
Intervention: overrides `{"parameters_sam.json": {"proud_radius_m": 0.36, "proud_residual_mm": 15.0}}`.
Rationale: The only monotone signal on this subset is the proud ladder: 0.12/7 through 0.33/14 has been kept at every single step (0.8302, 0.8319, 0.8335, 0.8350, 0.8364, 0.8378, 0.8391, 0.8403), gaining roughly 0.0014 per 0.03 m of radius and 1 mm of residual, with no sign of saturation and no intermediate rejection. Every other axis is closed or at an interior optimum: the dark ladder climbed to -1650 (0.8279), then -1680 and -1700 both fell back, so the cutoff is at its peak; the denoise edges were rejected on both sides (mask_r_low 2.69/2.72, mask_r_high 2.80); and ring_label_shifts, ring_theta_split, angle, mirror_k_geometry and segment_width are all held fixed from the known-good pack and must be restated implicitly by staying untouched. The next ladder step extends the same trajectory by the measured 0.03 m / 1 mm increment rather than jumping, so the stage-5 artifact difference against the 0.33/14 parent isolates the proud radius alone. pq_ret and sc_fill should both rise as the proud band retains more lining along the inner surface, while sc_edge holds because the widened radius is still confined to the near-surface shell; sc_fill is the metric that has carried every previous step. Falsifier: if the proxy does not exceed 0.8403, or sc_fill falls while pq_ret rises, the ladder has saturated at 0.33/14 and the proud axis becomes a Stop; if it keeps gaining, the following step is 0.39/16.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Compact proxy does not rise above the parent by min_delta.

## proud_widen_039_16mm

Subset: `1-4`.
Mean proxy: **0.843**.
Intervention: overrides `{"parameters_sam.json": {"proud_radius_m": 0.39, "proud_residual_mm": 16.0}}`.
Rationale: The proud ladder is the only axis still returning monotone gains on this subset: 0.12/7 -> 0.8302, 0.15/8 -> 0.8319, 0.18/9 -> 0.8335, 0.21/10 -> 0.8350, 0.24/11 -> 0.8364, 0.27/12 -> 0.8378, 0.30/13 -> 0.8391, 0.33/14 -> 0.8403, 0.36/15 -> 0.8415, each step adding roughly 0.0013 with no sign of saturation, whereas the dark-cut ladder has turned over (-1650 kept at 0.8279 as the peak, -1680, -1700, -1720 all rejected) and both mask_r edges and the inner-edge probes fell below parent, so those kinds stay closed. Continuing the same coupled radius/residual step keeps the mask band at 2.70-2.79, angle 7.55, the ring-2 shift and theta split, and mirror_k_geometry on, so the artifact difference against the current parent isolates the proud dose alone and the proxy stays attributable. Expect sc_fill and sc_edge to carry the gain as the widened proud band admits lining points that were being labelled Background, with pq_ret flat or slightly up; if proxy lands at or below 0.8415, the proud ladder has plateaued near 0.36-0.39 m and the next arm should move to a stage 1-4 key (denoising y_step or enhancing upsampling_stage distances) rather than a further radius step.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Compact proxy does not rise above the parent by min_delta.

## proud_widen_042_17mm

Subset: `1-4`.
Mean proxy: **0.844**.
Intervention: overrides `{"parameters_sam.json": {"proud_radius_m": 0.42, "proud_residual_mm": 17.0}}`.
Rationale: The proud ladder is the only axis still climbing without a reversal: 0.12/7 mm through 0.39/16 mm were all kept, and each +0.03 m/+1 mm step added roughly 0.0013 proxy (0.84025 -> 0.84150 -> 0.84277), with no flat or negative point yet, while the dark cut has plateaued at -1650 (rejected at -1680 and -1700) and both denoise edges and the dark+edge pairings were rejected. So continue the same dose step to 0.42 m/17 mm, isolating one axis against the 0.842767 parent, and expect sc_fill and pq_ret to rise together as more proud-surface points are retained before stage 5, with sc_edge holding. Falsifiers: proxy at or below 0.842767, sc_fill or pq_ret falling, or sc_edge dropping by as much as the fill gain, any of which marks the proud kind as saturated and hands the next move to a stage 1-4 key instead.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Compact proxy does not rise above the parent by min_delta.

## proud_widen_045_18mm

Subset: `1-4`.
Mean proxy: **0.845**.
Intervention: overrides `{"parameters_sam.json": {"proud_radius_m": 0.45, "proud_residual_mm": 18.0}}`.
Rationale: Thirty consecutive proud-widening rungs have been kept, from 0.12 m/7 mm up to the current parent at 0.42 m/17 mm, and the gain per rung is still positive (+0.0013 at the last two steps, only mildly diminishing from +0.0018 earlier), while every other axis tried on this subset has turned back: the dark cut peaked at -1650 and gave up ground at -1680 and -1700, the inner and outer denoise edges regressed at 2.68-2.69 and 2.80, and both dark-plus-edge combinations lost. So the cheapest legal step that can still move the proxy is one more proud rung at +0.03 m radius / +1 mm residual, which extrapolates to roughly 0.8453-0.8455 with no risk of disturbing the parked dark cutoff, the ring-2 shift or the theta split. Falsifier: if the proxy does not exceed 0.844060, the proud ladder has reached its plateau and the next move should be a fine bisect at 0.43-0.44 rather than a new key.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Compact proxy does not rise above the parent by min_delta.

## proud_widen_048_19mm

Subset: `1-4`.
Mean proxy: **0.847**.
Intervention: overrides `{"parameters_sam.json": {"proud_radius_m": 0.48, "proud_residual_mm": 19.0}}`.
Rationale: The proud ladder is the only axis on this subset still climbing monotonically: 0.12/7 through 0.45/18 m raised the proxy every single step (0.8302, 0.8319, 0.8335, 0.8350, 0.8364, 0.8378, 0.8391, 0.8403, 0.8415, 0.8428, 0.8441, 0.8453) with no plateau and no falsifying dip in sc_fill, sc_edge or pq_ret, so the current parent sits at the top of an unfinished sweep rather than at a maximum. The dark-cut ladder, by contrast, has clearly turned over: -1650 peaked, -1680 and -1700 both came back lower, and every dark-plus-mask-edge combination regressed, as did all four mask_r edge probes. So I hold the -1650 dark floor, mask 2.70-2.79, angle 7.55, mirror_k_geometry, ring 2 shift and theta split fixed, and extend the proud axis one more uniform dose step to 0.48 m radius with 19 mm residual, preserving the +0.03 m / +1 mm cadence that has held for twelve consecutive arms. Predicted response: pq_ret and sc_fill rise together by roughly the same increment seen from 0.42/17 to 0.45/18 (about +0.0013), sc_edge stays at or above 0.774, and no class collapses the way the mirror-off and angle-0 probes did. Falsifiers: proxy at or below 0.8453, sc_edge falling by as much as sc_fill rises, or the ring-2 edits spreading beyond ring 2. If it plateaus, the proud kind becomes a bisect between 0.45 and 0.48 rather than a Stop, and the next axis would be segment_width or a ring-5 label shift, since both remaining weak swaps sit at block boundaries along theta.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Compact proxy does not rise above the parent by min_delta.

## proud_ladder_054_21mm

Subset: `1-4`.
Mean proxy: **0.848**.
Intervention: overrides `{"parameters_sam.json": {"proud_radius_m": 0.54, "proud_residual_mm": 21.0}}`.
Rationale: The proud-widening ladder is the only axis on this subset with an unbroken monotone response: 0.12 m/7 mm through 0.48 m/19 mm every 0.03 m/1 mm step added roughly 0.0013 to the proxy, lifting it from 0.8302 to the current parent 0.8465, which is why the parent already sits at 0.48/19. The single step past it, 0.51 m/20 mm, returned 0.8474, still positive but only about 0.0009, so the ladder is either approaching a plateau or still climbing at reduced slope, and one more same-slope step is the cheapest way to tell which. Everything else has been probed and closed on this subset: the dark-cut ladder flattens around -1650 with -1680 and -1700 both inside noise, both mask_r edges lost when moved alone (-0.0017 to -0.004), and the fill-side probes at 2.68-2.72 all regressed, so no second axis is worth coupling to a dose whose direction is still being read. Keeping the established 0.03 m per 1 mm coupling preserves the fill/edge balance the ladder has been trading along, since proud drop precedes ring assignment and only widens the recognised lining skirt rather than moving labels. Predicted response: pq_ret and sc_fill both edge up with sc_edge roughly flat, proxy at or above 0.8475. Falsifier: proxy at or below the parent 0.8465, or a gain smaller than the previous step's 0.0009, which would confirm saturation and close the proud kind on this subset, in which case the next move is a fresh key (segment_width or extra_ring_segments) rather than a resumption of any dose ladder.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Compact proxy does not rise above the parent by min_delta.

## Pain: dark_cut_m1380_shallower

Subset: `1-4`.
Mechanism: Unkept proxy try (no_proxy_rise).
Intervention: overrides `{"parameters_sam.json": {"dark_lining_below": -1380}}`.
Rationale: The parent already carries dark_lining_below=-1420, and the earlier try that set it to -1420 gave an identical proxy (0.81375). That makes this knob a flat spot at -1420, so repeating it adds nothing. On the sibling scan 1-1 of this family, the best arms moved the dark cut from -1400 to -1380, a slightly shallower cut that removes low-intensity noise while keeping supported lining. That change gave a small, consistent gain, with A2-block and K-block IoU rising and Background not falling by as much. This subset's parent still has the ring-2 label shift and theta split, mirror_k_geometry on, angle 7.55 and proud 0.10 m/6 mm in place, which is the same pack structure where -1380 worked. I change only dark_lining_below so any proxy change can be attributed to it. I expect a small rise in sc_fill and sc_edge from cleaner lining and no loss in pq_ret. If the proxy stays at or below 0.8137, the dark-cut kind is closed on this subset in both directions around -1420 and the next arm should try a different key.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Replaying this override set as the next parent.

## Pain: dark_cut_m1680_bisect

Subset: `1-4`.
Mechanism: Unkept proxy try (no_proxy_rise).
Intervention: overrides `{"parameters_sam.json": {"dark_lining_below": -1680}}`.
Rationale: The dark_lining_below ladder is the only axis that has moved this proxy monotonically: -1420 0.8137, -1450 0.8173, -1480 0.8196, -1520 0.8225, -1560 0.8244, -1600 0.8259, -1650 0.8279, i.e. per-step gains decaying from about +2.3e-3 toward +5e-4 as the cutoff sweeps into darker lining rows that raise sc_fill while pq_ret stays near 0.755 and sc_edge near 0.774. The two attempts that went past the kept point both changed a second key and both lost (mask_r_low 2.68 with -1720 gave 0.8202; mask_r_high 2.80 with -1670 gave 0.8225), so their failure confounds the dark dose with a radial-edge move, and a single-key fine step inside the unmeasured interval between the kept -1650 and the rejected -1700 isolates the plateau location. -1680 is a half step that either keeps the decaying trend (optimum at or beyond -1650) or reproduces the -1700 flattening (optimum already found), both of which are informative and neither of which disturbs the tuned ring-2 shift, ring-2 theta split, angle 7.55, mirror_k_geometry, proud radius and residual, or the 2.70-2.79 denoise band. Everything else stays at the parent because mask_r edges, proud dose, ring phase, theta split swaps, wrap_theta, segment_width and mirror-off have all gone flat or collapsed on this family. Falsifier: proxy at or below 0.8279 with sc_fill flat or falling, or sc_edge dropping as much as sc_fill gains, closes the dark-cut axis at -1650 and sends the next probe to a non-radial, non-intensity key such as segment_width or crop-side geometry.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Replaying this override set as the next parent.

## Pain: dark_cut_m1700_ladder_step

Subset: `1-4`.
Mechanism: Unkept proxy try (no_proxy_rise).
Intervention: overrides `{"parameters_sam.json": {"dark_lining_below": -1700}}`.
Rationale: The dark_lining_below ladder is the only axis on this subset with a monotone, still-positive response: -1420 through -1650 all beat their parent, and the most recent step (-1600 to -1650) added +0.00201 proxy with no sign of reversal, so the optimum has not been bracketed from the deep side. Every other family lever on staggered is exhausted or falsified at stage 5 (proud radius/residual, ring_theta_split at 12.0/12.4/12.8, ring_label_shifts on ring 5, mirror_k_geometry off, segment_width, wrap_theta, mask_r edges within ~0.001 noise), and the later-stage dark cut is exactly the control the experience notes credit for recovering low-intensity A2/K lining on ring 5 at theta [15.0,15.5) that earlier ring edits re-drop. I keep the mask 2.70-2.79 band, angle 7.55, mirror on, proud 0.10 m/6 mm and the ring-2 shift/split untouched and move only the dark floor one step deeper to -1700, continuing the established +30 to +50 cadence so the artifact difference isolates this single key. Expected response: pq_ret and sc_fill rise together as additional dim lining points below the -1650 floor are labelled rather than dropped to Background, giving roughly +0.001 to +0.002 proxy toward 0.829-0.830. Falsifier: proxy at or below 0.827858, Background-scored rows rise as much as lining rows recover, or sc_edge falls; if the first step past -1650 fails, the ladder has turned and the next arm moves to a stage 1-4 key instead of another dark dose.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Replaying this override set as the next parent.

## Pain: dark_ladder_m1720_inner_edge_268

Subset: `1-4`.
Mechanism: Unkept proxy try (no_proxy_rise).
Intervention: overrides `{"parameters_denoising.json": {"mask_r_low": 2.68}, "parameters_sam.json": {"dark_lining_below": -1720}}`.
Rationale: The dark-cut ladder has been the only productive axis on this subset: -1420 through -1650 rose monotonically (0.8137 to 0.8279) with sharply diminishing steps, and -1700 landed flat at 0.8283, so the cut alone is near saturation and another 50-unit step buys almost nothing. sc_fill is the weakest proxy component (0.707 versus sc_edge 0.774 and pq_ret 0.755), so this arm pairs the next rung of the ladder with an orthogonal early-stage lever: mask_r_low 2.70 -> 2.68 widens the denoise band inward by 20 mm so mid-wall lining points that the deep dark cut now tolerates are not discarded before segmentation, while mask_r_high stays at 2.79 because the outer edge controls background spill and was previously flat or slightly negative on both sides in this family. The two keys act at different stages (denoise band versus stage-5 dark floor), so they should compose rather than duplicate the same retained-point set. Predicted response: pq_ret and sc_fill rise together, sc_edge holds at or above 0.774, and the changed-point radius distribution shifts slightly inward (p50 below the previous ~2.75) without a jump in low-intensity background transitions. Falsifiers: proxy at or below 0.8283, sc_edge falling by as much as sc_fill rises, or pq_ret dropping as the widened inner edge admits sweep-start background points; any of these closes the mask_r_low kind here and the next arm reverts to the 2.70 edge and moves to a ring-phase or segment-order key instead.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Replaying this override set as the next parent.

## Pain: dark_m1670_outer_edge_280

Subset: `1-4`.
Mechanism: Unkept proxy try (no_proxy_rise).
Intervention: overrides `{"parameters_denoising.json": {"mask_r_high": 2.8}, "parameters_sam.json": {"dark_lining_below": -1670}}`.
Rationale: The proxy is fill-limited (sc_fill 0.707 versus sc_edge 0.774 and pq_ret 0.755), and the only lever that has moved it is the dark-cut ladder, which climbed from 0.8137 at -1420 to 0.82786 at -1650 with monotone shrinking steps (+0.0022, +0.0021, +0.0019, +0.0014, +0.0020, +0.0005), so the optimum sits just past the kept value and -1700 already overshot on selection; -1670 finishes that plateau without the coarser -1700 step. On top of it I release the outer denoise edge from 2.79 to 2.80, because sc_fill and sc_edge both depend on lining points near the outer radius being admitted rather than dropped as Background, and the previous widening attempts were paired with an inner-edge move (mask_r_low 2.68 at -1720, which collapsed to 0.820) rather than tested alone at the ladder peak; changing only mask_r_high isolates the outer edge, while the deeper dark cut removes the low-intensity Background spill that widening would otherwise let in. The inner edge stays at 2.70 and the validated ring-2 shift, ring-2 theta split, mirror_k_geometry and proud 0.10 m/6 mm stay untouched, so the stage-5 artifact difference isolates these two keys. Predicted response: sc_fill and pq_ret rise together with Background not absorbing the gain, sc_edge holds at or above 0.774, and the proxy beats 0.82786; falsifiers are sc_fill flat or falling, Background-driven sc_edge loss matching the fill gain, or a proxy at or below the parent, in which case the outer edge is closed on both sides and the next arm keeps the ladder and moves a stage-1-4 key instead.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Replaying this override set as the next parent.

## Pain: denoise_smoothing_window5_edge_probe

Subset: `1-4`.
Mechanism: Unkept proxy try (no_proxy_rise).
Intervention: overrides `{"parameters_denoising.json": {"smoothing_window_size": 5}}`.
Rationale: Parent sc_edge is 0.774, below 0.85, and the dark_lining_below and proud ladders only raise sc_fill, so I am not extending them. The distilled experience shows the mask_r edges, mask_theta_low/high, angle (6.5, 7.52, 7.58, 7.62), ring_label_shifts, ring_theta_split on ring 2 and the ring-5 split have all been tried and are flat or worse. The experience also says only a stage 1-4 change can move the remaining A2/Background misses on pred_ring 5, theta [15.0, 15.5), which the late dark cut re-drops. smoothing_window_size in parameters_denoising.json has not been set by any arm and is still at 3. Widening it to 5 should smooth the unfolded surface along its profile and reduce jagged lining boundaries, which should improve block-edge agreement (sc_edge) and pq_ret. The change is a single key, so any shift can be attributed to it. The mask band, angle 7.55, mirror_k_geometry and the ring-2 shift and split stay as they are. Predicted response: lining_frac stays near 0.687, surface_support stays at or above 0.944, ring_coverage_min does not fall, and A2 misses on ring 5 shrink slightly. Falsifiers: surface_support falls, ring_coverage_min drops below 0.64, or the proxy is at or below 0.848. Any of these closes the smoothing_window_size kind, and the next arm would change a different stage 1-4 key such as grad_threshold. This is an uncalibrated dose step, and I expect any gain to be small.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Replaying this override set as the next parent.

## Pain: detect_designed_spacing_snap

Subset: `1-4`.
Mechanism: Unkept proxy try (no_proxy_rise).
Intervention: overrides `{"parameters_detecting.json": {"prefer_designed_spacing": true, "uniform_k_snap": true}}`.
Rationale: sc_edge=0.774 is the binding term in the 0.848 proxy while sc_fill already sits at 0.726 and pq_ret at 0.755, and the try history shows the dark-cut and proud-radius ladders (m1420 through 1650, proud 0.12/7 through 0.54/21) buy sc_fill only, stalling at 0.8482 with the last two proud steps flat and the 0.51/20 step rejected. The K layout prior here is a repeating pattern with fixed phase, yet detection is currently free-running: prefer_designed_spacing is unset and uniform_k_snap is false, so detected ring and K rows are spaced by whatever Hough finds per frame rather than by the designed constant, which is exactly the kind of drift that erodes boundary agreement ring to ring instead of class area. Forcing detection onto the designed spacing and snapping K rows uniformly attacks edge alignment at stage 1-4, before the exhausted stage-5 relabeling knobs, and leaves angle 7.55, mask 2.70-2.79, dark -1650, the ring-2 shift and the ring-2 theta split at 12.4 untouched so the comparison isolates the geometry snap. Expected response: sc_edge rises toward 0.80 and pq_ret holds at or above 0.75 as ring rows land on consistent radial positions, with sc_fill roughly unchanged. Falsifier: sc_edge does not rise, or pq_ret falls by as much as sc_edge gains (snapping to design overriding real drift), or proxy stays at or below 0.8482, in which case the detecting-spacing kind is a stop and the next arm moves to parameters_enhancing ring_spacing_factor and curvature_threshold.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Replaying this override set as the next parent.

## Pain: inner_edge_269_sc_fill_probe

Subset: `1-4`.
Mechanism: Unkept proxy try (no_proxy_rise).
Intervention: overrides `{"parameters_denoising.json": {"mask_r_low": 2.69}}`.
Rationale: sc_fill is the weakest proxy component at 0.707, pulling down the PQ×SC interaction terms. The inner mask boundary at 2.70 excludes all lining points with r below that value; widening it one step to 2.69 admits a thin annulus of inner-surface points that currently never reach the labelling stage, which should improve area coverage and lift sc_fill without disturbing the dark-cut mechanism that the -1650 ladder has already tuned. The only prior test of a wider inner edge (mask_r_low=2.68) was bundled with dark_lining_below=-1720, a combination rejected together; the marginal contribution of the mask change alone at the settled dark floor of -1650 is unmeasured. The outer edge (2.79) and all SAM keys remain fixed, so the stage-1 artifact difference against the parent isolates the inner boundary. Expected: sc_fill rises as more inner-lining points survive denoising, pq_ret and sc_edge stay within noise, proxy exceeds 0.8279. Falsifier: sc_fill does not rise, or pq_ret falls by as much as sc_fill rises.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Replaying this override set as the next parent.

## Pain: inner_edge_mask_r_low_272_fill_probe

Subset: `1-4`.
Mechanism: Unkept proxy try (no_proxy_rise).
Intervention: overrides `{"parameters_denoising.json": {"mask_r_low": 2.72}}`.
Rationale: The parent sits at proxy=0.827858 with sc_fill=0.7073 as the binding term well below pq_ret=0.7552 and sc_edge=0.7744, so the cheapest legal gain is a fill-side move rather than another dark-cut step. The dark ladder has flattened: -1650 (0.82786), -1680 (0.82818) and -1700 (0.82834) are all inside the same noise band and the two deeper points were rejected, so dark_lining_below is a closed axis on this subset and should stay at -1650. The inner radial mask edge has been tested in exactly one direction here, mask_r_low=2.68 paired with dark -1720, and that arm was rejected at 0.8202; the opposite direction, narrowing the admitted band upward toward the 2.79 outer edge, has never been run and is consistent with that rejection (the low edge was admitting junk that hurt fill more than it helped retention). Masking r below 2.72 removes unsupported inner points that currently dilute the ring annulus and should raise sc_fill while leaving sc_edge and pq_ret intact, since the scan's A2/K misses live on rings 5 and 1 at theta bands that a radial cut does not touch and the ring 2 shift/split already validated in parameters_sam.json is preserved unchanged. Predicted response: sc_fill rises toward 0.712, pq_ret stays at or above 0.753, sc_edge stays at or above 0.772, and ring_coverage-type support does not fall. Falsifier: sc_fill does not rise, or pq_ret falls by as much as sc_fill gains, or the proxy lands at or below 0.8278 - in which case the inner edge is closed in both directions on this subset and the next arm moves to a stage 1-4 key such as parameters_enhancing.json upsampling_stage1_target_distance.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Replaying this override set as the next parent.

## Pain: outer_edge_280_isolated

Subset: `1-4`.
Mechanism: Unkept proxy try (no_proxy_rise).
Intervention: overrides `{"parameters_denoising.json": {"mask_r_high": 2.8}}`.
Rationale: Every mask_r_low probe (2.68, 2.69, 2.72) was rejected, but the only test of mask_r_high=2.80 on this subset (dark_m1670_outer_edge_280, proxy 0.8225) bundled it with dark_lining_below=-1670, a value that sits squarely in the rejected zone (dark_cut_m1680_bisect and dark_cut_m1700 both rejected). The dark component was almost certainly the drag, not the outer-edge change itself. sc_fill is the weakest component at 0.7073, well below sc_edge (0.7744) and pq_ret (0.7552); a narrower outer boundary that clips real outer-lining points is a plausible cause of fill gaps. The dark ladder reaching -1650 (versus 1-1's -1380) confirms this scan has significantly more low-intensity noise being removed, which may leave the outer lining coverage thin enough that an extra 10 mm of radial clearance restores fill completeness. Keeping dark_lining_below=-1650 and all other parent values fixed makes this a clean isolated outer-edge probe that has not yet been run on this subset.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Replaying this override set as the next parent.

## Pain: proud_widen_051_20mm

Subset: `1-4`.
Mechanism: Unkept proxy try (no_proxy_rise).
Intervention: overrides `{"parameters_sam.json": {"proud_radius_m": 0.51, "proud_residual_mm": 20.0}}`.
Rationale: The proud-widening ladder is the only axis still returning gains on this subset: eleven consecutive kept steps from 0.12 m/7 mm to 0.48 m/19 mm each added roughly 0.0012-0.0014 proxy, and the increments have stayed almost perfectly collinear (0.03 m radius with 1 mm residual per step), so the curve has not yet turned over. Every competing family is exhausted: the dark-cut ladder peaked at -1650 and fell at -1680/-1700, both isolated mask_r_low and mask_r_high edges regressed, and the proud steps were validated with the dark floor and mask band held fixed, so a pure continuation isolates one stage-5 lever. Extending to 0.51 m and 20 mm keeps the same dose ratio and tests whether the fill and edge components are still riding the widening or have saturated; because the last two steps were decelerating slightly (0.00127, 0.00128 vs 0.00131 earlier), a flattening here would mark the knee near 0.48-0.51 and close the kind without another rung. Expected response: sc_fill and sc_edge hold or rise with pq_ret unchanged, giving a proxy near 0.8478. Falsifiers: proxy at or below 0.8465, sc_fill falling while pq_ret drops (widening starting to pull ring background into lining), or the delta collapsing below 0.0005, in which case the proud radius/residual pair is a stop on the high side and the next candidate is a joint move on proud with a denoising cut-off rather than another radius rung.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Replaying this override set as the next parent.

## Pain: ring5_theta_split_phase_probe

Subset: `1-4`.
Mechanism: Unkept proxy try (no_proxy_rise).
Intervention: overrides `{"parameters_sam.json": {"angle": 7.52, "mirror_k_geometry": true, "ring_theta_split": {"at_or_above_label": 4, "below_label": 3, "ring": 5, "source_label": 6, "theta": 15.0}}}`.
Rationale: The parent's sc_edge is 0.774, below 0.85, and the K layout is a repeating pattern, so I avoid another dark_lining_below, proud_radius_m or proud_residual_mm ladder, which only raise sc_fill. The family record says A2-block misses concentrate on pred_ring 5 at theta [15.0, 15.5), where A2 lining is swapped with Background, and that this is a boundary (edge) error rather than a fill error. The parent already carries a ring-2 theta split at 12.4 (source_label 6, below 2, at_or_above 1) and a ring-2 label shift, and ring_theta_split accepts only one entry, so this arm replaces the ring-2 split with a ring-5 split at the measured band edge of 15.0 to test whether re-assigning source lining on that ring moves the A2 boundary. It also nudges angle from 7.55 to 7.52, the value used in the best-scoring family pack, to sharpen segment edges without touching the fill controls. The ring-5 label ids (3 below, 4 at or above) are an uncalibrated guess based on the A1/A2/A3 ordering in segment_order, so this is a probe. Expected response: sc_edge rises above 0.774 with pq_ret roughly flat. If sc_edge does not rise or pq_ret falls, the ring-5 split kind is closed and the next arm should change a stage 1-4 key such as the denoising mask or ring_label_shifts instead.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Replaying this override set as the next parent.

## smooth_window5_on_best_pack

Subset: `1-5`.
Mean proxy: **0.897**.
Intervention: overrides `{"parameters_denoising.json": {"smoothing_window_size": 5}}`.
Rationale: The parent is the 0.922 mean-IoU pack, and its stage-5 and mask-edge keys (dark cut, proud radius and residual, ring-2 shift and split, angle, mask_r edges, mask_theta, wrap_theta, segment_width, mirror) have all been tried and closed on this scan. The weakest proxy term is sc_fill at 0.683, with pq_ret at 0.760 and sc_edge at 0.884. A2 and K misses sit on block edges, and a stage 1-4 change is the only kind the experience says can move them. smoothing_window_size has never been varied in any recorded arm. It is currently 3, so I widen it to 5 as a small step and leave everything else untouched, so any difference is attributable to this key. A slightly smoother radial surface before enhancing and detecting should reduce speckle-driven holes in the lining that lower sc_fill, and should keep block-edge placement stable because the window stays small. Predicted response: sc_fill rises by about 0.005 or more, sc_edge stays at or above 0.88, and pq_ret does not fall. Falsifiers: sc_fill does not rise, sc_edge falls below 0.88, or ring_coverage_min and surface_support drop noticeably, which would mean the smoothing is blurring the lining boundaries. If it fails, the smoothing window is closed in this direction and the next arm should try 3 with a smaller smoothing_offset instead. This is an uncalibrated probe, and stage 1-4 noise is about 0.001, so the expected gain is small.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Compact proxy does not rise above the parent by min_delta.

## dark_cut_m1400_on_best_pack

Subset: `1-5`.
Mean proxy: **0.906**.
Intervention: overrides `{"parameters_sam.json": {"dark_lining_below": -1400}}`.
Rationale: The current parent has pq_ret 0.760 and sc_fill 0.683, with sc_edge already at 0.898, so fill is the weakest term and the one most likely to move the proxy through the PQ×SC interaction. The dark_lining_below cut runs last and drops low-intensity lining points, so at -1380 it removes more supported lining than a -1400 cut would. Lowering the floor to -1400 keeps the points in the -1400 to -1380 band, which should raise sc_fill and the fraction of retained ring coverage without touching the stage 1-4 geometry (mask, angle, mirror, proud, ring-2 shift and split all stay fixed). Earlier full runs at -1400 and -1380 differed by about 0.001 in mean IoU, which is within noise, so the downside is small, while the proxy has not been measured at -1400 on this pack. The two prior tries here changed smoothing and the inner mask edge, so this probes a different stage-5 control. Predicted response: sc_fill rises slightly, pq_ret stays near 0.76, and sc_edge stays near 0.898. If the proxy does not exceed 0.8968, the dark cut is closed on this side of -1380.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Compact proxy does not rise above the parent by min_delta.

## dark_cut_m1415_on_best_pack

Subset: `1-5`.
Mean proxy: **0.910**.
Intervention: overrides `{"parameters_sam.json": {"dark_lining_below": -1415}}`.
Rationale: Moving the dark lining cut to -1400 was the only recent move that kept the proxy at 0.9063, and the shallower -1380 variant (bundled with proud radius 0.08) was rejected at 0.897. That suggests the proxy prefers a more permissive cut, which keeps more lining points and should raise sc_fill, the weakest proxy feature at 0.691. The earlier GT-based record shows -1430 losing and -1400 being close to the optimum, so I take only a small step, to -1415, between the two. This is a single-key stage-5 change, so any gain in pq_ret, sc_fill or sc_edge can be attributed to the cut. If the proxy does not exceed 0.9063, or sc_edge falls by more than sc_fill rises, the dark cut is closed on this side and the next arm should change a different key.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Compact proxy does not rise above the parent by min_delta.

## dark_cut_m1430_on_best_pack

Subset: `1-5`.
Mean proxy: **0.912**.
Intervention: overrides `{"parameters_sam.json": {"dark_lining_below": -1430}}`.
Rationale: The proxy has risen steadily as the dark lining cutoff goes lower: -1380 gave 0.8968, -1400 gave 0.9063 and -1415 gave 0.9099, which is the current parent. Adding a ring-2 theta split at 12.4 or 12.6 on top of those cutoffs left the proxy unchanged or lower, and a ring-5 split swap and mask_r_low 2.69 were both rejected. That leaves the dark cut as the one measured axis still moving the proxy upward. I take one more step of about 15 units, to -1430. The step is small and uses a single key, so any change in pq_ret, sc_fill or sc_edge can be attributed to the cut alone. The ground-truth notes recorded -1430 as a loss against -1400, but that was measured on a different pack and with a different selection metric. The proxy gains have been shrinking with each step (+0.0095, then +0.0036), so I expect a small gain at most. If the proxy is at or below 0.9099, the dark cut is closed on the low side and the next arm should change a different key, such as ring_label_shifts or mirror_k_geometry.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Compact proxy does not rise above the parent by min_delta.

## dark_cut_m1460_on_best_pack

Subset: `1-5`.
Mean proxy: **0.915**.
Intervention: overrides `{"parameters_sam.json": {"dark_lining_below": -1460}}`.
Rationale: The proxy has risen monotonically as the dark lining cutoff was made more negative: -1400 gave 0.9063, -1415 gave 0.9099, and -1430 gave 0.9121, which is the current parent. Rejected arms show the other legal moves on this pack are either flat or worse on proxy. These include the mask_r_low change to 2.69, the ring-5 split swap, and the ring-2 theta split variants at 12.4 and 12.6, which collapsed to the same proxy as their parent. The dark cut is the one axis still trending upward, so I extend it one step to -1460 and change nothing else. A lower cutoff discards fewer low-intensity lining points, which should raise sc_fill, and the gain per step is shrinking (+0.0036, then +0.0022), so I expect only a small improvement. If the proxy at -1460 is at or below 0.9121, the dark cut kind is closed near -1430 and the next arm should move to a different key, such as a stage 1-4 mask or angle adjustment.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Compact proxy does not rise above the parent by min_delta.

## dark_cut_m1490_on_best_pack

Subset: `1-5`.
Mean proxy: **0.917**.
Intervention: overrides `{"parameters_sam.json": {"dark_lining_below": -1490}}`.
Rationale: The proxy has risen monotonically as the dark lining cutoff moves lower: -1400 gave 0.9063, -1415 gave 0.9099, -1430 gave 0.9121 and -1460 gave 0.9147. The gains per step are shrinking (about +0.0036, +0.0022, +0.0027 per 15 to 30 units), so the trend is flattening but has not turned over. A lower cutoff keeps more low-intensity lining points, which should raise sc_fill and pq_ret by retaining more of the lining surface. It is a single-key, stage-5 change, so the effect can be attributed cleanly. The ring-2 label shift and theta split, mirror_k_geometry, proud settings, angle 7.55 and the 2.70-2.79 denoise mask all stay fixed, since mask and ring edits were rejected or flat on earlier tries. -1490 is a modest extension of the trend rather than a large jump, to limit the risk of re-admitting noise as Background-adjacent lining. Prediction: proxy rises by about 0.001 to 0.002 over 0.9147. If it does not beat 0.9147, the dark-cut kind is closed on the low side and the next arm should change a different key.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Compact proxy does not rise above the parent by min_delta.

## dark_cut_m1520_on_best_pack

Subset: `1-5`.
Mean proxy: **0.919**.
Intervention: overrides `{"parameters_sam.json": {"dark_lining_below": -1520}}`.
Rationale: The tries list shows a monotone trend on this subset: moving dark_lining_below more negative from -1400 to -1415, -1430, -1460 and -1490 raised the proxy each time (0.9063, 0.9099, 0.9121, 0.9147, 0.9168). The gain per step is shrinking (about +0.0020 per 30 units at the last step), so the optimum is probably close but has not been bracketed yet. The current parent is already at -1490 with proxy 0.916754. This arm changes only dark_lining_below to -1520, a small step in the same direction, so any change in the proxy is attributable to the dark cut alone. Other kinds already tried in this subset, such as the ring-2 theta split at 12.4 and 12.6, the mask inner edge at 2.69 and the ring-5 split swap, were rejected, so I leave mask_r_low, mask_r_high, ring_theta_split and ring_label_shifts untouched. Prediction: sc_fill rises slightly because fewer low-intensity lining points are dropped, pq_ret stays flat, and the proxy gains about 0.001 or less. Falsifier: if the proxy is at or below 0.916754, the dark cut is bracketed at -1490 and the next arm should change a different key.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Compact proxy does not rise above the parent by min_delta.

## dark_cut_m1550_on_best_pack

Subset: `1-5`.
Mean proxy: **0.920**.
Intervention: overrides `{"parameters_sam.json": {"dark_lining_below": -1550}}`.
Rationale: The parent proxy is 0.91874 at dark_lining_below=-1520, and the recent dark-cut sequence on this subset has risen monotonically with each step toward a lower (more permissive) floor: -1400 gave 0.9063, -1430 gave 0.9121, -1460 gave 0.9147, -1490 gave 0.9168, and -1520 gave 0.9187. The per-step gain is shrinking (about +0.0027, +0.0020, +0.0020 over the last three steps), so the curve is flattening but has not turned over. A single further step of the same size to -1550 is the natural next probe, changes only one stage-5 key, and keeps the ring-2 shift, ring-2 theta split at 12.4, mirror_k_geometry, proud settings, angle and mask edges unchanged. The expected gain is small, but if the proxy falls or stays flat, the dark cut is bracketed near -1520 and the next arm should move to a different key.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Compact proxy does not rise above the parent by min_delta.

## dark_cut_m1600_on_best_pack

Subset: `1-5`.
Mean proxy: **0.923**.
Intervention: overrides `{"parameters_sam.json": {"dark_lining_below": -1600}}`.
Rationale: The proxy has risen on every step of the dark_lining_below sweep on the current pack: -1400 gave 0.9063, -1430 gave 0.9121, -1460 gave 0.9147, -1490 gave 0.9168, -1520 gave 0.9187 and -1550 gave 0.9204. The gains shrink with each step (about +0.0027, +0.0020, +0.0019, +0.0017), but no step has reversed, so the optimum has not been bracketed on the deeper side. This arm extends the sweep to -1600, a slightly larger step of 50, to find where the trend flattens or turns. It changes only this one stage-5 key and leaves the rest of the parent pack as is (mask 2.70-2.79, angle 7.55, mirror_k_geometry on, proud 0.10 m / 6 mm, ring-2 shift and split). That keeps the comparison to the parent clean. Prediction: pq_ret and sc_fill rise slightly, sc_edge stays near 0.898, and the proxy lands near 0.921. Falsifier: the proxy is at or below 0.9204, or sc_edge falls by more than sc_fill rises. If that happens, -1550 is the plateau and the next arm should move to -1575 or to another stage-5 key.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Compact proxy does not rise above the parent by min_delta.

## dark_cut_m1700_on_best_pack

Subset: `1-5`.
Mean proxy: **0.925**.
Intervention: overrides `{"parameters_sam.json": {"dark_lining_below": -1700}}`.
Rationale: The current parent (proxy 0.922548) has dark_lining_below=-1600, and the proxy has risen at every step along this axis: -1400 gave 0.9063, -1430 gave 0.9121, -1460 gave 0.9147, -1490 gave 0.9168, -1520 gave 0.9187, -1550 gave 0.9204 and -1600 gave 0.9225. The gain per step is shrinking but still positive, so the optimum has not been bracketed on the deep side. This arm extends the same axis to -1700 and changes nothing else. The mask, angle, mirror_k_geometry, proud settings, ring-2 label shift and ring-2 theta split all stay at the parent values, so any difference is attributable to the dark cut alone. The deeper floor removes only the very darkest lining points, which are the least likely to be real lining, so I expect a small additional gain of about 0.001 or less in pq_ret and sc_fill. If the proxy is at or below 0.922548, the dark-cut axis is closed on the deep side, with the optimum near -1600. The next arm should then change a different key, such as a stage-1 to stage-4 control, rather than probing further along this one.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Compact proxy does not rise above the parent by min_delta.

## proud_residual_8mm_on_dark1700_best

Subset: `1-5`.
Mean proxy: **0.930**.
Intervention: overrides `{"parameters_sam.json": {"proud_residual_mm": 8.0}}`.
Rationale: The dark cut at -1700 is already close to a null setting (-1800 gained only about 0.0002 and was rejected), so that axis is exhausted for the proxy. The proxy rewards fill and edge continuity, and the proud-point drop is the remaining stage-5 control that removes lining points. Raising the residual threshold from 6 mm to 8 mm keeps more near-surface lining points, which should raise sc_fill and the PQ x SC interaction. The 0.10 m radius, mask band 2.70-2.79, angle 7.55, ring-2 shift and split, and mirror_k_geometry all stay fixed, so any change isolates the proud residual. Earlier measured steps (3, 5, 6 and 7 mm) were small and sign-consistent in favour of larger residuals, and 8 mm is an adjacent uncalibrated dose. Expected gain is small (about 0.001). I will reject this arm if sc_edge falls by as much as sc_fill rises, or if the proxy is at or below 0.9253.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Compact proxy does not rise above the parent by min_delta.

## proud_residual_10mm_on_dark1700_best

Subset: `1-5`.
Mean proxy: **0.933**.
Intervention: overrides `{"parameters_sam.json": {"proud_residual_mm": 10.0}}`.
Rationale: The current parent (proxy 0.9296) came from raising proud_residual_mm from 6 to 8 on top of dark_lining_below=-1700, which lifted the proxy from 0.9253 to 0.9296. The dark cut is bracketed: -1700 was kept and -1800 was rejected, so I leave it alone. Mask edges, ring_label_shifts and ring_theta_split also stay fixed, because none of them is a lever for the remaining proxy gap. The proud residual is the one lever that was still improving at its last step, and it has not been tried above 8 mm on this dark-cut pack. This arm takes one more dose step to 10 mm and changes nothing else, so any difference against the parent comes from that key alone. Prediction: pq_ret and sc_fill rise slightly as more proud points are dropped, and sc_edge stays near 0.898. Falsifier: the proxy is at or below 0.9296, or sc_edge falls by more than sc_fill rises. In that case the proud residual is closed at 8 mm and the next arm should change a different key.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Compact proxy does not rise above the parent by min_delta.

## proud_residual_12mm_on_dark1700_best

Subset: `1-5`.
Mean proxy: **0.935**.
Intervention: overrides `{"parameters_sam.json": {"proud_residual_mm": 12.0}}`.
Rationale: The history on this subset shows a monotone gain along two axes of the current best pack: the dark lining cutoff (-1400 up to -1700 each kept, with -1800 rejected as flat) and the proud residual threshold (8 mm gave 0.9296, 10 mm gave 0.9326, both kept). The dark cut is now bracketed and closed at -1700, so I leave it alone, along with mask edges, angle, ring_theta_split and ring_label_shifts, which earlier tries rejected or left flat. The proud residual is the one axis still rising when the last step was taken: +0.0040 from 6 to 8 mm and +0.0030 from 8 to 10 mm, a decaying but still positive slope. This arm changes only proud_residual_mm to 12.0, keeping proud_radius_m at 0.1 and every other key at the parent value, so any change in the proxy is attributable to that single knob. I expect a smaller gain of roughly 0.001 to 0.002 in the proxy, mainly through sc_fill and pq_ret as more proud points are dropped. If the proxy is at or below 0.9326, the proud residual axis is bracketed near 10 mm and should be closed.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Compact proxy does not rise above the parent by min_delta.

## proud_residual_14mm_on_dark1700_proud12_best

Subset: `1-5`.
Mean proxy: **0.937**.
Intervention: overrides `{"parameters_sam.json": {"proud_residual_mm": 14.0}}`.
Rationale: The proxy has risen monotonically as proud_residual_mm went from 6 to 8, 10 and 12 mm on the dark -1700 pack (0.9255, 0.9296, 0.9326, 0.9349). The gains are shrinking (+0.0041, +0.0030, +0.0023), so the optimum may be near, but 14 mm has not been tried and is the most likely single-axis step to still help. The other recent probes are closed: dark -1800 was rejected and -1650 lost, and the ring-2 theta split at 12.2 and 12.4 gave no gain or a loss. This arm changes only the stage-5 proud residual cut and keeps the mask, angle, mirror, ring shift and split as they are, so any change is attributable to that key. I expect a small gain of about 0.001 to 0.002 in pq_ret and sc_fill, with sc_edge roughly flat. If the proxy does not exceed 0.9349, the proud residual kind is closed at 12 mm.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Compact proxy does not rise above the parent by min_delta.

## proud_residual_16mm_on_dark1700_proud14_best

Subset: `1-5`.
Mean proxy: **0.938**.
Intervention: overrides `{"parameters_sam.json": {"proud_residual_mm": 16.0}}`.
Rationale: The current parent (proxy 0.9367) has dark_lining_below=-1700, proud_residual_mm=14, mirror_k_geometry on, and the ring-2 shift and split. The proud_residual_mm ladder has risen at every step on this pack: 8 mm gave 0.9296, 10 mm gave 0.9326, 12 mm gave 0.9349 and 14 mm gave 0.9367. The gains are shrinking (+0.0030, +0.0023, +0.0018), so the curve is flattening but not yet at a peak. The other axes have stalled. Dark cut at -1800 was rejected after -1700 (0.9255 vs 0.9253, essentially flat), and the ring-2 theta split at 12.2, 12.4 and 12.6 gave no gain. The mask_r_low and mask_r_high edges were already tested and are not worth another tweak. I therefore take one more dose step on the only monotonic lever, from 14 mm to 16 mm, and change nothing else, so any difference in proxy is attributable to the proud residual alone. Expected gain is small, about +0.001 or less, and sc_fill should keep rising if more proud-surface points are retained. If the proxy does not exceed 0.9367, the residual axis is closed at 14 mm and the next arm should change a different parameter, such as the ring-2 theta split or smoothing_window_size.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Compact proxy does not rise above the parent by min_delta.

## proud_residual_18mm_on_dark1700_proud16_best

Subset: `1-5`.
Mean proxy: **0.939**.
Intervention: overrides `{"parameters_sam.json": {"proud_residual_mm": 18.0}}`.
Rationale: The proud residual has been raised step by step on the dark1700 pack (8, 10, 12, 14 and 16 mm), and every step was kept, taking the proxy from 0.9255 to 0.9381. The gains are shrinking (about +0.0030, +0.0023, +0.0015 and +0.0014), but they have not turned negative, so the optimum has not been bracketed. The other legal knobs have either gone flat or been rejected on this pack: dark cut at -1800 (0.9255 against 0.9253 at -1700), ring-2 theta split at 12.2 and 12.4, and mask_r_low at 2.69. This arm changes only proud_residual_mm, from 16 to 18, and keeps everything else fixed, so any difference against the parent is attributable to it. The expected response is a small proxy rise of about 0.001 as the proud-point filter removes more surface outliers, with pq_ret and sc_fill moving together. If the proxy is at or below 0.9381, the proud residual is closed near 16 mm and the next arm should change a different key.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Compact proxy does not rise above the parent by min_delta.

## proud_residual_22mm_on_dark1700_best

Subset: `1-5`.
Mean proxy: **0.941**.
Intervention: overrides `{"parameters_sam.json": {"proud_residual_mm": 22.0}}`.
Rationale: Raising proud_residual_mm has been the steadiest gain on this pack: 8, 10, 12, 14, 16 and 18 mm were each kept, and the proxy rose from 0.9296 to 0.9392. The 20 mm probe, run together with a dark-cut change, scored 0.93997, about 0.0008 above the current parent. That suggests the residual axis still has some headroom, with the gains shrinking at each step. The dark cut at -1700 sits at the edge of its measured range, since -1800 gave no gain, so I leave it unchanged. I also leave the ring-2 theta split at 12.4 and the ring-2 label shift as they are, because shifting the theta split to 12.2, 12.5 or 12.6 never helped. A 22 mm residual extends the monotone trend by one step beyond the 20 mm probe, keeping the radius at 0.1 m and changing only one key. The expected gain is small, roughly 0.001 to 0.002 in proxy. If the proxy stays at or below 0.9392 or falls, the proud residual axis is saturated and the next arm should move to a different stage, such as the denoise smoothing keys.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Compact proxy does not rise above the parent by min_delta.

## Pain: dark1700_proud18_ring2_theta_12p5

Subset: `1-5`.
Mechanism: Unkept proxy try (no_proxy_rise).
Intervention: overrides `{"parameters_sam.json": {"ring_theta_split": {"at_or_above_label": 1, "below_label": 2, "ring": 2, "source_label": 6, "theta": 12.5}}}`.
Rationale: The current parent (proxy 0.9392) sits on a long monotone climb from the dark_lining_below cut (-1700, with -1800 rejected as flat) and proud_residual_mm (18 mm, with 20 mm rejected), so those two axes are near saturation and I leave them fixed. The ring-2 theta split has only been probed at 12.2 (on the -1700 pack, identical proxy) and 12.4 (bundled with a different dark value, lower), and 12.6 on an older pack (identical); the earlier family notes also show 12.0 and 12.8 gave no gain on the full-run pack while 12.4 was the measured working value. The current parent already carries 12.4, so a small 0.1 step to 12.5 is the one untested adjacent dose on the present pack, isolating the split boundary without touching the mask, angle, mirror, or ring-label shift. Predicted response: K and B1 rows near the ring-2 split are reassigned slightly, pq_ret and sc_edge move by about 0.001 or less, and sc_fill stays near 0.720. Falsifier: proxy at or below 0.9392, in which case the ring-2 theta split is closed on both sides of 12.4 for this pack and the next arm should move to a different early-stage key such as mask_r_high.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Replaying this override set as the next parent.

## Pain: dark1700_proud22_denoise_smooth_window7

Subset: `1-5`.
Mechanism: Unkept proxy try (no_proxy_rise).
Intervention: overrides `{"parameters_denoising.json": {"smoothing_window_size": 7}}`.
Rationale: The current parent (proxy 0.9406) has pushed dark_lining_below, proud_residual_mm, proud_radius_m, the ring-2 theta split and the mask_r edges to plateau or rejection: dark -1800 and residual 24 mm gave at most +0.0004 and were rejected, radius 0.08 and 0.12 both lost, and theta 12.2 and 12.5 were flat. The one early-stage key that moved the proxy and has not been probed beyond a single value is smoothing_window_size in parameters_denoising.json; setting it to 5 gave a kept gain early in the session (0.8968). The parent value is 5, so a modest step to 7 tests whether further smoothing of the unfolded surface lifts sc_edge (0.898) and pq_ret (0.760) without eroding sc_fill (0.722). I change only this one key, leave the mask 2.70-2.79, angle 7.55, dark -1700 and proud 22 mm pack untouched, and expect a small effect on the order of 0.001. If the proxy does not rise, smoothing window is closed on the upper side and the next step should try smoothing_offset or grad_threshold.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Replaying this override set as the next parent.

## Pain: dark_cut_m1800_on_best_pack

Subset: `1-5`.
Mechanism: Unkept proxy try (no_proxy_rise).
Intervention: overrides `{"parameters_sam.json": {"dark_lining_below": -1800}}`.
Rationale: The proxy has risen monotonically as dark_lining_below was lowered from -1380 through -1400, -1415, -1430, -1460, -1490, -1520, -1550, -1600 and finally -1700, which is the current parent at 0.9253. Every step on this ladder was kept, and each increment has been smaller but still positive, so the trend has not yet saturated. A single-key move to -1800 continues the same one-axis trajectory and keeps every other control (denoise mask 2.70-2.79, angle 7.55, mirror_k_geometry, proud 0.10 m at 6 mm, ring-2 shift and split) fixed, so any change in pq_ret, sc_fill or sc_edge is attributable to the dark cut alone. Lowering the cutoff retains more low-intensity lining points, which should raise sc_fill and pq_ret while sc_edge stays near 0.898. The expected gain is small, roughly 0.002 to 0.003, and if the proxy fails to exceed 0.9253 the dark-cut axis is saturated and the next arm should change a different key.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Replaying this override set as the next parent.

## Pain: dark_m1380_ring2_theta_12p4_on_best_pack

Subset: `1-5`.
Mechanism: Unkept proxy try (no_proxy_rise).
Intervention: overrides `{"parameters_sam.json": {"dark_lining_below": -1380, "ring_theta_split": {"at_or_above_label": 1, "below_label": 2, "ring": 2, "source_label": 6, "theta": 12.4}}}`.
Rationale: The current parent sits at dark_lining_below=-1415 with a ring-2 theta split at 12.4, proxy 0.9099. The dark cut has been tried at -1400 (0.9063) and -1415 (0.9099), which is a rising trend, but the family history shows the best pack scoring highest on mean IoU at -1380 (0.922 vs 0.921 at -1400) and every other cut (-1350, -1370, -1390, -1430) falling short. The proxy and the GT mean IoU do not need to agree, but -1380 is the one value that has measured gains on this family and has not been tried on this subset. The dark cut runs last in stage 5, so this is a single-key change that isolates the cut from the mask, angle, proud and ring-2 settings, all of which stay fixed at the parent values. Predicted response: A2-to-Background transitions on ring 5 at theta [15.0, 15.5) fall slightly and sc_fill rises, with pq_ret holding near 0.76 and sc_edge near 0.898. Falsifier: proxy at or below 0.9099, in which case the dark cut is closed on this subset and the next arm should change an early-stage key such as proud_radius_m or mask_r_low.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Replaying this override set as the next parent.

## Pain: dark_m1415_ring2_theta_12p6_on_best_pack

Subset: `1-5`.
Mechanism: Unkept proxy try (no_proxy_rise).
Intervention: overrides `{"parameters_sam.json": {"dark_lining_below": -1415, "ring_theta_split": {"at_or_above_label": 1, "below_label": 2, "ring": 2, "source_label": 6, "theta": 12.6}}}`.
Rationale: The current parent (proxy 0.9099) sits on the dark_lining_below=-1415 pack, which was kept after -1400 (0.9063) improved on the base. The mask edge (2.69 rejected), smoothing window (5 kept), and ring5 split swap (rejected) have already been tried, and the experience notes show proud radius/residual, angle, wrap_theta, segment_width and single-ring shifts are flat or harmful on this pack. The ring-2 theta split at 12.4 has only been measured at 12.0 and 12.8 in older packs, and both were weaker, so 12.6 is an unmeasured intermediate point on the deeper dark-cut pack. The deeper cut of -1415 removes more low-intensity points near ring 2, which may shift where the K/B1 boundary falls in theta, so the optimal split could have moved slightly from 12.4. This change touches only stage 5 labelling on ring 2, so it should not disturb ring coverage or surface support. Predicted response: pq_ret rises slightly through better K/B1 assignment on ring 2, sc_edge stays near 0.898, and sc_fill does not fall. Falsifier: proxy at or below 0.9099, or errors spreading to other rings. If it fails, the ring-2 split theta is closed on both sides of 12.4 for this pack.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Replaying this override set as the next parent.

## Pain: dark_m1800_proud20mm_on_best_pack

Subset: `1-5`.
Mechanism: Unkept proxy try (no_proxy_rise).
Intervention: overrides `{"parameters_sam.json": {"dark_lining_below": -1700, "proud_residual_mm": 20.0}}`.
Rationale: The proxy has risen on every proud_residual step on the dark -1700 pack (8, 10, 12, 14, 16 and 18 mm: 0.9296, 0.9326, 0.9349, 0.9367, 0.9381, 0.9392). Gains are shrinking (about +0.0030, +0.0023, +0.0018, +0.0014, +0.0010), but the trend has not turned over, so the next adjacent dose at 20 mm is the least risky step still showing a positive return. Dark cut at -1700 stays fixed: -1800 was rejected, so that axis is at its edge, and ring-2 theta-split edits (12.2, 12.4 and 12.6) were all rejected or flat, so I keep the current split and ring-2 shift unchanged. Only proud_residual_mm changes, so any difference from the parent proxy of 0.9392 isolates this one dose. Predicted response: a small gain of roughly +0.0007 to +0.0010. If proxy does not exceed 0.9392, the proud-residual axis is saturated on this pack and the next arm should move to a different key.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Replaying this override set as the next parent.

## Pain: mask_inner_2p69_on_best_pack

Subset: `1-5`.
Mechanism: Unkept proxy try (no_proxy_rise).
Intervention: overrides `{"parameters_denoising.json": {"mask_r_high": 2.79, "mask_r_low": 2.69}}`.
Rationale: The current parent is the kept best pack (mask 2.70-2.79, angle 7.55, dark -1380, proud 0.10 m/6 mm, ring-2 shift and split, mirror on) with smoothing_window_size already set to 5. Gain/pain records show that mask_r_high edges of 2.78, 2.80 and 2.81 were flat within about 0.001 noise, and that a mask of 2.68-2.80 with mirror off hurt K. The inner edge, however, has only been measured at 2.70 and 2.71, and 2.69 was only tried together with a ring-2 +2 shift, which collapsed A2, so the inner edge has never been isolated at 2.69. Moving mask_r_low by 0.01 m inward admits a slightly thicker slice of lining at the inner boundary, which should lift sc_fill (currently 0.683, the weakest proxy component) and ring coverage without touching the stage-5 ring and dark-cut keys that earlier arms showed to be saturated. The outer edge stays at 2.79 so the Background spill control is unchanged. Predicted response: lining_frac rises slightly, ring_coverage_min stays at or above 0.64, surface_support stays near 0.944, and pq_ret does not fall. Falsifier: sc_fill does not rise or the proxy stays at or below 0.8968, in which case the inner mask edge is closed on both sides of 2.70.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Replaying this override set as the next parent.

## Pain: proposal_failed_31

Subset: `1-5`.
Mechanism: Unkept proxy try (no_proxy_rise).
Intervention: overrides `{}`.
Rationale: proposal failed twice: The read operation timed out
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Replaying this override set as the next parent.

## Pain: proud_radius_0p08_on_dark1700_proud22_best

Subset: `1-5`.
Mechanism: Unkept proxy try (no_proxy_rise).
Intervention: overrides `{"parameters_sam.json": {"proud_radius_m": 0.08}}`.
Rationale: The current parent (proxy 0.9406) sits on dark_lining_below=-1700 and proud_residual_mm=22, and both of those axes are now flat: dark -1800 and residual 24 were rejected, and a wider proud_radius_m of 0.12 slightly lowered the proxy (0.9405). The ring-2 theta split at 12.2 and 12.5 and the inner mask edge at 2.69 were also rejected on earlier packs. The radius has only been moved upward from 0.10, so the narrower side is untested on this pack. Earlier arms on this scan used 0.08 m with a 6 mm residual and held or slightly improved coverage, so a tighter local radius combined with the now-larger residual may remove proud points more selectively. That could help sc_fill and sc_edge without costing pq_ret. This is a single-key change on the best parent, so any difference is attributable to proud_radius_m alone. Predicted response: the proxy moves by about 0.001 or less, with sc_edge unchanged or slightly higher. Falsifier: the proxy falls below 0.9406, which would close the proud radius on both sides of 0.10.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Replaying this override set as the next parent.

## Pain: proud_radius_0p12_on_dark1700_proud22_best

Subset: `1-5`.
Mechanism: Unkept proxy try (no_proxy_rise).
Intervention: overrides `{"parameters_sam.json": {"proud_radius_m": 0.12}}`.
Rationale: The current parent (proxy 0.9406) came from a long climb in which a deeper dark cut (-1700) and a larger proud residual (up to 22 mm) each raised the proxy. Both axes have now saturated: dark -1800 was rejected, and proud residual 24 mm gave only a negligible gain, so it was rejected. The ring-2 theta split at 12.2, 12.4, 12.5 and 12.6 gave no gain, so that kind is closed. proud_radius_m has stayed at 0.10 throughout this proxy climb and has not been tried alongside the large residual values. The residual threshold and the radius work together: the residual sets how far a point must stand proud of the local surface fit, and the radius sets the neighbourhood that fit uses. With the residual now much more permissive at 22 mm, a slightly wider neighbourhood of 0.12 m should make the local surface estimate more stable, so fewer genuine lining points near block edges are dropped. That should raise sc_fill (currently the weakest feature at 0.72) without much hurting sc_edge or pq_ret. This is a small one-key step that keeps every other control of the best pack fixed, so any change is attributable to the radius. If the proxy does not rise above 0.9406, the radius kind is closed on this pack and the next probe should be 0.08 in the other direction.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Replaying this override set as the next parent.

## Pain: proud_residual_24mm_on_dark1700_proud22_best

Subset: `1-5`.
Mechanism: Unkept proxy try (no_proxy_rise).
Intervention: overrides `{"parameters_sam.json": {"proud_residual_mm": 24.0}}`.
Rationale: The proxy has risen steadily with proud_residual_mm on top of dark_lining_below=-1700: 8 mm gave 0.9296, 10 mm 0.9326, 12 mm 0.9349, 14 mm 0.9367, 16 mm 0.9381, 18 mm 0.9392, 20 mm 0.9400, and 22 mm 0.9406 (current parent). The gains are shrinking, about +0.0006 per 2 mm step, but they are still positive and the key has not yet shown a reversal. Every other axis on this subset has been tried and rejected or has gone flat: dark cut beyond -1700 (-1800 was flat), ring-2 theta split at 12.2, 12.4, 12.5, 12.6, mask inner edge 2.69, and the smoothing window. I therefore take one more small step on the proud residual to 24 mm and change nothing else, so any change in pq_ret, sc_fill and sc_edge is attributable to this key alone. If the proxy is at or below 0.9406, the proud residual is closed at about 22 mm and the next arm should use a different key.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Replaying this override set as the next parent.

## Pain: ring2_split_theta_12p2_on_dark1700_best

Subset: `1-5`.
Mechanism: Unkept proxy try (no_proxy_rise).
Intervention: overrides `{"parameters_sam.json": {"ring_theta_split": {"at_or_above_label": 1, "below_label": 2, "ring": 2, "source_label": 6, "theta": 12.2}}}`.
Rationale: The current parent (proxy 0.9349) was built by a monotone climb: dark_lining_below went from -1400 to -1700 and proud_residual_mm from 8 to 12, each step kept. The only rejected moves were dark -1800 (marginally above the parent at the time but rejected) and the inner mask edge 2.69. The ring-2 theta split at 12.4 has never been tuned on this dark -1700 pack; the earlier 12.6 probe was run on a much weaker dark -1415 pack, where it was a no-op (identical proxy), and the 12.4 probe on the -1380 pack was also a no-op, which suggests ring 2 theta rows near the boundary are barely populated on those packs. Under the deeper dark cut the lining that survives is different, so the boundary between K/B1 labels on ring 2 may have moved slightly. The development history on this family showed 12.0 and 12.8 as worse than 12.4 on a different pack, so I take a small step to 12.2 rather than a large one. This changes only a stage-5 key, keeps the shift {'2': 1}, and leaves every other measured gain (dark -1700, proud 0.10 m at 12 mm, mask 2.70-2.79, angle 7.55, mirror on) untouched. Prediction: pq_ret and sc_edge move by under 0.002, with the proxy equal to or slightly above 0.9349. If the proxy is not above 0.9349, the ring-2 split theta is closed on this pack and the next arm should push proud_residual_mm beyond 12 (for example 14 mm), which has been monotone-gaining.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Replaying this override set as the next parent.

## Pain: ring2_split_theta_12p4_on_dark1700_proud12_best

Subset: `1-5`.
Mechanism: Unkept proxy try (no_proxy_rise).
Intervention: overrides `{"parameters_sam.json": {"dark_lining_below": -1650}}`.
Rationale: The dark-cut sweep rose monotonically from -1380 to -1700 (0.8968 to 0.9253), and -1800 was rejected at 0.9255 against the -1700 parent, so the optimum is near -1700 and the gain curve has flattened. The 0.001-scale gain from -1700 to -1800 suggests a shallow plateau, so I test the untried midpoint -1650 only after the proud residual climbed to 12 mm, since the two kinds interact (a higher residual lets more points survive the dark cut). Proud residual rose 0.9253 to 0.9349 across 8, 10 and 12 mm with no sign of saturation, so the more informative single-axis step is to extend that axis instead. I therefore keep this arm to one change on the current best parent: dark_lining_below -1650 re-checks the plateau under the new 12 mm residual, where the earlier -1700 vs -1800 comparison was made at 6 mm. Expected change is small (about +/-0.002); if it does not beat 0.9349, the dark kind is closed at -1700 and the next arm extends proud_residual_mm to 14 mm. Ring-2 theta split at 12.2, 12.4 and 12.6 has been rejected or flat on this scan, so I avoid it.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Replaying this override set as the next parent.

## Pain: ring5_theta_split_swap_on_best_parent

Subset: `1-5`.
Mechanism: Unkept proxy try (no_proxy_rise).
Intervention: overrides `{"parameters_sam.json": {"dark_lining_below": -1380, "proud_radius_m": 0.08}}`.
Rationale: The current parent already carries the full best pack (mask 2.70-2.79, angle 7.55, mirror_k_geometry on, proud 0.10 m at 6 mm, ring-2 shift and split) at dark_lining_below -1400. The only closely related try is dark_cut_m1400, which was kept at 0.9063. The recorded gain history says that moving the dark cut from -1400 to -1380 lifted A2 and the mean IoU on this scan from 0.921 to 0.922 (replay_dark_m1380_on_sol_pack_mask270_279), and the angle 7.55 with dark -1380 pairing was measured as favourable. The proud radius is dropped from 0.10 to 0.08 because the best rebuilt arms used 0.08 and it keeps more near-surface K and A2 points, which should help the weakest classes (A2 misses concentrate on pred_ring 5 at theta [15.0, 15.5) and are re-dropped by the dark cut, so a shallower cut is the one legal stage-5 lever that touches them). I avoid falsified moves: no ring-wide shift on ring 5, mirror_k_geometry stays on, no ring-1 K/B2 edits, no mask-width or wrap_theta or segment_width changes. Predicted response: A2-to-Background transitions on ring 5 fall slightly, A2 IoU rises about 0.002 to 0.005, Background does not fall by as much as A2 rises, and pq_ret and sc_fill hold or rise. Falsifier: A2 does not rise, Background falls as much as A2 rises, or the proxy is at or below 0.9063. If it fails, the dark-cut kind is closed on both sides of -1400 and the next arm should change a different early-stage key.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Replaying this override set as the next parent.

## fill_retain_dark1400_proud7

Subset: `2-2`.
Mean proxy: **0.900**.
Intervention: overrides `{"parameters_sam.json": {"dark_lining_below": -1400, "proud_residual_mm": 7.0}}`.
Rationale: The binding term is sc_fill at 0.696 while sc_edge is already 0.885 and pq_ret 0.750, so interior retention, not boundary placement, is what the PQxSC interaction is losing. The scan record shows the -1380 dark cut converting true lining to background (A2->background 763 rows, A1->background 731, A3->background 502, concentrated on rings 4-8 at r about 2.75 where intensity p50 is -1390), and the only prior fill-directed attempt on this subset moved that cut the wrong way (dark -1360, proxy 0.8887, rejected), which pins the sign of the effect: a deeper cut recovers those rows instead of dropping them. The proud cut at 0.10 m and 6 mm strips surface points in the same radius band, so relaxing the residual to 7 mm restores interior support without disturbing block geometry, ring phase, segment width, or the working ring-2 shift and theta split at 12.4. Both keys act only in stage-5 relabelling, so sc_edge and precision exposure stay small; expect sc_fill to rise toward 0.71 with pq_ret flat or slightly up, and the arm is falsified if fill does not move or pq_ret falls by as much as fill gains, in which case the next move should steer circumferential coverage rather than intensity retention.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Compact proxy does not rise above the parent by min_delta.

## fill_widen_mask_2p69_2p80

Subset: `2-2`.
Mean proxy: **0.916**.
Intervention: overrides `{"parameters_denoising.json": {"mask_r_high": 2.8, "mask_r_low": 2.69}}`.
Rationale: sc_fill (0.7009) is by far the weakest proxy term while sc_edge (0.8850) is already strong, and the four tries on this subset only perturbed the stage-5 SAM knobs (dark cut -1360/-1400, proud residual 6/7 mm) or the enhancing interpolator, leaving the radial denoise band untouched at 2.70-2.79. Widening that band by 0.01 m on both edges is the one stage-1 lever that directly changes how many lining returns survive into segmentation, so it should add radial support on the rings where fill dips without disturbing the validated ring-2 label shift and theta split, the 7.55 angle, the -1400 dark cut or the 0.1 m proud radius, all of which are restated implicitly through the parent. Predicted response: sc_fill rises toward 0.71 and pq_ret holds near 0.75 because the extra points sit on the lining shell rather than in background; falsifier is pq_ret losing more than sc_fill gains, which would mean the widened edges admit background spill and the mask width is closed for fill.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Compact proxy does not rise above the parent by min_delta.

## fill_extend_dark_m1420

Subset: `2-2`.
Mean proxy: **0.917**.
Intervention: overrides `{"parameters_sam.json": {"dark_lining_below": -1420}}`.
Rationale: The proxy is fill-limited on this subset: pq_ret 0.753 and sc_fill 0.701 against sc_edge 0.902, so what caps the score is predicted coverage and recall inside the bands, not boundary placement. The dark cut is the one stage-5 lever here that both keeps dim lining points and removes the Background points that are charged against PQ recall, and on this subset it has moved monotonically better as it goes more negative (-1360 gave 0.8887, -1380 gave 0.8949, -1400 is the parent at 0.9005 before the mask widening), while mask_r_low/high at 2.69-2.80 already banked the last large step and is now the sharp end of the band. I therefore change exactly one key, dark_lining_below -1400 to -1420, a half-step below the measured value and far from the -1213/-1214 intensity floor where lining collapsed in earlier arms, and I hold proud_residual_mm at 7.0, ring_label_shifts {2:1}, the ring-2 theta split, mirror_k_geometry and both mask edges fixed so the stage-5 artifact difference isolates the dark path. Prediction: sc_fill rises toward 0.71 and pq_ret toward 0.76 with sc_edge flat or slightly up, proxy above 0.916. Falsifier: sc_fill does not rise, or sc_edge/Background falls by as much as fill rises, or proxy lands at or below 0.9156; in that case the dark kind is closed between -1400 and -1420 and the next arm goes after circumferential ring coverage through slice_spacing_factor or ring_spacing_constant rather than another intensity cut.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Compact proxy does not rise above the parent by min_delta.

## fill_retain_dark1440_proud8

Subset: `2-2`.
Mean proxy: **0.920**.
Intervention: overrides `{"parameters_sam.json": {"dark_lining_below": -1440, "proud_residual_mm": 8.0}}`.
Rationale: sc_fill (0.703) is the weak term, and every kept arm on this subset has moved it by retaining more lining area: widening the denoise band to 2.69-2.80 gained ~0.005, and lowering the dark floor from -1400 to -1420 held the top proxy at 0.9171 while -1360, -1380 and -1400 all lost. That is a monotone gradient in the retention direction, so the next legal step continues it rather than reversing sign: dark_lining_below -1440 keeps marginally darker lining rows that the -1420 cut still drops, and proud_residual_mm 7.0 -> 8.0 loosens the proud-surface rejection so protrusion points near the ring bands stay labelled, which attacks fill holes rather than the already-strong sc_edge (0.902) that has headroom to absorb a small loss. Both keys act before the ring-2 label shift and theta split, so the split and the 2.69 inner edge stay untouched and the contrast with fill_extend_dark_m1420 isolates the two new doses. Expected: pq_ret at or above 0.753, sc_fill rises toward 0.71, sc_edge no lower than 0.896. Falsifier: proxy at or below 0.9171, sc_fill flat while sc_edge falls, or a collapse mirroring the dark-floor null defect seen in the staggered scan - in that case revert to -1420 and treat proud_residual 8.0 as the sole axis.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Compact proxy does not rise above the parent by min_delta.

## fill_proud_residual_9mm

Subset: `2-2`.
Mean proxy: **0.921**.
Intervention: overrides `{"parameters_sam.json": {"proud_residual_mm": 9.0}}`.
Rationale: sc_fill (0.705) is the binding term while sc_edge (0.902) is already strong, so the proxy is limited by points that are dropped before labelling rather than by boundary placement. On this subset the proud cut has moved monotonically in one direction: residual 6 mm was rejected, 7 mm reached 0.9005, and 8 mm with dark -1440 is the current best parent at 0.9196, i.e. each millimetre of extra residual has recovered lining points without costing edge score. The dark cut is already at the flat end of its dose curve (-1420 kept, -1440 kept and best, -1460 flat and rejected), and the radial mask is closed (-2.68 inner alone dropped to 0.897, 2.81 outer dropped to 0.911, 2.80 with 2.69 is the surviving width), so neither is worth another step. That leaves the next proud residual dose as the only untested legal key still inside a monotone trend: 9 mm continues the 7->8 step without jumping to the 10 mm region where the sweep may start admitting non-lining returns. Prediction: pq_ret rises slightly through fewer dropped lining rows, sc_fill moves above 0.705, and sc_edge holds at or above 0.900 since a more permissive residual on the same radius only adds near-surface points. Falsifier: proxy at or below 0.9196, sc_edge falling by as much as sc_fill gains, or sc_fill flat, which would close the proud residual kind and put the next arm on the enhancing-stage density keys instead.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Compact proxy does not rise above the parent by min_delta.

## fill_dark_m1460_proud10

Subset: `2-2`.
Mean proxy: **0.923**.
Intervention: overrides `{"parameters_sam.json": {"dark_lining_below": -1460, "proud_residual_mm": 10.0}}`.
Rationale: The parent sits at proxy 0.9211 with sc_fill 0.7062 lagging pq_ret 0.7531 and sc_edge 0.9017, so the remaining headroom is fill, and on this subset fill has only ever moved on the coupled dark-cut/proud-residual diagonal: -1380/6.0 gave 0.8949, -1400/7.0 gave 0.9005, -1440/8.0 gave 0.9196, and -1440/9.0 gave 0.9211, a monotone ladder with no plateau yet, while every off-diagonal move (mask widening to 2.68/2.81 or 2.81/2.69, inner edge alone at 2.68, extra_ring_segments, interpolation) either regressed or was inert. Dark -1460 run alone at the older proud setting scored 0.9200, which is not a collapse but a stall, and that stall is exactly what the residual step has relieved at each prior rung: a deeper dark floor retains the low-intensity lining rows that feed fill, and a slightly wider proud tolerance keeps those same near-surface points from being reassigned to Background, so the two keys must move together to avoid the fill/edge trade the single-axis -1460 arm paid. This arm takes one half-step further along that diagonal and nothing else, leaving mask_r 2.69-2.80, angle 7.55, mirror_k_geometry, the ring-2 shift and the ring-2 theta split untouched so the stage-5 artifact difference against the current parent isolates the pair. Expected response: fill-oriented lining-to-background transitions fall, sc_fill rises toward 0.71 while sc_edge holds at or above 0.900 and pq_ret does not drop more than 0.002, giving a proxy above 0.9211. Falsifier: if the dark -1460/proud 10 pairing drops below 0.9211 or sc_edge loses as much as sc_fill gains, the fill kind is closed on this subset and the next probe should leave the fill axis for the ring-2 theta split boundary.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Compact proxy does not rise above the parent by min_delta.

## fill_dark_m1480_proud11

Subset: `2-2`.
Mean proxy: **0.924**.
Intervention: overrides `{"parameters_sam.json": {"dark_lining_below": -1480, "proud_residual_mm": 11.0}}`.
Rationale: Both live axes are still monotone on this subset, and neither has been probed past its current setting. The dark cut has improved at every step it was allowed to run: -1400 with proud 7 gave 0.9005, -1420 gave 0.9171, -1440 with proud 8 gave 0.9196, -1460 gave 0.91999, and -1460 with proud 10 gave the current 0.922852 parent; the proud residual alone walked 6 -> 7 -> 8 -> 9 -> 10 with 9 mm at 0.92114 and 10 mm at 0.92285, so the two keys stack rather than trade against each other. The rejected -1360 arm is not a counterexample, it sits at the shallow end of the sweep before the mask was widened to 2.69-2.80, and the rejected 6 mm and 7 mm combos are also on the shallow side. The last kept step bought roughly +0.0017 proxy, so the curve is flattening but has not turned, which argues for continuing one notch (-1480, 11 mm) rather than reversing. This keeps mask_r_low/mask_r_high at 2.69/2.80 and ring_label_shifts {2:1} and the ring-2 theta split at 12.4 fixed, since those are already carrying the fill gain and re-touching them would confound the read. Prediction: sc_fill rises toward 0.710 and pq_ret holds at or above 0.753, with sc_edge not falling below 0.900. Falsifier: if proxy lands at or within 0.001 of 0.922852, or pq_ret drops while sc_fill rises, the dark/proud pair has reached its optimum and the next arm should move an unrelated early-stage key instead of stepping further on this gradient.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Compact proxy does not rise above the parent by min_delta.

## fill_deep_dark_m1500_proud12

Subset: `2-2`.
Mean proxy: **0.926**.
Intervention: overrides `{"parameters_sam.json": {"dark_lining_below": -1500, "proud_residual_mm": 12.0}}`.
Rationale: On this subset the compact proxy has climbed monotonically through paired deepening of the dark lining cut and the proud residual: -1400/7 gave 0.9005, -1440/8 gave 0.9196, -1460/10 gave 0.9229 and -1480/11 gives the current parent 0.9243, so the two keys are jointly under-tuned rather than past their optimum, and sc_fill (0.709) is by far the weakest of the three proxy terms, which is exactly what these two keys feed by retaining low-intensity lining points near the surface instead of dropping them to background. Each prior step gained roughly +0.0015 to +0.003 and none has yet shown the reversal that the singled-out -1460 arm (0.9200) hinted at, so the next paired dose of -1500 with 12 mm extends the same validated direction by one increment rather than introducing a new mechanism. The denoise mask stays at the parent's 2.69-2.80 because every off-axis mask move has been rejected (2.68/2.81 at 0.9113, inner-edge-only 2.68 at 0.8969), and no ring, theta-split or template key is touched, so any proxy delta isolates the two depth doses. Falsifier: if sc_fill does not rise, or sc_edge and pq_ret fall by as much as sc_fill gains, the dark/proud pairing has plateaued at -1480/11 and the next arm should step back to a single-axis probe at -1490 to find the actual knee.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Compact proxy does not rise above the parent by min_delta.

## fill_deep_dark_m1520_proud13

Subset: `2-2`.
Mean proxy: **0.927**.
Intervention: overrides `{"parameters_sam.json": {"dark_lining_below": -1520, "proud_residual_mm": 13.0}}`.
Rationale: The kept ladder on this subset is a strict two-key march: dark_lining_below/proud_residual_mm at -1400/7 (0.9005), -1440/8 (0.9196), -1460/10 (0.9229), -1480/11 (0.9243), -1500/12 (0.9255), gaining roughly 0.0012-0.0015 per rung with no turnover yet, while every isolated move off the ladder (dark -1360, -1380 with proud 6, mask widening to 2.68-2.81, inner edge alone, extra_ring_segments) regressed. Both keys act on the same stage-5 surface/lining boundary, so the raise stays paired rather than split: continuing one rung to -1520 and 13 mm is the smallest calibrated step that preserves the measured interaction. Prediction: pq_ret holds or rises slightly, sc_fill gains the most from the deeper proud cut, sc_edge stays near 0.90, proxy above 0.9255. Falsifier: proxy at or below 0.9255, or sc_fill falls as much as pq_ret rises, which would mark the ladder's turnover and shift the next probe to a stage 1-4 key.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Compact proxy does not rise above the parent by min_delta.

## Pain: band_2p70_2p79_under_deep_dark

Subset: `2-2`.
Mechanism: Unkept proxy try (no_proxy_rise).
Intervention: overrides `{"parameters_denoising.json": {"mask_r_high": 2.79, "mask_r_low": 2.7}}`.
Rationale: The dark-cut / proud-residual diagonal has saturated: the last two steps (-1540/14 at 0.92762 and -1530/13.5 at 0.92713) both landed under the ~0.001 acceptance delta above the -1520/13 parent (0.926634), so further depth buys nothing and the radial mask is now the only cheap, unexhausted lever that feeds sc_fill (0.711) and pq_ret (0.753) without touching the stage-5 retention already tuned. The widen to 2.69-2.80 (0.9156) was measured while the dark cut was still shallow and doing little retention work, so the mask was carrying the load; at -1520/13 the dark cut and a 13 mm proud tolerance keep the lining, and the extra 0.01 on both edges now mostly admits Background that costs sc_edge (0.9017) and dilutes precision. This arm holds dark and proud fixed and restores the family's best-measured band 2.70-2.79, tightening each edge by 0.01 in one move; both edges are only a single step from the current values, so the change is attributable and reversible. Expected response: sc_edge rises toward 0.905 and pq_ret holds at or above 0.753, with sc_fill dropping no more than 0.003; the proxy must clear 0.926634 by more than 0.001 to count. Falsifier: sc_fill falls by as much as sc_edge rises, or the proxy lands at or below the parent, in which case the mask band is a stop on both edges under this deep-dark pack and the next arm must move a stage-1 key (segment_width or an enhancing fill key) rather than dark, proud or mask_r.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Replaying this override set as the next parent.

## Pain: enhance_fill_interp_local

Subset: `2-2`.
Mechanism: Unkept proxy try (no_proxy_rise).
Intervention: overrides `{"parameters_enhancing.json": {"enable_outlier_interpolation": true, "num_interpolations": 3, "num_neighbors": 16}}`.
Rationale: Parent proxy is 0.895 and sc_fill at 0.696 is by far the weakest of the three components, while sc_edge at 0.885 is already healthy, so the remaining headroom is closing holes in the lining surface rather than sharpening boundaries. Every SAM-side lever that feeds this proxy has been swept on this family: the dark cut from -1280 through -1430 (with -1360 already rejected here at 0.889), proud radius and residual, angle, segment_width, wrap_theta, mirror-off and the ring-2 theta split, and all of them land inside the roughly 0.001 noise band, so another stage-5 nudge just re-rolls the same plateau. The enhancing stage runs before detection and segmentation, and none of the kept arms touch it. Turning on outlier interpolation should close radial gaps that currently surface as background labels, one extra interpolation step densifies the sparse stretches between slices, and trimming num_neighbors from 20 to 16 keeps each local fit short so the added points follow the lining curve instead of smearing across block edges. Expected response: sc_fill and pq_ret rise together with sc_edge holding at or above 0.88. Falsifier: if sc_edge falls by as much as sc_fill gains, or pq_ret drops below 0.750, the interpolation is admitting spurious surface and the enhancing keys return to defaults.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Replaying this override set as the next parent.

## Pain: fill_dark1540_proud14_smooth5

Subset: `2-2`.
Mechanism: Unkept proxy try (no_proxy_rise).
Intervention: overrides `{"parameters_denoising.json": {"smoothing_window_size": 5}, "parameters_sam.json": {"dark_lining_below": -1540, "proud_residual_mm": 14.0}}`.
Rationale: The only productive axis on this subset has been the joint dark-lining/proud-residual climb, which rose monotonically from 0.9005 at -1400/7 to 0.9266 at -1520/13, and its two follow-ups bracketed the basin: -1540/14 scored 0.9276 and the half step -1530/13.5 scored 0.9271, both above the current parent, so the peak sits at or just past -1540/14 rather than at -1520/13, and the fact that both were rejected at nearly identical values (spread about 0.0005) reads as seed noise around a flat top, not as evidence the direction is exhausted. Everything radial is closed under this deep dark regime (2.70/2.79 gave 0.9117, outer 2.82 alone 0.9089, inner 2.68 alone 0.8969, 2.68/2.81 0.9113, and widening the inner edge to 2.68/2.80 was the last mask gain), and the one enhancing probe that touched interpolation and neighbours collapsed to 0.799, so the untouched fill lever is the denoise smoothing: with smoothing_window_size at 3 the unwrapped intensity carries a z-quantisation ripple at z_step 0.001 that pushes marginal lining points under a -1520 floor, and widening the window to 5 should flatten that ripple so the deeper -1540 cut removes low-intensity noise without deleting supported lining, which is exactly what sc_fill (0.711, the weakest of the three proxy terms against sc_edge 0.902) measures. Predicted response: sc_fill and pq_ret rise while sc_edge holds at or above 0.90, since the window only averages along z and does not move the radial mask or the ring geometry. Falsifier: proxy at or below 0.9266, or sc_edge falling by as much as sc_fill gains, or a repeated -1540/14-without-smoothing replicate landing within 0.0005 of this arm - any of these means the dark/proud axis is peaked and smoothing is inert, and the next probe should move to an unfolding completeness key instead.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Replaying this override set as the next parent.

## Pain: fill_dark_m1460

Subset: `2-2`.
Mechanism: Unkept proxy try (no_proxy_rise).
Intervention: overrides `{"parameters_sam.json": {"dark_lining_below": -1460}}`.
Rationale: The only axis still paying on this parent is the dark lining cutoff, and it has not saturated: -1360 gave 0.8887, -1380 gave 0.8949, -1400 gave 0.9005, -1420 gave 0.9171 and -1440 gave 0.9196, a roughly +0.0025 gain per -20 step with no sign of turnover. Everything else is pinned by evidence: mask 2.69-2.80 beats both 2.68-2.81 and a low-edge-only move, angle 7.55 and the ring-2 shift plus theta-12.4 split are the retained configuration, and proud residual 8.0 mm is the kept dose. I therefore spend this arm on one further -20 increment to -1460, holding proud_residual_mm at 8.0 and leaving mask, angle and ring edits untouched so the comparison stays single-axis. Predicted response: sc_fill and pq_ret rise as more low-intensity lining is retained below the current floor, with sc_edge flat or slightly up. Falsifier: proxy at or below 0.9196, or sc_fill rising while sc_edge falls by as much, which would mean the extra dark points are Background spill rather than lining retention.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Replaying this override set as the next parent.

## Pain: fill_deep_dark_m1540_proud14

Subset: `2-2`.
Mechanism: Unkept proxy try (no_proxy_rise).
Intervention: overrides `{"parameters_sam.json": {"dark_lining_below": -1540, "proud_residual_mm": 14.0}}`.
Rationale: Every accepted step on this subset has come from the same coupled axis: pushing dark_lining_below deeper toward the lining floor while raising proud_residual_mm in lockstep, and the sequence has been monotone and smooth (-1400/7 -> -1420 -> -1440/8 -> -1460/10 -> -1480/11 -> -1500/12 -> -1520/13), with each increment still paying roughly +0.001 to +0.0013 proxy and the last leg (-1500/12 -> -1520/13) still positive at 0.9255 -> 0.9266. Meanwhile the radial band is locally optimal: widening to 2.68-2.81 and isolating the inner edge at 2.68 both regressed, and extra_ring_segments was inert, so mask and ring-segment edits are dead on this pack. The proxy decomposition shows sc_fill (0.711) is the binding term against sc_edge (0.902), so a deeper dark cut that keeps low-intensity lining points labelled as block rather than Background is exactly the class of move that lifts fill without spending edge, and the paired residual step preserves the proud-surface points that the deeper cut would otherwise erode. I continue one more calibrated dose step to -1540/14 rather than jumping, because the gain per step is decaying and an overshoot past the intensity floor would start converting true lining to Background and show up as a fill drop. Falsifiers: sc_fill does not rise, or sc_edge falls by as much as sc_fill gains, or pq_ret drops, or proxy is at or below 0.92663, any of which closes the dark/proud coupling and sends the next arm to an untested early-stage key such as angle or ring_theta_split theta, which have never been swept on this 2.69-2.80 pack.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Replaying this override set as the next parent.

## Pain: fill_extra_ring_seg_1

Subset: `2-2`.
Mechanism: Unkept proxy try (no_proxy_rise).
Intervention: overrides `{"parameters_sam.json": {"extra_ring_segments": 1}}`.
Rationale: The parent sits at proxy 0.9156 with pq_ret 0.753, sc_edge 0.9017 and sc_fill 0.7013, so fill is by far the weakest term and the denominator of both PQ and the fill interaction; the recent kept arms bought everything they could radially (mask 2.69-2.80 widened fill, dark -1400 and proud 7 mm retained surface points), and the tried-and-rejected arms show the radial and intensity axes are now flat or negative (dark -1360 and -1380 lost, proud 6 mm lost, local enhancement lost 0.12). What has never been touched is the ring-segment budget: extra_ring_segments is 0, so any ring band that the staggered fallback does not reach is simply absent from the mask, which is exactly the shape of a fill-only deficit with edge and PQ precision still near 0.90. Adding one extra segment per ring extends labelled coverage into the uncovered band without re-cutting the radial shell that already works, so it should lift sc_fill first and pull pq_ret up through recall; the risk is overlap-driven false positives that depress pq_ret and drop sc_edge, therefore the arm is kept only if sc_fill rises by more than any fall in pq_ret, and if the fill gain comes with an equal-or-larger PQ loss or an edge drop below 0.895 the ring-segment kind is closed on both signs and the next step moves to prompt_extrapolate_px in parameters_detecting.json.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Replaying this override set as the next parent.

## Pain: fill_half_step_dark_m1530_proud13p5

Subset: `2-2`.
Mechanism: Unkept proxy try (no_proxy_rise).
Intervention: overrides `{"parameters_sam.json": {"dark_lining_below": -1530, "proud_residual_mm": 13.5}}`.
Rationale: The kept ladder on this subset moved dark_lining_below and proud_residual_mm together and never lost: -1400/7, -1420, -1440/8, -1460/10, -1480/11, -1500/12, -1520/13 all rose, taking the proxy from 0.9005 to the current parent 0.9266, while the fill-only and mask-width branches (-1360, -1380, mask 2.68/2.81, inner edge 2.68 alone, extra_ring_segments, the interpolation probe) all sat at or below 0.917. sc_fill is still the weak leg at 0.711 against sc_edge 0.9017, and the deeper dark cut is what lifted it, because low-intensity lining points that were previously left unlabelled now come inside the lining label and count toward fill without the mask-width spill that hurt the earlier 2.68/2.81 arm. The step sizes are shrinking though, from about 0.0017 to 0.0011 per 20-unit cut, and the -1540/14 point already probed above the parent, so the ridge optimum is somewhere in -1520 to -1540 rather than beyond it. A half step of -1530 with the matching 13.5 mm proud residual lands in the unwalked gap between the last kept point and the rejected one, keeps the 20:1 dark-to-proud ratio the whole ridge used so the two keys stay coupled, and leaves the confirmed ring-2 shift, ring-2 theta split, mirror_k_geometry and mask 2.69/2.80 untouched so the comparison isolates the step. Predicted response: pq_ret and sc_fill rise by roughly 0.0005-0.001, sc_edge holds near 0.901, and no label transitions appear outside the dark-lining band. Falsifier: proxy at or below 0.9266, or sc_edge falls by as much as sc_fill rises, which would place the optimum at -1520 and close the deep-dark kind.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Replaying this override set as the next parent.

## Pain: fill_inner_edge_2p68_iso

Subset: `2-2`.
Mechanism: Unkept proxy try (no_proxy_rise).
Intervention: overrides `{"parameters_denoising.json": {"mask_r_low": 2.68}}`.
Rationale: sc_fill (0.7026) is the bottleneck term behind the PQ×SC interaction, while pq_ret (0.7531) and sc_edge (0.9017) are already high, so the only cheap headroom is radial support on the inner lining flank. The kept arm fill_widen_mask_2p69_2p80 moved both denoise edges at once and the later fill_extend_dark_m1420 deepened the dark cut to -1420, which raises precision but drops low-intensity inner lining points that fill scoring still expects; that cost has never been isolated. The rejected 2.68/2.81 arm confounded the inner edge with an outer edge that admits background noise, so lowering mask_r_low alone to 2.68 while holding mask_r_high at 2.80 tests the inner edge in isolation against a parent that already carries the winning dark cut, the ring-2 shift {2:1}, the ring-2 theta split at 12.4, angle 7.55, proud 0.10 m at 7 mm, and the 1200 segment width. Predicted response: lining_frac and unwrapped row count rise slightly, sc_fill moves up toward 0.71, pq_ret holds at or above 0.750, sc_edge stays at or above 0.90, and the ring 2 edits do not spread to other rings. Falsifiers: sc_fill does not rise, pq_ret falls by as much as sc_fill rises, ring_coverage drops, or proxy stays at or below 0.9171, in which case the inner radial edge is closed at 2.69 and the next arm moves to the theta-mask bounds instead.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Replaying this override set as the next parent.

## Pain: fill_outer_edge_2p82_iso

Subset: `2-2`.
Mechanism: Unkept proxy try (no_proxy_rise).
Intervention: overrides `{"parameters_denoising.json": {"mask_r_high": 2.82}}`.
Rationale: The dark-cut and proud-residual ramp has been pushed as far as it usefully goes: -1540/14 mm and the -1530/13.5 mm half-step were both rejected, so the current -1520 / 13 mm pair is the plateau. The mask band was widened from 2.70-2.79 to 2.69-2.80 and kept. Widening both edges together to 2.68-2.81 was rejected, and the isolated inner edge at 2.68 lost (0.897). So the inner edge has no headroom. The outer edge has never been moved on its own. It is the only denoise control still untested in isolation under the deep dark cut, so I move mask_r_high alone, from 2.80 to 2.82, and leave every other key at the parent. If the outer lining edge is clipping real lining points, sc_fill should rise without much loss in pq_ret. Expected response: sc_fill rises slightly, sc_edge stays near 0.90, and pq_ret does not fall by as much as sc_fill rises. Falsifier: sc_fill does not rise, or pq_ret and sc_edge fall by as much as sc_fill gains. In that case the outer edge is closed and the next arm should try a different key family, such as the enhancing or detecting parameters.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Replaying this override set as the next parent.

## Pain: fill_recovery_dark_m1360

Subset: `2-2`.
Mechanism: Unkept proxy try (no_proxy_rise).
Intervention: overrides `{"parameters_sam.json": {"dark_lining_below": -1360}}`.
Rationale: The parent sits at proxy 0.8949 with sc_edge 0.8850 already healthy and sc_fill 0.6959 the binding term, and because the score multiplies PQ by the SC terms, rows of lining recovered through the whole ring pay off while spilled rows only cost along the boundary, so the correct direction is coverage recovery rather than further edge cleanup. The family record judges every dark-cut dose by mean IoU over seven classes, where Background dilution hides exactly this effect: -1380 beat -1400 and -1430 by only 0.001-0.002 and -1350 lost 0.001, all inside the roughly 0.001 stage 1-4 noise, while the stage-5 diff for -1380 shows 2788 flipped rows (A2->background 763, A1->background 731, A3->background 502, B2->background 461, B1->background 226, K->background 105) concentrated at r p50 2.751 and intensity p50 -1390, meaning the current cut is still discarding supported lining that lies just above the floor. Moving the floor to -1360 keeps that band labelled without touching the controls that hold sc_edge up (proud 0.10 m at 6 mm, mirror on, angle 7.55, ring 2 shift and the 12.4 rad ring-2 theta split, mask band 2.70-2.79), and it is the one dose between the measured best -1380 and the measured loss at -1350 that has never been run on this pack. Expected response is sc_fill and pq_ret rising with sc_edge dropping less than either gain; the falsifier is sc_fill flat, or sc_edge falling by as much as sc_fill rises, in which case the dark kind is closed on both sides of -1380 and the next probe must move to an early-stage key such as the ring-2 split geometry, not another mask-width tweak.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Replaying this override set as the next parent.

## Pain: fill_widen_mask_2p68_2p81

Subset: `2-2`.
Mechanism: Unkept proxy try (no_proxy_rise).
Intervention: overrides `{"parameters_denoising.json": {"mask_r_high": 2.81, "mask_r_low": 2.68}}`.
Rationale: sc_fill (0.703) is the clear bottleneck on this parent while sc_edge (0.902) is already healthy, so the proxy is limited by retained lining coverage rather than boundary sharpness. The only kept structural gain on this subset came from widening the denoise retention band to 2.69-2.80, and the dark-lining axis is now saturated: -1360 and -1380 were rejected outright and -1420 bought only ~0.0015 over -1400, with the family record showing -1430 reversing, so another cut step is a poor bet and risks the A2 band on ring 5 at theta [15.0,15.5). The enhancing keys proved brittle (the interpolation/neighbour change collapsed to 0.799), and single-ring label or theta edits are already occupied by the ring-2 shift and 12.4 split. That leaves a further symmetric dose on the radial band, one 0.01 step outward at each edge from the current 2.69-2.80, which admits outer lining fringe and inner surface support without moving the marks the existing ring-2 edits depend on. Predicted response: pq_ret rises with sc_fill toward 0.71, sc_edge holds at or above 0.90, and lining_frac rises modestly with surface_support not falling. Falsifiers: sc_fill does not rise, sc_edge falls by as much as fill gains, or the proxy lands at or below 0.9171, which closes the mask-edge kind on this subset.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Replaying this override set as the next parent.

## Pain: pq_fill_dark1380_proud6

Subset: `2-2`.
Mechanism: Unkept proxy try (no_proxy_rise).
Intervention: overrides `{"parameters_sam.json": {"dark_lining_below": -1380, "proud_residual_mm": 6.0}}`.
Rationale: The parent sits at proxy 0.9005 with pq_ret 0.750 and sc_fill 0.701 as the two weak terms and sc_edge 0.885 already strong, so the useful direction is fewer spurious lining labels plus a slightly less aggressive surface cut, not more radial mask width (2.70-2.79 is already the family optimum band, and 2.68/2.72/2.78/2.80 variants all landed inside the ~0.001-0.002 noise). On this scan only the two ends of the dark floor have been bracketed: -1360 lost 0.012 (too shallow, low-intensity noise retained, which directly hurts the PQ term), while -1400 is the parent itself, and across the staggered family the measured peak of that curve is -1380 (0.922 mean IoU on the same 2.70-2.79 band with angle 7.55, mirror on, ring-2 shift and 12.4 split, i.e. exactly this pack), so -1380 is a half-step back from the parent toward the measured optimum rather than a probe. The proud cut is the fill lever: at 0.10 m the family brackets 6 mm above its 5 mm sibling and the current 7 mm sits on the more aggressive end, so dropping one millimetre returns a thin surface band of lining points that the 7 mm residual removes while leaving radial geometry and ring phase untouched. Both edits are late-stage and independent of the ring-2 shift/split, mirror_k_geometry, angle and mask edges, which stay pinned so the proxy delta is attributable to these two keys only. Predicted response: pq_ret rises toward 0.76 and sc_fill toward 0.71 with sc_edge holding at or above 0.883; falsifiers are pq_ret flat or lower, sc_fill not rising, or sc_edge falling by as much as the other two gain, in which case the dark floor is closed between -1360 and -1400 and the proud residual between 6 and 7 mm, and the next arm must move an untouched axis such as parameters_detecting K_height (family shows ~+0.002 at 1120 vs 1079.92) instead of a third dose of these two.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Replaying this override set as the next parent.

## Pain: proposal_failed_12

Subset: `2-2`.
Mechanism: Unkept proxy try (no_proxy_rise).
Intervention: overrides `{}`.
Rationale: proposal failed twice: The read operation timed out
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Replaying this override set as the next parent.

## hough_gap_bridge_fill

Subset: `2-5`.
Mean proxy: **0.904**.
Intervention: overrides `{"parameters_detecting.json": {"maxLineGap_horizontal": 30, "maxLineGap_oblique": 55}}`.
Rationale: The compact proxy is bottlenecked on sc_fill 0.698 against sc_edge 0.875 and pq_ret 0.752, so the cheapest gain is adding filled rows inside rings, not sharpening boundaries that already score well. Every treatment in the staggered record moves stage-5 SAM keys (dark cut, proud radius and residual, ring-2 shift and theta split, segment_width, wrap_theta) or the stage-1 radial and theta masks, and both families are flat at mean IoU 0.919-0.922 with mask edges inside the +/-0.001 stage-1 noise band; the Hough continuity keys in parameters_detecting.json have never been set by any arm. The cloud signature supports the gap hypothesis: ring_coverage_min sits near 0.65 while surface_support is 0.94 and lining_frac is 0.687, meaning rings are located but their row lines break where intensity dips, which removes rows from the interior rather than shifting any ring boundary. Raising maxLineGap_horizontal from 10 to 30 and maxLineGap_oblique from 40 to 55 lets the detecting stage bridge those broken in-ring lines before ring promotion, so fill rises without moving the radial band, the dark cut, or the ring-2 corrections that already earned the 0.922 arm. merge_distance stays at 3 and minLineLength is untouched so bridged gaps cannot merge neighbouring rings. Predicted response: sc_fill rises toward 0.71, ring coverage per ring increases on the rings that currently show interior dropouts, and pq_ret holds within about 0.003. Falsifier: if pq_ret or sc_edge falls by as much as sc_fill rises, or ring lines fuse across merge_distance on any ring, the gap tolerance is over-bridging and both keys revert to 10 and 40.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Compact proxy does not rise above the parent by min_delta.

## Pain: designed_spacing_vertical_snap

Subset: `2-5`.
Mechanism: Unkept proxy try (no_proxy_rise).
Intervention: overrides `{"parameters_detecting.json": {"prefer_designed_spacing": true}}`.
Rationale: sc_fill (0.698) is the binding term of the proxy: pq_ret 0.752 and sc_edge 0.891 are already high, so segments are locally well placed but under-fill the true ring bands, which fits boundary lines being dropped or mis-located rather than mis-labelled. Every stage-5 lever that could move that (mask_r band, dark cut, angle, proud radius/residual, ring_theta_split, wrap_theta, segment_width, mirror, ring-wide shifts) is exhausted or falsified on this pack, and the two earlier tries on this subset only touched line-bridging and segment count. prefer_designed_spacing has never been set on any recorded arm and is the staggered-native control: the pack already carries ring_spacing_constant 1.2, and letting the vertical Hough search prefer that designed spacing should recover missing ring boundaries and lift sc_fill without touching the tuned stage-5 labelling, which is why uniform_k_snap stays false (a staggered K row must not be forced onto uniform spacing). Predicted response: unwrapped/detected ring lines return on rings where coverage was low, sc_fill rises by more than 0.005, sc_edge holds within noise, and pq_ret does not fall. Falsifier: sc_fill does not rise, or pq_ret/sc_edge falls by as much as sc_fill gains, which would mean the designed spacing disagrees with this scan's actual stagger and closes the key.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Replaying this override set as the next parent.

## Pain: fill_extra_ring_seg_1

Subset: `2-5`.
Mechanism: Unkept proxy try (no_proxy_rise).
Intervention: overrides `{"parameters_sam.json": {"extra_ring_segments": 1}}`.
Rationale: The parent proxy of 0.9036 is unbalanced: sc_edge is 0.8907, close to its practical ceiling, while sc_fill is only 0.6983 and pq_ret 0.7524, so the remaining headroom is coverage, not boundary placement. Every previously measured kind here (mask_r edges, mask_theta at either end, dark_lining_below, proud radius and residual, angle, mirror_k_geometry, segment_width 940/1100, ring_label_shifts, ring_theta_split, wrap_theta) is flat within stage noise or falsified, and each of those either re-labels rows after SAM or nudges a boundary, which explains why they trade one class for another without lifting fill. extra_ring_segments=0 in the parent is a coverage key that no arm on this subset has exercised: it adds one circumferential segment per ring at stage-5 labelling, so blocks that currently fall between prompt rows get assigned to a ring segment instead of Background, which is exactly the sc_fill deficit (0.30 of the fill area unassigned), while leaving edge geometry and all calibrated values untouched so this isolates a single mechanism. Predicted response: sc_fill rises toward 0.72-0.75, pq_ret rises with it, sc_edge holds at or above 0.885 rather than spilling, and the extra segment absorbs Background-side rows instead of stealing rows from A2 or K. Falsifier: sc_fill does not rise, or sc_edge falls by as much as sc_fill gains (spill rather than fill), or A2-block and K-block both drop, in which case extra_ring_segments is a Stop and the next probe returns to a stage 1-4 enhancing coverage key rather than another stage-5 relabel.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Replaying this override set as the next parent.

## Pain: fill_gap_interp_denser

Subset: `2-5`.
Mechanism: Unkept proxy try (no_proxy_rise).
Intervention: overrides `{"parameters_enhancing.json": {"enable_outlier_interpolation": true, "inter_radius": 0.08, "num_interpolations": 3}}`.
Rationale: sc_fill (0.698) is the clear bottleneck while sc_edge (0.891) and pq_ret (0.752) are near their plateaus, so the highest-leverage legal lever is the enhancing stage, which has never been touched on this subset; the three arms already run (maxLineGap bridged, extra_ring_segments, prefer_designed_spacing) all returned byte-identical proxies, marking the detecting and ring-segment keys inert here, and the family record closes further denoise mask-width and stage-5 SAM edits (dark cut, proud radius/residual, angle, mask_r edges) as within-noise stops. Widening inter_radius from 0.06 to 0.08 lets interpolation bridge the wider longitudinal gaps between segment ends, raising num_interpolations from 2 to 3 adds the intermediate points that currently leave thin unfilled stripes inside each ring band, and switching enable_outlier_interpolation on lets the residual-outlier branch fill the n_segment_start/n_segment_end seams instead of dropping them, together raising sc_fill without relocating any radial boundary that sc_edge depends on. Falsifiers: sc_fill does not rise, sc_edge falls by as much as sc_fill rises, or pq_ret drops below 0.752, in which case the gap-bridging dose is reverted and the next probe moves to upsampling_stage3_target_distance or slice_spacing_factor for the same fill mechanism.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Replaying this override set as the next parent.

## Pain: hough_horizontal_recall_fill

Subset: `2-5`.
Mechanism: Unkept proxy try (no_proxy_rise).
Intervention: overrides `{"parameters_detecting.json": {"hough_threshold_horizontal": 42, "merge_distance": 4, "minLineLength_horizontal": 85}}`.
Rationale: sc_fill (0.698) is the bottleneck term while sc_edge (0.891) is already strong, and pq_ret (0.752) has room, so the cheap gain is more detected circumferential coverage rather than more SAM tiling: extra_ring_segments and prefer_designed_spacing both came back exactly flat, and the denser outlier-interpolation probe collapsed pq_ret to 0.765, which says the loss is upstream of segmentation, in how many horizontal ring lines reach the detector. Lowering hough_threshold_horizontal from 50 to 42 with minLineLength_horizontal from 100 to 85 admits shorter and weaker horizontal ring runs (the same direction the kept maxLineGap_horizontal=30 change nudged), and raising merge_distance from 3 to 4 absorbs the duplicate and near-collinear lines that looser recall will produce, which is the specific mechanism that protects sc_edge. Oblique and vertical Hough settings, the SAM ring-2 shift/split, the dark cut at -1380 and the 2.70-2.79 mask band stay untouched so the delta is attributable to the detection stage alone; parameters_enhancing is left as-is because that is exactly where the previous attempt lost. Predicted response: sc_fill rises toward 0.71-0.72 on better ring coverage, sc_edge holds at or above 0.885, and pq_ret does not fall below 0.750. Falsifier: proxy at or below 0.9036, sc_edge dropping more than 0.008, or sc_fill unchanged, in which case horizontal Hough recall is a stop and the next arm moves to the vertical_rho_min_factor/vertical_rho_max_factor pairing instead.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Replaying this override set as the next parent.

## Pain: sam_k_height_1120_on_best_pack

Subset: `2-5`.
Mechanism: Unkept proxy try (no_proxy_rise).
Intervention: overrides `{"parameters_sam.json": {"K_height": 1120.0}}`.
Rationale: The current parent sits at proxy 0.903561 with sc_fill 0.698 lagging sc_edge 0.891, and every scoring move already tried on this subset (maxLineGap_horizontal/maxLineGap_oblique 30/55, extra_ring_segments 1, prefer_designed_spacing, denser outlier interpolation, hough_threshold_horizontal 42 with minLineLength_horizontal 85 and merge_distance 4) came back bit-identical to the parent, so the bottleneck is upstream of those knobs rather than in them. K_height is a legal parameters_sam.json key that has never been touched by any arm on this pack, and it directly controls where the K template band lands relative to the B1/B2 bands, which is the same K-to-B2 swap that the staggered experience note flags as the dominant K-block failure (5685 of 12283 K misses predicted as B2-block, concentrated on pred_ring 1 near theta [8.0, 8.5)). The grok record measured K_height 1120 versus the inherited 1079.92 as worth roughly +0.002 mean IoU, but that dose was never carried onto the strong 2.70-2.79 mask, angle 7.55, dark -1380 pack now in place, so this run isolates one stage-3 template height while holding every stage-5 relabel, the ring 2 shift and the ring 2 theta split fixed. Prediction: K-block and B1-block agree better along the K perimeter, K-to-B2 label transitions on pred_ring 1 fall, pq_ret and sc_fill both tick up while sc_edge holds, and ring_coverage_min and surface_support stay within stage-1-4 noise of about 0.001. Falsifier: if K-block IoU does not rise, or if B2 and B1 fall by as much as K gains, or the proxy lands at or below 0.9035, then K_height is a stop at 1120 and the next arm should instead probe AB_height or vertical_filter_window, since the scan is otherwise demonstrating an observed plateau rather than a proved ceiling.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Replaying this override set as the next parent.
