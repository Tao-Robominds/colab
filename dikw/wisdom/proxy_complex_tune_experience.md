# Proxy complex tune experience

Status: distilled proxy refinement experience for family complex.
Scores are compact proxy, not ground-truth mIoU.
`proxy_best.md` updates at refinement `close_plan`.

## Pain: axial_extent_extra_ring2_taper1100

Subset: `4-1`.
Mechanism: Unkept proxy try (no_proxy_rise).
Intervention: overrides `{"parameters_sam.json": {"crop_taper_mm": 1100, "extra_ring_segments": 2}}`.
Rationale: The parent's weak proxies are sc_fill 0.724 and sc_edge 0.732 against pq_ret 0.759, which is the signature of axial under-coverage rather than of over-proud boundaries: the mask is slightly short at the ring extremes, so GT lining sits outside the prediction and both fill and the end-edge term suffer, while precision is comparatively intact. The flat and falling arms on this pack (proud dose 5 mm and radius 0.08, angle, ring-4 shift, mirror, dark cut -1300, inner edge 3.74, neighbouring mask edges) all moved the radial or circumferential position of a boundary that the kept 3.72-3.85 denoise band and the 0.1 m / 6 mm proud cut already place correctly, and the two rejected subset tries moved surface density instead, which degrades PQ through duplicated sheet. Extending the axial envelope is a different error type: raising extra_ring_segments from 1 to 2 lets the mask grow one additional ring past each detected end so short GT rings are captured, and widening crop_taper_mm from 1000 to 1100 mm keeps the taper from clipping the newly added extremity before the proud cut is applied, working with the existing y_bounds rather than against them. Both keys are integer/mm magnitudes with no interaction with the frozen denoise band, the proud radius, or the enhancing upsampling targets, so if coverage is the true residual the PQ x SC product should rise; if fill stays put and pq_ret drops instead, the residual is precision-side and this axis is falsified rather than merely flat.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Replaying this override set as the next parent.

## Pain: dense_surf_s3_15mm_int3

Subset: `4-1`.
Mechanism: Unkept proxy try (no_proxy_rise).
Intervention: overrides `{"parameters_enhancing.json": {"num_interpolations": 3, "upsampling_stage3_target_distance": 0.015}}`.
Rationale: Parent is the kept proud pack (denoise band 3.72-3.85, proud radius 0.1 m / residual 6 mm) at proxy 0.8163, and with sc_edge 0.732 and sc_fill 0.724 both sitting well under pq_ret 0.759 the residual error reads as surface sampling and thin gap fill rather than band placement, so this arm deliberately leaves every flat or falling knob alone (angle, ring-4 shift, mirror, proud dose, mask edges) and instead densifies the third upsampling stage from 22.5 mm to 15 mm with one extra interpolation pass, which stays inside the 5 mm output resolution, gives the mask finer ring-aligned triangles along the lining boundaries, and closes the narrow uncovered strips that suppress SC fill. Predicted response: sc_edge and sc_fill each gain a few points while pq_ret holds, lifting the PQ x SC interaction term; falsifier: the proxy does not clear 0.8163, or pq_ret falls by more than the SC gain so the product drops, in which case densification is not the active residual mechanism and the next try should revert stage3 to 0.0225 and shift to detecting ring spacing instead.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Replaying this override set as the next parent.

## Pain: sam_multimask_template_105

Subset: `4-1`.
Mechanism: Unkept proxy try (no_proxy_rise).
Intervention: overrides `{"parameters_sam.json": {"block_template_scale": 1.05, "multimask_output": true, "template_scale": 1.05}}`.
Rationale: The kept parent sits at proxy 0.8163 with the two weakest terms being sc_fill 0.724 and pq_ret 0.759, while sc_edge 0.732 is already the strongest of the three; the four rejected tries all moved upstream geometry (surface densification, smoothing window, crop taper, designed ring snapping) and either fell or returned the identical flat score, so the residual signature is decoder-side mask selection and prompt coverage, not point cloud or ring detection. Enabling multimask_output makes SAM emit and score three candidate masks per ring prompt instead of one, which lifts retained-mask quality on the low-contrast K and B blocks (worst class in the 0.869 arm at 0.769) and recovers fill without perturbing the proud 0.1 m / 6 mm cut that produced the gain; bumping template_scale and block_template_scale by 5 percent widens the ring template slightly so prompts straddle the 3.72-3.85 denoise band edges rather than sitting inside them, targeting exactly the fill deficit that edge strength says is not a boundary-placement problem. This opens an untried knob family rather than replaying a flat angle, ring-shift, mirror or proud-dose arm, and stays strictly on parameters_sam.json keys. Falsifier: proxy does not exceed the 0.816293 parent, in which case revert and treat SAM mask selection as neutral on this scan.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Replaying this override set as the next parent.

## Pain: smooth_surface_w13_s3cm

Subset: `4-1`.
Mechanism: Unkept proxy try (no_proxy_rise).
Intervention: overrides `{"parameters_enhancing.json": {"duplicate_threshold": 0.03, "upsampling_stage3_target_distance": 0.03, "window_size": 13}}`.
Rationale: The one arm already run on this subset pushed the reconstruction the wrong way (stage-3 distance 0.015 with 3 interpolation rounds fell to 0.770), so the surface on the kept proud pack is being over-fitted to cloud noise rather than under-resolved. With sc_edge at 0.732 and sc_fill at 0.724 against pq_ret 0.759, the residual looks like ragged and gappy mask boundaries rasterized from a jittery surface, not a mis-registered radial band, so this arm moves in the opposite direction from the rejected one: widen the median window (9 to 13) to suppress local spikes, relax stage-3 target distance back to 3 cm so the surface is supported by more neighbours per cell, and raise duplicate_threshold to 3 cm so near-coincident points stop voting twice in the interpolation. It deliberately leaves the 3.72-3.85 denoise band, the 0.1 m proud radius and the 6 mm proud residual untouched, since the pain log shows those doses and the neighbouring mask edges already sat flat or fell, and it avoids reopening angle, ring-4 shift, mirror or dense interpolation. If the proxy does not clear 0.8163 this is another flat regularization knob and should be dropped rather than escalated.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Replaying this override set as the next parent.

## Pain: snap_designed_rings_t14

Subset: `4-1`.
Mechanism: Unkept proxy try (no_proxy_rise).
Intervention: overrides `{"parameters_detecting.json": {"pattern_tolerance": 14, "prefer_designed_spacing": true}}`.
Rationale: The kept parent (band 3.72-3.85 plus proud 0.1 m / 6 mm) already has the outer edge and proud cut close to right, and the three rejected tries all attacked the surface itself: denser stage-3 upsampling and a 13-point smoothing window both lost score, and pushing axial extent out to taper 1100 with two extra rings was exactly flat at 0.8163. That pattern says the remaining loss is not surface fidelity but incomplete ring coverage: sc_fill 0.724 and pq_ret 0.759 sit well below sc_edge, which is what partial or dropped rings look like when the fitted radius is otherwise correct. Detection currently runs with uniform_k_snap false and no designed-spacing preference, so rings that drift off the nominal 1850 mm spacing are only rescued by the tight pattern_tolerance of 10 and are otherwise lost, which costs both the retrieved fraction and the fill term. Turning on designed-spacing snapping and loosening pattern_tolerance to 14 lets those marginal rings bind to the designed lattice instead of vanishing, adding completeness without moving the denoise band or the proud geometry that the flat and falling arms already showed are at their optimum. If the proxy does not rise above 0.8163 the snapping hypothesis is falsified and the next arm should stay off this and off the surface-density knobs.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Replaying this override set as the next parent.

## Pain: broken_edge_remerge

Subset: `4-3`.
Mechanism: Unkept proxy try (no_proxy_rise).
Intervention: overrides `{"parameters_detecting.json": {"hough_threshold_horizontal": 32, "maxLineGap_horizontal": 22, "maxLineGap_oblique": 70, "merge_distance": 5, "minLineLength_horizontal": 68}}`.
Rationale: The retained features say the loss is in retention and fill, not in added coverage: pq_ret 0.725 and sc_fill 0.690 are the two weak terms while sc_edge 0.710 sits only slightly above them, which is the pattern of whole rings being dropped or truncated at their boundaries rather than of a mask that is too tight or too loose. Every previous attempt on this subset went after more geometry (taper 600 and 1250, proud residual 7 mm, extra_ring_segments 2, num_interpolations 3, denser stage-2 and stage-3 upsampling, a higher curvature threshold) and every one of them lost proxy, so the remaining error is not missing surface but boundary fragments that never join a line and therefore never form a closed segment. Relaxing horizontal merging and gap tolerance lets collinear fragments across a ring joint be assembled into one full boundary, and easing the horizontal Hough threshold only enough (35 to 32) recovers weak edges without inventing new ones; the retained instances then keep their full circumferential extent, which lifts sc_fill and pq_ret multiplicatively through the PQ×SC interaction while sc_edge stays honest because no extra area is added and the oblique path is barely touched. This is a signature the flat 0.869 knobs (angle, ring-4 shift, mirror, proud dose) and the rejected taper/interpolation/curvature arms do not cover, and it is self-falsifying: if the gained lines are false, sc_edge and PQ×SC both fall and the arm is a miss, in which case the next parent stays the proud band pack rather than this one.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Replaying this override set as the next parent.

## Pain: curv_gapfill_stage2

Subset: `4-3`.
Mechanism: Unkept proxy try (no_proxy_rise).
Intervention: overrides `{"parameters_enhancing.json": {"curvature_threshold": 0.0008, "inter_radius": 0.07, "upsampling_stage2_target_distance": 0.04}}`.
Rationale: sc_fill (0.690) is the weakest of the three proxy terms while pq_ret (0.725) and sc_edge (0.710) sit above it, so the residual signature is missing coverage inside segments rather than displaced boundaries, and this arm leaves the kept proud pack (proud_radius_m 0.1, proud_residual_mm 6.0, denoise band 3.72-3.85) plus the flat and falling knobs (angle, ring-4 shift, mirror, proud dose, dark cut, taper, interpolation count, extra ring segments) untouched. The mechanism is directed hole-filling: lifting curvature_threshold from 0.0005 to 0.0008 flags more of the high-curvature, sparsely supported lining points as outliers so they get reconstructed instead of dropped, widening inter_radius from 0.06 to 0.07 lets each interpolation bridge a slightly larger unsupported gap so those reconstructions close rather than leave annular seams, and tightening upsampling_stage2_target_distance from 0.045 to 0.040 densifies the intermediate surface without the stage-3 over-thickening that sank the earlier taper_up_proud_fill try. The expected response is a rise in sc_fill with pq_ret and sc_edge holding roughly flat, since the added material is interpolated edge-consistent rather than an outward dilate; falsified if sc_fill does not move or sc_edge drops enough to pull the proxy back to or below 0.744369.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Replaying this override set as the next parent.

## Pain: interp_gapfill_ring_ext

Subset: `4-3`.
Mechanism: Unkept proxy try (no_proxy_rise).
Intervention: overrides `{"parameters_enhancing.json": {"num_interpolations": 3}, "parameters_sam.json": {"extra_ring_segments": 2}}`.
Rationale: Parent is the kept proud pack (0.1 m / 6.0 mm) on the 3.72-3.85 denoise band, and its proxy profile is unbalanced: sc_fill 0.690 sits well under pq_ret 0.725 and sc_edge 0.710, so the cheapest remaining headroom is closing holes rather than sharpening boundaries. The two rejected tries moved fill from the wrong side - shrinking crop_taper to 600 changed nothing at all, while raising taper to 1250 together with a 7 mm proud residual and a denser stage-3 surface collapsed to 0.666 - so I leave taper, proud dose and upsampling distances untouched and instead deepen the point-cloud gap repair with one extra interpolation pass (num_interpolations 2 to 3, outlier interpolation already on) while adding one more ring segment of SAM coverage so terminal rings gain mask area that the current 1-segment setting leaves empty; both edits are small, multiplicative on fill, and leave the flat knobs (angle, ring-4 shift, mirror, proud radius/residual, dark cut, inner mask edge) exactly where the 0.869 parent had them. Falsifier: sc_fill does not rise above 0.690 or pq_ret/sc_edge lose more than the fill gain returns.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Replaying this override set as the next parent.

## Pain: taper_fill_recovery

Subset: `4-3`.
Mechanism: Unkept proxy try (no_proxy_rise).
Intervention: overrides `{"parameters_sam.json": {"crop_taper_mm": 600, "template_scale": 1.02}}`.
Rationale: sc_fill (0.690) is the weakest proxy term while the ring geometry itself is already the GT-best arm, and the stored pain log shows that further denoise-band, angle, ring-shift, mirror and proud-dose moves only replay flat or falling arms, so this try leaves ring structure and the 3.72-3.85 band untouched and attacks coverage loss instead: crop_taper_mm 1000 trims predicted material at both crop ends, which is exactly where fill and edge are lost on a scan whose y_bounds already cut the tube, so halving the taper to 600 rebuilds end-ring coverage while a small template_scale lift to 1.02 recovers the thin skin of coverage clipped by the proud 6 mm cut without dilating the circumferential boundaries that drive PQ. If PQ retention falls by more than fill rises, this signature is falsified and the taper should be restored before any other knob is opened.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Replaying this override set as the next parent.

## Pain: taper_up_proud_fill

Subset: `4-3`.
Mechanism: Unkept proxy try (no_proxy_rise).
Intervention: overrides `{"parameters_enhancing.json": {"upsampling_stage3_target_distance": 0.02}, "parameters_sam.json": {"crop_taper_mm": 1250, "proud_residual_mm": 7.0}}`.
Rationale: sc_fill at 0.690 is the weakest of the three components, and pq_ret 0.725 against sc_edge 0.710 reads as a coverage deficit rather than misregistration, so the lever should be outward extent of the predicted ring, not the angle, ring-shift or mirror knobs that were already flat on the kept parent. The one fill try so far shortened the taper to 600 mm and lost ground; this arm pushes the same knob the other way, 1000 to 1250 mm, so the circumferential reach survives the tunnel-end crop, and raises proud_residual_mm from 6.0 to 7.0 so the proud band closes the outer lining gap that sc_edge is penalising, while upsampling_stage3_target_distance 0.0225 to 0.02 adds boundary vertex density for the edge term without touching the denoise band that produced the 0.869 gains. Falsifier: if sc_fill and sc_edge do not both rise while pq_ret stays near 0.72, the coverage hypothesis is wrong and the next parent should work the K-block interior instead.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Replaying this override set as the next parent.

## Pain: designed_spacing_snap_plus_stage3_20mm

Subset: `5-4`.
Mechanism: Unkept proxy try (no_proxy_rise).
Intervention: overrides `{"parameters_detecting.json": {"merge_distance": 5, "prefer_designed_spacing": true}, "parameters_enhancing.json": {"num_interpolations": 3, "upsampling_stage3_target_distance": 0.02}}`.
Rationale: sc_fill is the weakest feature on the current parent (0.728 vs sc_edge 0.798, pq_ret 0.765), so the next arm targets hole/segment completeness rather than the axes already shown flat. The rejected fill_seam_snap_sw1850_stage3_20mm arm bundled a seam move (segment_width 1800 to 1850) onto the designed ring pitch together with the densification keys, and its 0.778 cannot be credited to densification at all; the seam move is the most likely culprit since segment_width 1800 is coherent with ring_spacing_constant 1.8 in detecting and with the 1800 mm segment_order geometry, so this arm drops segment_width entirely and instead fixes coherence upstream: prefer_designed_spacing keeps the Hough ring picks locked to the designed 1.8 spacing and merge_distance 5 collapses near-duplicate rho peaks that otherwise split a single ring into two, which should raise pq_ret and fill ring interiors, while on the output side upsampling_stage3_target_distance 0.0225 to 0.02 with num_interpolations 3 closes residual sub-ring gaps behind the kept proud cut (proud_radius_m 0.1, proud_residual_mm 6.0) without reopening proud dose, angle, mirror or the ring-4 shift. Falsifier: proxy stays at or below 0.875, or sc_fill does not rise while pq_ret falls, in which case revert the densification keys and treat designed-spacing snapping alone as the next isolated test.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Replaying this override set as the next parent.

## Pain: enhance_depth_gate_tighten_curv

Subset: `5-4`.
Mechanism: Unkept proxy try (no_proxy_rise).
Intervention: overrides `{"parameters_enhancing.json": {"curvature_threshold": 0.0004, "depth_threshold_high": 0.012, "depth_threshold_low": 0.006, "num_neighbors": 24}}`.
Rationale: The current parent has pq_ret 0.765, sc_fill 0.728 and sc_edge 0.798, so fill is the weakest term and it multiplies into the PQ×SC interactions. The tries so far changed seam snapping, segment width, stage3 spacing, wrap_theta and ring pitch. The two seam-snap and stage3 tries fell to about 0.778, which suggests denser upsampling and interpolation hurts, and the ring-pitch and wrap_theta tries were flat. This arm does not touch any of those knobs. It slightly narrows the depth gate (0.006 to 0.012) and lowers the curvature threshold to 0.0004, so more small lining-joint and bolt-pocket relief is treated as outlier surface and smoothed. It also raises num_neighbors to 24 so the local surface fit is more stable. The expected effect is a cleaner depth image at block boundaries, which should reduce fragmented holes inside blocks and raise sc_fill without moving the proven denoise band or the proud cut. The change is small, and it leaves upsampling distances, num_interpolations and duplicate_threshold at the parent values, which avoids the stage3 regression.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Replaying this override set as the next parent.

## Pain: fill_seam_snap_sw1850_stage3_20mm

Subset: `5-4`.
Mechanism: Unkept proxy try (no_proxy_rise).
Intervention: overrides `{"parameters_enhancing.json": {"duplicate_threshold": 0.03, "num_interpolations": 3, "upsampling_stage3_target_distance": 0.02}, "parameters_sam.json": {"segment_width": 1850}}`.
Rationale: The 0.875 parent is carried by the proud-cut pack on the kept 3.72-3.85 denoise band, and its proxy profile is lopsided: pq_ret 0.765 and sc_edge 0.798 against sc_fill 0.728, so fill is the only component with real headroom left. The angle, ring-4 shift, mirror, proud-dose, dark-cut and inner-mask-edge knobs are already documented as flat or falling on this pack and are deliberately left untouched. The mechanism here is seam continuity rather than a new mask or proud dose: segment_width is snapped from 1800 mm to 1850 mm so SAM's per-ring block tiling matches vertical_rho_spacing_mm (1850) and stops straddling the detected ring lines, which is where the fill deficit concentrates; the enhancing stage is then made finer and denser (stage-3 target distance 0.0225 to 0.02, num_interpolations 2 to 3) with duplicate_threshold raised 0.02 to 0.03 so the newly resolved near-coincident points merge into continuous surface instead of fragmenting. Expect sc_fill to move first and sc_edge to follow or hold, with pq_ret roughly neutral since no prompt geometry or band geometry changes. Falsifier: if sc_fill does not rise above 0.728 while pq_ret drops below 0.765, the seam hypothesis is wrong and segment_width should be reverted to 1800 before any further enhancing-stage work.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Replaying this override set as the next parent.

## Pain: ring_pitch_snap_1800_uniform_k

Subset: `5-4`.
Mechanism: Unkept proxy try (no_proxy_rise).
Intervention: overrides `{"parameters_detecting.json": {"uniform_k_snap": true, "vertical_rho_spacing_mm": 1800}}`.
Rationale: Fill (0.728) and ring recall (0.765) carry the whole deficit while edge (0.798) is comparatively healthy, and the family cloud shows K-block as the weakest class, so the residual error reads as missing or doubled ring rows rather than a boundary-precision problem. The detector currently advertises a 1850 mm vertical rho pitch while the SAM ring pitch is 1800 mm (segment_width) and the unfolding/enhancing factors sit at 1.8; over a seven-ring train that 50 mm discrepancy accumulates into seam drift that starves fill at the joins and drops whole rings from the retained set. Snapping k rows to a uniform grid at the true 1800 mm pitch re-registers the rings against the designed geometry, which should lift sc_fill at the seams and pq_ret on the weak K-block without touching any of the flat knobs (angle, ring-4 shift, mirror, proud dose) and without reopening the stage-3 densification to 0.02 that both rejected arms shared. Falsifier: if proxy stays at or below 0.875, the drift hypothesis is wrong and the next parent should come from a new cloud signature instead.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Replaying this override set as the next parent.

## Pain: sam_wrap_theta_extra_ring_fill

Subset: `5-4`.
Mechanism: Unkept proxy try (no_proxy_rise).
Intervention: overrides `{"parameters_sam.json": {"extra_ring_segments": 2, "wrap_theta": true}}`.
Rationale: The proxy profile on the kept parent is edge-heavy and fill-poor (sc_fill 0.728 versus sc_edge 0.798, pq_ret 0.765), so the residual error being attacked here is under-fill rather than boundary misplacement, which is exactly the class of error the proud-dose, angle, ring-4 shift and mirror knobs could not reach — those all stayed flat at the 0.869 parent and are deliberately left untouched. Both proposed keys act on coverage only: extra_ring_segments 1 to 2 emits one additional ring at the segment boundaries so the seam-adjacent bands that currently fall short of the compact proxy's fill term are populated, and wrap_theta closes the circumferential wrap so the 0/2-pi junction no longer leaves a sliver of the lining unlabelled while leaving the radial proud cut (0.1 m radius, 6 mm residual) and the kept denoise band 3.72-3.85 untouched. This is a different signature from the three already-rejected tries on this subset, which all spent their budget on enhancing-stage distance tightening, designed-spacing snapping or uniform K pitch and either collapsed fill (0.778) or reproduced the parent exactly (0.87507), because none of them added mask coverage. Falsifier: if sc_fill does not move above 0.728 or pq_ret falls below 0.765 on the compact proxy, revert to the parent and treat extra ring emission plus theta wrapping as another flat knob on this family.
Applicability: Proxy refinement without ground truth on this subset.
Falsifier: Replaying this override set as the next parent.
