# Staggered tune experience

Status: distilled experience for family staggered. Development-step snapshot lives under `dikw/wisdom/development/`.

Scan: `data/scans/1-1.txt`.
Clusters: 41 kept treatments.

## A2-block on replay_dark_m1380_on_sol_pack_mask270_279

Mechanism: A2-block IoU is 0.891 on this arm. Of 2746 false negatives, 1079 are predicted Background. Of 6112 false positives, 3998 are ground-truth Background. Legal moves that match this swap: dark_lining_below (Most missed A2-block points are predicted Background on pred_ring 5, theta [15.0, 15.5); raise the dark cut so those lining points stay labelled.); ring_theta_split (Misses concentrate on pred_ring 5, theta [15.0, 15.5); adjust ring_theta_split so source lining on that ring is assigned to A2-block.); ring_label_shifts (Misses concentrate on pred_ring 5; shift that ring's labels so A2-block lands on the ground-truth band.).

Observable signature: Misses concentrate on pred_ring 5 (1598 of 8858). Largest theta band is [15.0, 15.5) with 2014 misses.

Intervention: Prefer these legal keys, not another mask_r_low/mask_r_high width tweak: dark_lining_below, ring_theta_split, ring_label_shifts.

Applicability: Development ground truth on this scan only. Selection still uses mean IoU. This note does not accept a released prior.

Predicted response: After `dark_lining_below`, A2-block IoU rises while the partner class does not fall by the same amount.

Falsifier: A2-block IoU does not rise, or Background IoU falls by as much as A2-block rises.

## K-block on replay_dark_m1380_on_sol_pack_mask270_279

Mechanism: K-block IoU is 0.898 on this arm. Of 12283 false negatives, 5685 are predicted B2-block. Of 3327 false positives, 1193 are ground-truth Background. Legal moves that match this swap: mirror_k_geometry (Missed K-block is mostly predicted B2-block on pred_ring 1, theta [8.0, 8.5); mirror_k_geometry changes K placement versus its neighbour.); ring_label_shifts (K misses concentrate on pred_ring 1, theta [8.0, 8.5); a ring assignment change repositions K without another mask-width tweak.).

Observable signature: Misses concentrate on pred_ring 1 (4913 of 15610). Largest theta band is [8.0, 8.5) with 4157 misses.

Intervention: Prefer these legal keys, not another mask_r_low/mask_r_high width tweak: mirror_k_geometry, ring_label_shifts.

Applicability: Development ground truth on this scan only. Selection still uses mean IoU. This note does not accept a released prior.

Predicted response: After `mirror_k_geometry`, K-block IoU rises while the partner class does not fall by the same amount.

Falsifier: K-block IoU does not rise, or B2-block falls by as much as K-block rises.

## replay_dark_m1380_on_sol_pack_mask270_279

Models: gemini, gpt.

Observable signature: First changed stage: 5. File `final.csv` differs from the parent. Changed rows: 2788. Label transitions: A2->background 763, A1->background 731, A3->background 502, B2->background 461, B1->background 226, K->background 105. Changed rings: ring 5=796, ring 6=470, ring 4=300, ring 8=289, ring 7=233, ring 2=220, ring 3=205, ring 9=114, ring 0=98, ring 1=63. r on changed points: p50=2.751276802674166, p10=2.7415506521588933, p90=2.7602374257318854. theta on changed points: p50=5.346891639759769, p10=1.9475903113967477, p90=15.305022309392198. intensity on changed points: p50=-1390.0, p10=-1398.0, p90=-1383.0.

Cloud features: {"intensity_floor": -1213.0, "joint_agreement": 0.7519066846119336, "lining_frac": 0.687064940830397, "low_intensity_frac": 0.08935611633248766, "proud_frac": 0.0118, "ring_coverage_min": 0.6524463864773185, "surface_support": 0.9427871155331151}.

Intervention: overrides `{"parameters_sam.json": {"dark_lining_below": -1380}}`.

Applicability: Kept arm on this scan. GT scores are omitted in this section.

Predicted response: Replaying the best arm full_sol_pack_mask270_279 with a slightly shallower dark lining cutoff of -1380 to cut out low-intensity noise, aiming to further lift the bottleneck A2-block and K-block classes.

Falsifier: Cloud signature stays after the intervention.

Mean IoU: **0.922**.

Class IoUs: {"A1-block": 0.945, "A2-block": 0.891, "A3-block": 0.922, "B1-block": 0.938, "B2-block": 0.939, "Background": 0.918, "K-block": 0.898}.


## full_sol_pack_mask270_279

Models: gemini, gpt, opus.

Observable signature: First changed stage: 1. File `unwrapped.csv` differs from the parent.

Cloud features: {"intensity_floor": -1213.0, "joint_agreement": 0.7548997772828507, "lining_frac": 0.6885108594295364, "low_intensity_frac": 0.09126852905707164, "proud_frac": 0.00984, "ring_coverage_min": 0.6542574598976599, "surface_support": 0.9423875225316498}.

Intervention: overrides `{"parameters_denoising.json": {"mask_r_high": 2.79, "mask_r_low": 2.7}, "parameters_sam.json": {"angle": 7.52, "dark_lining_below": -1400, "mirror_k_geometry": true, "proud_radius_m": 0.1, "proud_residual_mm": 6.0, "ring_label_shifts": {"2": 1}, "ring_theta_split": {"at_or_above_label": 1, "below_label": 2, "ring": 2, "source_label": 6, "theta": 12.4}}}`.

Applicability: Kept arm on this scan. GT scores are omitted in this section.

Predicted response: Testing a hybrid denoise mask of 2.70-2.79 on the best Sol pack configuration. This hybrid balances K-block and A2-block preservation from the 2.70 inner boundary with the Background spill reduction of the 2.79 outer boundary to cross 0.920 mIoU.

Falsifier: Cloud signature stays after the intervention.

Mean IoU: **0.921**.

Class IoUs: {"A1-block": 0.943, "A2-block": 0.887, "A3-block": 0.923, "B1-block": 0.938, "B2-block": 0.939, "Background": 0.917, "K-block": 0.898}.


## full_best_pack_mask270_278_angle755_dark1380_proud_r010_6mm

Models: gpt, opus.

Observable signature: First changed stage: 1. File `unwrapped.csv` differs from the parent.

Cloud features: {"intensity_floor": -1213.0, "joint_agreement": 0.752768361581921, "lining_frac": 0.6875156234927543, "low_intensity_frac": 0.08960380429944978, "proud_frac": 0.01112, "ring_coverage_min": 0.6705295113550119, "surface_support": 0.9460516965914285}.

Intervention: overrides `{"parameters_denoising.json": {"mask_r_high": 2.78, "mask_r_low": 2.7}, "parameters_sam.json": {"angle": 7.55, "dark_lining_below": -1380, "mirror_k_geometry": true, "proud_radius_m": 0.1, "proud_residual_mm": 6.0, "ring_label_shifts": {"2": 1}, "ring_theta_split": {"at_or_above_label": 1, "below_label": 2, "ring": 2, "source_label": 6, "theta": 12.4}}}`.

Applicability: Kept arm on this scan. GT scores are omitted in this section.

Predicted response: Best is 0.921 against the 0.95 target, with 21 full runs left, so I cannot stop. On this pack the following kinds no longer raise mean IoU: dark cut (-1350, -1370, -1390, -1400, -1430), proud radius and residual, ring-2 theta split at 12.0 and 12.8, the ring-5 split swap (0.911), angle (6.5, 7.58, 7.62), mask_theta, wrap_theta (0.407), segment_width (identical to the parent), and single-ring shifts on rings 0 and 3 to 9 (all collapsed). I also avoid the falsified moves: no ring-wide shift on pred_ring 5, mirror_k_geometry stays on, and no ring-1 K/B2 shift or split edits. A2 (0.884) and K (0.900) are still weakest. The later dark cut re-drops the A2 band on ring 5 at theta [15.0, 15.5), so only a stage 1-4 change can move it. The outer mask edge has been tried at 2.79 (0.921), 2.80 (0.919) and 2.81, but never tightened to 2.78 with angle 7.55 and dark -1380. The sol record measured 2.72-2.78 with a higher ring_coverage_min (0.70) than 2.70-2.79 (0.64). The inner edge stays at 2.70, where the best prior arm reached 0.922. Changing only mask_r_high isolates the outer edge. Predicted response: lining_r_residual stays near 0.00138, surface_support stays at or above 0.944, ring_coverage_min rises above 0.65, and A2-to-Background transitions on ring 5 do not rise. Falsifiers: A2 does not rise, Background falls as much as A2 rises, ring 2 edits spread to other rings, or mean IoU is at or below 0.921. If it fails, the mask_r outer edge is a Stop on both sides. Stage 1-4 noise is about 0.001, so any gain is small. Mean IoU is selection only.

Falsifier: Cloud signature stays after the intervention.

Mean IoU: **0.921**.

Class IoUs: {"A1-block": 0.945, "A2-block": 0.884, "A3-block": 0.919, "B1-block": 0.937, "B2-block": 0.94, "Background": 0.918, "K-block": 0.9}.


## replay_angle_7p55_dark_m1380_on_mask_wide_2p71_2p79

Models: gpt, opus.

Observable signature: First changed stage: 5. File `final.csv` differs from the parent. Changed rows: 2779. Label transitions: A2->background 732, A1->background 713, A3->background 494, B2->background 477, B1->background 243, K->background 120. Changed rings: ring 5=828, ring 6=432, ring 4=310, ring 8=286, ring 2=221, ring 7=219, ring 3=214, ring 9=115, ring 0=98, ring 1=56. r on changed points: p50=2.7500447425435106, p10=2.7407565394996563, p90=2.7613772626166675. theta on changed points: p50=5.505230527576096, p10=1.9552180668966024, p90=15.302021232912743. intensity on changed points: p50=-1390.0, p10=-1398.0, p90=-1383.0.

Cloud features: {"intensity_floor": -1213.0, "joint_agreement": 0.7601429230059935, "lining_frac": 0.6873823375960618, "low_intensity_frac": 0.08965286732090892, "proud_frac": 0.01048, "ring_coverage_min": 0.6498267166323857, "surface_support": 0.9481228699842538}.

Intervention: overrides `{"parameters_sam.json": {"angle": 7.55, "dark_lining_below": -1380}}`.

Applicability: Kept arm on this scan. GT scores are omitted in this section.

Predicted response: Best kept arm is 0.920 with 25 full runs left, so stopping is not allowed. The dark cut at -1350 and -1430 both lost against -1400, and a ring-2 theta split on both sides of 12.4 failed. A2 is still the weakest class at about 0.88, with misses on pred_ring 5, theta [15.0, 15.5). In the gemini record the dark cut -1380 plus angle 7.55 raised A2 to 0.891 on mask 2.70-2.79. That pairing has never been run on the mask 2.71-2.79 arm. I avoid the falsified moves: no ring-wide shift on ring 5, no mirror-off as the sole K fix, and no ring-1 edits. A ring 5 theta split would replace the working ring 2 split, because ring_theta_split takes a single entry, so I do not use it. Stage 5 resumes from the parent, so the artifact difference isolates the dark cut and angle. Prediction: A2-to-background transitions fall and A2 IoU rises, while Background IoU does not fall by as much. surface_support stays at or above 0.947 and ring_coverage_min stays at or above 0.651. Falsifiers: A2 does not rise, Background falls as much as A2 rises, or mean IoU is at or below 0.920. If it fails, the next arm is a full run with a ring 5 split built from this replay's stage-5 output.

Falsifier: Cloud signature stays after the intervention.

Mean IoU: **0.921**.

Class IoUs: {"A1-block": 0.946, "A2-block": 0.884, "A3-block": 0.918, "B1-block": 0.939, "B2-block": 0.938, "Background": 0.919, "K-block": 0.9}.


## full_gemini_pack_mask270_279_angle758_dark1380_proud_r010_6mm

Models: opus.

Observable signature: First changed stage: 1. File `unwrapped.csv` differs from the parent.

Cloud features: {"intensity_floor": -1213.0, "joint_agreement": 0.7512212142358689, "lining_frac": 0.6874642798983086, "low_intensity_frac": 0.08977193772589527, "proud_frac": 0.01064, "ring_coverage_min": 0.6553708798921893, "surface_support": 0.9472343366081781}.

Intervention: overrides `{"parameters_denoising.json": {"mask_r_high": 2.79, "mask_r_low": 2.7}, "parameters_sam.json": {"angle": 7.58, "dark_lining_below": -1380, "mirror_k_geometry": true, "proud_radius_m": 0.1, "proud_residual_mm": 6.0, "ring_label_shifts": {"2": 1}, "ring_theta_split": {"at_or_above_label": 1, "below_label": 2, "ring": 2, "source_label": 6, "theta": 12.4}}}`.

Applicability: Kept arm on this scan. GT scores are omitted in this section.

Predicted response: Best kept arm is 0.921 against the 0.95 target, with 25 full runs left, so I cannot stop. Stopped kinds on this pack: dark cut (-1350, -1370, -1400 and -1430), proud residual and radius, ring-2 theta split on both sides of 12.4, angle 6.5 and 7.62 on the 2.71-2.79 mask, wrap_theta 15.25 (fell to 0.407), mask_theta opening (identical to parent) and segment_width (identical). I also avoid the falsified moves: no ring-wide shift on ring 5, no mirror_k_geometry off as the sole K fix, and no ring-1 K/B2 edits. A2 (0.884-0.891) is still the weakest class, with misses on pred_ring 5 at theta [15.0, 15.5). The best prior arm (0.922) used mask 2.70-2.79, and the best kept arm uses 2.71-2.79. The inner edge 2.70 has not been combined with angle 7.55 and dark -1380 from stage 1 with a parent-matched comparison. Angle 7.58 sits between the two measured values 7.55 and 7.62, which were flat on the replay. Stage 1-4 noise is about 0.001, so a gain here would be small. Predicted response: A2-to-Background transitions on ring 5 fall and A2 rises toward 0.89, while Background IoU does not fall by as much. surface_support stays at or above 0.944 and ring_coverage_min stays at or above 0.64. Falsifiers: A2 does not rise, Background falls as much as A2 rises, ring 2 edits spread to other rings, or mean IoU is at or below 0.921. If it fails, the mask and angle kinds are a Stop and the next run changes a different early-stage key. Mean IoU is selection only.

Falsifier: Cloud signature stays after the intervention.

Mean IoU: **0.921**.

Class IoUs: {"A1-block": 0.945, "A2-block": 0.883, "A3-block": 0.921, "B1-block": 0.937, "B2-block": 0.939, "Background": 0.918, "K-block": 0.902}.


## interaction_grok_proud07_5_on_best_mask270_279

Models: gpt.

Observable signature: First changed stage: 1. File `unwrapped.csv` differs from the parent.

Cloud features: {"intensity_floor": -1213.0, "joint_agreement": 0.7505330490405118, "lining_frac": 0.6852290183623364, "low_intensity_frac": 0.08910205419266164, "proud_frac": 0.0082, "ring_coverage_min": 0.6720998531571218, "surface_support": 0.9460586157491888}.

Intervention: overrides `{"parameters_denoising.json": {"mask_r_high": 2.79, "mask_r_low": 2.7}, "parameters_sam.json": {"angle": 7.55, "dark_lining_below": -1380, "mirror_k_geometry": true, "proud_radius_m": 0.07, "proud_residual_mm": 5.0, "ring_label_shifts": {"2": 1}, "ring_theta_split": {"at_or_above_label": 1, "below_label": 2, "ring": 2, "source_label": 6, "theta": 12.4}}}`.

Applicability: Kept arm on this scan. GT scores are omitted in this section.

Predicted response: Best is 0.921 with 10 full runs left, so stopping is disallowed. Single-axis treatments are stopped. Test an unmeasured cross-stage interaction: Grok's 0.07 m/5 mm proud setting had slightly higher K, while the current mask, angle, and dark pack has the strongest overall score. Because proud drop precedes ring edits, this combination may preserve K points without losing the validated ring-2 correction. Reject if mean IoU does not exceed 0.921.

Falsifier: Cloud signature stays after the intervention.

Mean IoU: **0.920**.

Class IoUs: {"A1-block": 0.945, "A2-block": 0.889, "A3-block": 0.92, "B1-block": 0.936, "B2-block": 0.936, "Background": 0.915, "K-block": 0.897}.


## full_gemini_pack_mask270_279_angle755_dark1380_ring2_theta_split_free_proud_r010_5mm

Models: opus.

Observable signature: First changed stage: 1. File `unwrapped.csv` differs from the parent.

Cloud features: {"intensity_floor": -1213.0, "joint_agreement": 0.7444470699432892, "lining_frac": 0.6872848366288314, "low_intensity_frac": 0.0905831741765286, "proud_frac": 0.00996, "ring_coverage_min": 0.6348926401836454, "surface_support": 0.9443297039796621}.

Intervention: overrides `{"parameters_denoising.json": {"mask_r_high": 2.79, "mask_r_low": 2.7}, "parameters_sam.json": {"angle": 7.55, "dark_lining_below": -1390, "mirror_k_geometry": true, "proud_radius_m": 0.1, "proud_residual_mm": 6.0, "ring_label_shifts": {"2": 1}, "ring_theta_split": {"at_or_above_label": 1, "below_label": 2, "ring": 2, "source_label": 6, "theta": 12.4}}}`.

Applicability: Kept arm on this scan. GT scores are omitted in this section.

Predicted response: Best kept arm is 0.921 against the 0.95 target with 22 full runs left, so no stop. Stopped on this pack: dark cut (-1350, -1370, -1400, -1430), proud radius 0.07-0.12 and residual 5-7 mm, ring-2 theta split at 12.0 and 12.8, ring-5 split swap (0.911), angle 6.5, 7.58 and 7.62, mask_r edges (within about 0.001 noise, 2.70-2.80 gave 0.919), mask_theta, wrap_theta (0.407), segment_width, and shifts on rings 3, 4 and 6 (all collapsed). Falsified moves excluded: no ring-wide shift on pred_ring 5, mirror_k_geometry stays on, no ring-1 K/B2 edits. A2 (0.884) and K (0.900) remain weakest; the ring-5 split showed the later dark cut re-drops the A2 band at theta [15.0, 15.5), so only an earlier-stage change or a cut-order interaction can move it. The only untested joint on the 0.921 pack is the dark cut and the ring-2 theta split interacting at stage 5: the dark cut runs last and may remove ring-2 K/B1 lining that the split just reassigned. I rerun the 0.922 pack from stage 1 (mask 2.70-2.79, angle 7.55, dark -1380, proud 0.10 m at 6 mm) with the dark floor lowered to -1390, between the measured -1380 and -1400 values, and the same ring-2 shift and split. This is a small uncalibrated step; stage 1-4 noise is about 0.001, so the expected gain is small. Predicted response: A2-to-Background transitions on ring 5 fall slightly, A2 rises toward 0.888, Background IoU falls by less than A2 rises, surface_support stays at or above 0.944, ring_coverage_min stays at or above 0.64, ring 2 edits stay on ring 2. Falsifiers: A2 does not rise, Background falls as much as A2 rises, ring 2 edits spread to other rings, or mean IoU is at or below 0.921. If it fails, the dark kind is a Stop on both sides of -1380 and the next run changes a different early-stage key.

Falsifier: Cloud signature stays after the intervention.

Mean IoU: **0.920**.

Class IoUs: {"A1-block": 0.944, "A2-block": 0.881, "A3-block": 0.923, "B1-block": 0.938, "B2-block": 0.938, "Background": 0.915, "K-block": 0.9}.


## fullpack_dark_m1370_proud_r008

Models: opus.

Observable signature: First changed stage: None.

Cloud features: {"intensity_floor": null, "joint_agreement": null, "lining_frac": null, "low_intensity_frac": null, "proud_frac": null, "ring_coverage_min": null, "surface_support": null}.

Intervention: overrides `{"parameters_denoising.json": {"mask_r_high": 2.79, "mask_r_low": 2.7}, "parameters_sam.json": {"angle": 7.55, "dark_lining_below": -1370, "mirror_k_geometry": true, "proud_radius_m": 0.08, "proud_residual_mm": 6.0, "ring_label_shifts": {"2": 1}, "ring_theta_split": {"at_or_above_label": 1, "below_label": 2, "ring": 2, "source_label": 6, "theta": 12.4}}}`.

Applicability: Kept arm on this scan. GT scores are omitted in this section.

Predicted response: Co-scientist agreed try: full sol pack with dark_lining_below -1370.

Falsifier: Cloud signature stays after the intervention.

Mean IoU: **0.920**.

Class IoUs: {"A1-block": 0.945, "A2-block": 0.879, "A3-block": 0.92, "B1-block": 0.939, "B2-block": 0.938, "Background": 0.917, "K-block": 0.9}.


## r1_cs_fullpack_proud_r008_theta_cap_15p0

Models: opus.

Observable signature: First changed stage: None.

Cloud features: {"intensity_floor": null, "joint_agreement": null, "lining_frac": null, "low_intensity_frac": null, "proud_frac": null, "ring_coverage_min": null, "surface_support": null}.

Intervention: overrides `{"parameters_denoising.json": {"mask_r_high": 2.79, "mask_r_low": 2.7, "mask_theta_high": 15.0}, "parameters_sam.json": {"angle": 7.55, "dark_lining_below": -1380, "mirror_k_geometry": true, "proud_radius_m": 0.08, "proud_residual_mm": 6.0, "ring_label_shifts": {"2": 1}, "ring_theta_split": {"at_or_above_label": 1, "below_label": 2, "ring": 2, "source_label": 6, "theta": 12.4}}}`.

Applicability: Kept arm on this scan. GT scores are omitted in this section.

Predicted response: This is an unconventional branch on an untested key. A2-block is the weakest class at 0.891. Its errors are an A2 to Background swap: 3998 of 6112 false positives are ground-truth Background, and the largest error band is theta [15.0, 15.5), with 2014 of 8858 misses. The usual stage-5 fixes are blocked. A ring 5 theta split or label shift needs ring 5 label ids, and no record measures them. ring_theta_split also holds one split, which the ring 2 fix already uses. The proud residual, proud radius, and dark cut have all gone flat at 0.001 or less. mask_theta_high in parameters_denoising.json has never been set by any arm. Its only input is the measured band edge of 15.0, so it needs no invented label id. Capping theta at 15.0 removes the band where Background is labelled A2 before SAM runs. The cap is a sensitivity probe and not a calibrated correction. It also drops true lining above 15.0 on every ring, so its value depends on whether masked points score as Background. The rest of the full sol pack is restated because a parentless full run drops every key it is not given.

Falsifier: Cloud signature stays after the intervention.

Mean IoU: **0.920**.

Class IoUs: {"A1-block": 0.945, "A2-block": 0.884, "A3-block": 0.921, "B1-block": 0.937, "B2-block": 0.938, "Background": 0.918, "K-block": 0.895}.


## r1_cs_fullpack_reconstruct_proud_r008_noise_floor

Models: opus.

Observable signature: First changed stage: None.

Cloud features: {"intensity_floor": null, "joint_agreement": null, "lining_frac": null, "low_intensity_frac": null, "proud_frac": null, "ring_coverage_min": null, "surface_support": null}.

Intervention: overrides `{"parameters_denoising.json": {"mask_r_high": 2.79, "mask_r_low": 2.7}, "parameters_sam.json": {"angle": 7.55, "dark_lining_below": -1380, "mirror_k_geometry": true, "proud_radius_m": 0.08, "proud_residual_mm": 6.0, "ring_label_shifts": {"2": 1}, "ring_theta_split": {"at_or_above_label": 1, "below_label": 2, "ring": 2, "source_label": 6, "theta": 12.4}}}`.

Applicability: Kept arm on this scan. GT scores are omitted in this section.

Predicted response: The 0.922 best came from a stage-5 replay and has never been rebuilt as one parentless full run. Opus logs show stage 1-4 products are not deterministic: lining_frac 0.7004 vs 0.6998 and ring_coverage_min 0.647 vs 0.631 between repeats. The full-pack -1370 result of 0.920 cannot be read against 0.922 until full-run variance is measured. A faithful rebuild with r=0.08 gives that noise floor.

Falsifier: Cloud signature stays after the intervention.

Mean IoU: **0.920**.

Class IoUs: {"A1-block": 0.945, "A2-block": 0.884, "A3-block": 0.922, "B1-block": 0.938, "B2-block": 0.938, "Background": 0.916, "K-block": 0.899}.


## r3_cs_fullpack_proud_r008_segment_width_1100

Models: opus.

Observable signature: First changed stage: None.

Cloud features: {"intensity_floor": null, "joint_agreement": null, "lining_frac": null, "low_intensity_frac": null, "proud_frac": null, "ring_coverage_min": null, "surface_support": null}.

Intervention: overrides `{"parameters_denoising.json": {"mask_r_high": 2.79, "mask_r_low": 2.7}, "parameters_sam.json": {"angle": 7.55, "dark_lining_below": -1380, "mirror_k_geometry": true, "proud_radius_m": 0.08, "proud_residual_mm": 6.0, "ring_label_shifts": {"2": 1}, "ring_theta_split": {"at_or_above_label": 1, "below_label": 2, "ring": 2, "source_label": 6, "theta": 12.4}, "segment_width": 1100}}`.

Applicability: Kept arm on this scan. GT scores are omitted in this section.

Predicted response: wrap_theta true scored 0.405 (A3 0.009, B2 0.002, A2 0.174, Background 0.935), a multi-ring collapse, so the wrap_theta key is closed. Both remaining swaps sit at block edges along theta: A2/Background at [15.0, 15.5) on pred_ring 5 and K/B2 at [8.0, 8.5) on ring 1. That pattern fits segment boundaries placed slightly off scale. No arm on the current pack records segment_width. Grok a18 (width_1100) was flat on the 0.848 pack, but its knob record does not show the key, so this pack has no measurement. This is an uncalibrated probe below default.

Falsifier: Cloud signature stays after the intervention.

Mean IoU: **0.920**.

Class IoUs: {"A1-block": 0.944, "A2-block": 0.884, "A3-block": 0.919, "B1-block": 0.937, "B2-block": 0.938, "Background": 0.919, "K-block": 0.897}.


## interaction_proud_r007_6_on_best_mask270_279

Models: gpt.

Observable signature: First changed stage: 1. File `unwrapped.csv` differs from the parent.

Cloud features: {"intensity_floor": -1213.0, "joint_agreement": 0.7578623518687329, "lining_frac": 0.688413358462306, "low_intensity_frac": 0.08985610096211434, "proud_frac": 0.01124, "ring_coverage_min": 0.65148961695564, "surface_support": 0.9456308587761387}.

Intervention: overrides `{"parameters_denoising.json": {"mask_r_high": 2.79, "mask_r_low": 2.7}, "parameters_sam.json": {"angle": 7.55, "dark_lining_below": -1380, "mirror_k_geometry": true, "proud_radius_m": 0.07, "proud_residual_mm": 6.0, "ring_label_shifts": {"2": 1}, "ring_theta_split": {"at_or_above_label": 1, "below_label": 2, "ring": 2, "source_label": 6, "theta": 12.4}}}`.

Applicability: Kept arm on this scan. GT scores are omitted in this section.

Predicted response: A2 remains weakest. The 0.07 m/5 mm proud arm raised A2 from 0.884 to 0.889 but lost Background and K. Test the unmeasured proud interaction at 0.07 m/6 mm: the local radius may retain the A2 gain, while the less aggressive 6 mm threshold may restore Background and K. Keep all other best-pack controls fixed. Reject if mean IoU does not exceed 0.921.

Falsifier: Cloud signature stays after the intervention.

Mean IoU: **0.919**.

Class IoUs: {"A1-block": 0.944, "A2-block": 0.879, "A3-block": 0.92, "B1-block": 0.938, "B2-block": 0.939, "Background": 0.918, "K-block": 0.898}.


## replay_proud_r010_6mm_from_transfer_a45_pack

Models: grok, opus.

Observable signature: First changed stage: 5. File `final.csv` differs from the parent. Changed rows: 5348. Label transitions: background->B2 1466, background->B1 1052, background->K 606, background->A1 561, background->A3 561, background->A2 409, B1->background 221, B2->background 210. Changed rings: ring 5=2142, ring 6=1036, ring 4=705, ring 7=420, ring 3=312, ring 8=252, ring 2=187, ring 9=118, ring 1=111, ring 0=65. r on changed points: p50=2.7591574496186677, p10=2.754714842744156, p90=2.765140721127684. theta on changed points: p50=8.6042256205421, p10=4.110353926110087, p90=13.56184606603309. intensity on changed points: p50=-1139.0, p10=-1318.0, p90=-1015.0.

Cloud features: {"intensity_floor": -1213.0, "joint_agreement": 0.741275167785235, "lining_frac": 0.6892374490842689, "low_intensity_frac": 0.09166893658134295, "proud_frac": 0.0096, "ring_coverage_min": 0.6885070137296364, "surface_support": 0.9421269577073511}.

Intervention: overrides `{"parameters_sam.json": {"proud_radius_m": 0.1, "proud_residual_mm": 6.0}}`.

Applicability: Kept arm on this scan. GT scores are omitted in this section.

Predicted response: Mean IoU 0.917 is below the 0.92 target and 11 full runs remain, so I cannot stop. The dark cut is stopped: floor -1350 scored 0.916 against the 0.917 parent. The theta cut at 12.8 also scored 0.916, and I leave 12.0 for later. The proud cut is the one stage-5 lever not yet tried in this pack. Its stage-5 slot comes first, so the artifact difference against the parent isolates it. Grok evidence supports a small dose step: a41 (r 0.10, 6 mm) gave +0.001 over a34, and a43 gave +0.003 over a36 under the ring 2 shift. Here the transfer arm has proud_frac 0.00916 and surface_support 0.944. I widen the radius from 0.07 to 0.10 and the residual from 5 to 6 mm. I expect proud_frac to rise slightly and the changed rows to be few and near the surface, with ring_coverage_min staying at or above 0.688. This is an uncalibrated step in a pack that has not tested it, so I expect a gain of about 0.002 at most. Falsifiers: retained surface_support falls below 0.944, ring_coverage_min falls, lining-to-background transitions dominate, or mean IoU is at or below 0.917. Any of these closes the proud kind in this pack. Mean IoU is selection only. Sealed prediction: 0.919.

Falsifier: Cloud signature stays after the intervention.

Mean IoU: **0.919**.

Class IoUs: {"A1-block": 0.943, "A2-block": 0.876, "A3-block": 0.918, "B1-block": 0.938, "B2-block": 0.939, "Background": 0.919, "K-block": 0.899}.


## full_gemini_pack_mask270_279_angle755_dark1380_ring5_k_split_probe_free_theta_mask

Models: opus.

Observable signature: First changed stage: 1. File `unwrapped.csv` differs from the parent.

Cloud features: {"intensity_floor": -1213.0, "joint_agreement": 0.7471738106453132, "lining_frac": 0.6873989335053776, "low_intensity_frac": 0.08974425715973572, "proud_frac": 0.01016, "ring_coverage_min": 0.6655179345797076, "surface_support": 0.9440265935735718}.

Intervention: overrides `{"parameters_denoising.json": {"mask_r_high": 2.79, "mask_r_low": 2.7, "mask_theta_low": 0.3}, "parameters_sam.json": {"angle": 7.55, "dark_lining_below": -1380, "mirror_k_geometry": true, "proud_radius_m": 0.1, "proud_residual_mm": 6.0, "ring_label_shifts": {"2": 1}, "ring_theta_split": {"at_or_above_label": 1, "below_label": 2, "ring": 2, "source_label": 6, "theta": 12.4}}}`.

Applicability: Kept arm on this scan. GT scores are omitted in this section.

Predicted response: Best is 0.921 vs target 0.95 with 24 full runs left, so no stop. Stopped kinds on this pack: dark cut (-1350/-1370/-1400/-1430), proud residual and radius, ring-2 theta split at 12.0 and 12.8, ring-5 split swap (0.911), angle (6.5, 7.62), mask_r edges (about ±0.001 noise), wrap_theta (0.407), segment_width and mask_theta (identical to parent). Falsified moves avoided: no ring-wide ring 5 shift, no mirror off, no ring-1 K/B2 edits. Remaining weak classes: A2 0.884 and K 0.900. The grok/gemini 0.922 pack used mask 2.70-2.79, angle 7.55, dark -1380, and has only been run as a replay on the 2.71-2.79 mask or as unparented replicates (0.921). A clean full run from stage 1 at mask 2.70-2.79 with angle 7.55, dark -1380 and proud 0.10 m/6 mm, with the key set that earlier replicates showed lands at 0.921, gives no new evidence, so I change one early-stage control: the inner mask_theta_low edge only slightly inward to 0.3 to test whether sweep-start speckle is admitted as Background-adjacent A2 false positives (3998 of 6112 A2 false positives are ground-truth Background). This is an uncalibrated step; the current mask_theta values are not recorded. Predicted response: unwrapped.csv loses a few rows at theta below 0.3, A2 false positives fall, A2 IoU rises toward 0.89 while Background IoU does not fall as much, surface_support stays at or above 0.944, ring_coverage_min stays at or above 0.64, theta_breaks stays near 0.0065. Falsifiers: A2 does not rise, Background falls as much as A2 rises, theta_breaks or lining_r_residual rises, ring 2 edits spread to other rings, or mean IoU is at or below 0.921. Any of these closes the theta-mask kind on both edges. Sealed prediction 0.922; expected gain is small.

Falsifier: Cloud signature stays after the intervention.

Mean IoU: **0.919**.

Class IoUs: {"A1-block": 0.944, "A2-block": 0.88, "A3-block": 0.918, "B1-block": 0.937, "B2-block": 0.938, "Background": 0.917, "K-block": 0.902}.


## r4_cs_fullpack_proud_r008_theta_low_0p5

Models: opus.

Observable signature: First changed stage: None.

Cloud features: {"intensity_floor": null, "joint_agreement": null, "lining_frac": null, "low_intensity_frac": null, "proud_frac": null, "ring_coverage_min": null, "surface_support": null}.

Intervention: overrides `{"parameters_denoising.json": {"mask_r_high": 2.79, "mask_r_low": 2.7, "mask_theta_low": 0.5}, "parameters_sam.json": {"angle": 7.55, "dark_lining_below": -1380, "mirror_k_geometry": true, "proud_radius_m": 0.08, "proud_residual_mm": 6.0, "ring_label_shifts": {"2": 1}, "ring_theta_split": {"at_or_above_label": 1, "below_label": 2, "ring": 2, "source_label": 6, "theta": 12.4}}}`.

Applicability: Kept arm on this scan. GT scores are omitted in this section.

Predicted response: mask_theta_high 15.0 was inert: mean IoU 0.920, A2 0.884, Background 0.918, the same as the rebuild. mask_theta_low has never been set. If the A2/Background band at [15.0, 15.5) on pred_ring 5 maps to theta near 0 in another frame, capping the low end at 0.5 would move A2 and Background where the high cap did not.

Falsifier: Cloud signature stays after the intervention.

Mean IoU: **0.919**.

Class IoUs: {"A1-block": 0.943, "A2-block": 0.881, "A3-block": 0.919, "B1-block": 0.938, "B2-block": 0.939, "Background": 0.918, "K-block": 0.898}.


## full_transfer_grok_a45_pack_mask272_278_ring2_shift_theta_dark_m1400

Models: gpt, opus.

Observable signature: First changed stage: 1. File `unwrapped.csv` differs from the parent.

Cloud features: {"intensity_floor": -1213.0, "joint_agreement": 0.7381756756756757, "lining_frac": 0.687182668062106, "low_intensity_frac": 0.09121097405616234, "proud_frac": 0.00916, "ring_coverage_min": 0.6878220210262977, "surface_support": 0.9438421875660369}.

Intervention: overrides `{"parameters_denoising.json": {"mask_r_high": 2.78, "mask_r_low": 2.72}, "parameters_sam.json": {"angle": 7.52, "dark_lining_below": -1400, "mirror_k_geometry": true, "proud_radius_m": 0.07, "proud_residual_mm": 5.0, "ring_label_shifts": {"2": 1}, "ring_theta_split": {"at_or_above_label": 1, "below_label": 2, "ring": 2, "source_label": 6, "theta": 12.4}}}`.

Applicability: Kept arm on this scan. GT scores are omitted in this section.

Predicted response: Mean IoU 0.846 is below the 0.92 target. 12 full runs remain, so I cannot stop. A replay must start from an arm in this model's tune directory. The grok arms are not there, so this must be a full run.
Diagnosis. My earlier ring-phase, theta-split and dark-cut probes had no measured ring, cut or floor. They failed because the values were uncalibrated, not because the mechanisms were absent. The loaded grok record now supplies those measured values for this scan:
- a36 vs a13: the ring 2 label shift {2:1} raised mean IoU 0.849 to 0.888. That is a single-ring phase error (mechanism 3).
- a44: a theta split on ring 2 (source 6, theta 12.4, below 2, at or above 1) raised it to 0.898 (mechanism 4).
- a45: a dark floor of -1400 raised it to 0.917 (mechanism 5). My -1213 floor removed supported A2 and A3 lining. -1400 is a lower and gentler cut.
- a06: the narrow mid mask 2.72-2.78 gave +0.036 against a wide band. My 2.55-3.05 band never matched it.
- The angle is 7.52, which explains why my 45-60 probes cut ring coverage.

Treatment. Reproduce every legal key of the a45 pack. K_height, AB_height and template_scale are not legal keys, so they stay at the defaults. The grok record shows K_height 1120 against 1079.92 moved mean IoU by about 0.002 (a06 to a07).

Falsifier: Cloud signature stays after the intervention.

Mean IoU: **0.917**.

Class IoUs: {"A1-block": 0.942, "A2-block": 0.876, "A3-block": 0.917, "B1-block": 0.937, "B2-block": 0.937, "Background": 0.916, "K-block": 0.897}.


## a45_a44_intensity_m1400

Models: grok.

Observable signature: First changed stage: None.

Cloud features: {"intensity_floor": null, "joint_agreement": null, "lining_frac": null, "low_intensity_frac": null, "proud_frac": null, "ring_coverage_min": null, "surface_support": null}.

Intervention: overrides `{"parameters_sam.json": {"angle": 7.52, "dark_lining_below": -1400, "proud_radius_m": 0.07, "proud_residual_mm": 5.0, "ring_label_shifts": {"2": 1}, "ring_theta_split": {"at_or_above_label": 1, "below_label": 2, "ring": 2, "source_label": 6, "theta": 12.4}}}`.

Applicability: Kept arm on this scan. GT scores are omitted in this section.

Predicted response: Recorded cloud response.

Falsifier: Cloud signature stays after the intervention.

Mean IoU: **0.917**.

Class IoUs: {"A1-block": 0.939, "A2-block": 0.88, "A3-block": 0.921, "B1-block": 0.931, "B2-block": 0.935, "Background": 0.91, "K-block": 0.904}.


## full_gemini_pack_mask270_279_angle755_dark1380_ring2_split_theta_12p5

Models: opus.

Observable signature: First changed stage: 1. File `unwrapped.csv` differs from the parent.

Cloud features: {"intensity_floor": -1213.0, "joint_agreement": 0.7536706573300204, "lining_frac": 0.6882551787016398, "low_intensity_frac": 0.0895602689807126, "proud_frac": 0.01036, "ring_coverage_min": 0.7566324236449794, "surface_support": 0.9436900753833216}.

Intervention: overrides `{"parameters_denoising.json": {"mask_r_high": 2.79, "mask_r_low": 2.7}, "parameters_sam.json": {"angle": 7.55, "dark_lining_below": -1380, "mirror_k_geometry": true, "proud_radius_m": 0.1, "proud_residual_mm": 6.0, "ring_label_shifts": {"2": 1}, "ring_theta_split": {"at_or_above_label": 1, "below_label": 2, "ring": 2, "source_label": 6, "theta": 12.4}, "segment_width": 940}}`.

Applicability: Kept arm on this scan. GT scores are omitted in this section.

Predicted response: Best is 0.921 vs 0.95 target with 18 full runs left, so no stop. Falsified moves avoided: no ring-wide shift on pred_ring 5, mirror_k_geometry stays on, no ring-1 K/B2 label-shift or theta-split edits. Stops on this pack: dark floor (-1350..-1430), proud radius/residual, ring-2 split at 12.0/12.6/12.8, ring-5 split swap (0.911), angle, mask_theta, wrap_theta (any non-zero collapses), segment_width (trade A2 for K), single-ring shifts. A2 (0.884) misses sit on pred_ring 5 theta [15.0,15.5) and K (0.900) misses on pred_ring 1 theta [8.0,8.5); late stage-5 relabels are re-dropped by the dark cut, so only a stage 1-4 change can move them. Untested combination: the 0.922 prior_best stage 1-4 pack (mask 2.70-2.79, angle 7.58 between measured 7.55 and 7.62) with segment_width 940 applied from stage 1 rather than as a replay, so the segment boundary acts before stage 5 and the K loss seen in replay may not appear. Competing accounts: (a) replay at stage 5 only partly applies the narrower segment, so a full run keeps the A2 gain (about +0.008) with less K loss; (b) the trade-off is intrinsic and the result stays near 0.918-0.921. Predicted response under (a): A2 rises toward 0.890, K stays at or above 0.896, Background stays at or above 0.917, ring_coverage_min stays at or above 0.62, surface_support at or above 0.945. Falsifiers: K or Background falls as much as A2 rises, ring_coverage_min below 0.60, or mean IoU at or below 0.921. Stage 1-4 noise is about 0.001, so expected gain is small.

Falsifier: Cloud signature stays after the intervention.

Mean IoU: **0.917**.

Class IoUs: {"A1-block": 0.941, "A2-block": 0.883, "A3-block": 0.921, "B1-block": 0.931, "B2-block": 0.936, "Background": 0.916, "K-block": 0.895}.


## full_best_pack_mask270_279_angle755_dark1380_proud_r010_6mm_ring2_split_free_ring2_shift_only

Models: opus.

Observable signature: First changed stage: 1. File `unwrapped.csv` differs from the parent.

Cloud features: {"intensity_floor": -1213.0, "joint_agreement": 0.7545474468551392, "lining_frac": 0.6866521175861665, "low_intensity_frac": 0.08956240705200103, "proud_frac": 0.00988, "ring_coverage_min": 0.6515867656988521, "surface_support": 0.9440835412271817}.

Intervention: overrides `{"parameters_denoising.json": {"mask_r_high": 2.79, "mask_r_low": 2.7}, "parameters_sam.json": {"angle": 7.55, "dark_lining_below": -1380, "mirror_k_geometry": true, "proud_radius_m": 0.1, "proud_residual_mm": 6.0, "ring_label_shifts": {"2": 1}}}`.

Applicability: Kept arm on this scan. GT scores are omitted in this section.

Predicted response: Best 0.921 vs target 0.95 with 17 full runs left, so no stop. Stopped kinds on this pack: dark floor (-1350..-1430), proud radius/residual, ring-2 split at 12.0/12.6/12.8, ring-5 split swaps, angle, mask_theta, wrap_theta, segment_width and pairings, single-ring shifts on rings 0 and 3-9 in both signs, mask_r edge pairs (about +/-0.001 noise). Falsified moves excluded: no ring-wide ring_label_shifts on pred_ring 5, mirror_k_geometry stays on, no ring-1 K/B2 label-shift or theta-split edits. The ring-2 theta split at 12.4 has only been tested as bundled with the ring-2 shift. Its parent-matched contribution was +0.010 in grok (a36 to a44) but only on a weaker pack at angle 6.5-7.52 and with proud 0.07/5 mm. On the 0.921 pack its marginal effect is unmeasured, and K (0.900) misses sit near K/B1/B2 boundaries. Account (a): on this pack the split at 12.4 over-assigns K on ring 2 and removing it, while keeping the shift, recovers K/B1 rows. Account (b): the split still helps and removal loses about 0.008. This is a full run because ring_theta_split ownership is stage 5 but the clean unparented pack also re-measures the stage 1-4 baseline for the pack without the split, giving a parent-free reference. Predicted response under (a): K rises toward 0.903, B1 holds, lining_frac stays near 0.687, surface_support stays at or above 0.945, ring_coverage_min stays at or above 0.64. Falsifiers: K or B1 falls, A2 falls below 0.88, or mean IoU is at or below 0.921. Under (b) expect about 0.913. Mean IoU is selection only.

Falsifier: Cloud signature stays after the intervention.

Mean IoU: **0.911**.

Class IoUs: {"A1-block": 0.945, "A2-block": 0.884, "A3-block": 0.924, "B1-block": 0.917, "B2-block": 0.937, "Background": 0.916, "K-block": 0.858}.


## interaction_mirror_off_mask268_280_best_late_pack

Models: gpt.

Observable signature: First changed stage: 1. File `unwrapped.csv` differs from the parent.

Cloud features: {"intensity_floor": -1213.0, "joint_agreement": 0.8245394252026529, "lining_frac": 0.6916008102952723, "low_intensity_frac": 0.08914051749672862, "proud_frac": 0.00872, "ring_coverage_min": 0.8169381340191456, "surface_support": 0.94766466571931}.

Intervention: overrides `{"parameters_denoising.json": {"mask_r_high": 2.8, "mask_r_low": 2.68}, "parameters_sam.json": {"angle": 7.55, "dark_lining_below": -1380, "mirror_k_geometry": false, "proud_radius_m": 0.1, "proud_residual_mm": 6.0, "ring_label_shifts": {"2": 1}, "ring_theta_split": {"at_or_above_label": 1, "below_label": 2, "ring": 2, "source_label": 6, "theta": 12.4}}}`.

Applicability: Kept arm on this scan. GT scores are omitted in this section.

Predicted response: Mean IoU is 0.921 with 11 full runs left, so stopping is disallowed. Single-axis legal treatments are stopped. Test an unmeasured interaction: mirror off greatly raised ring coverage and joint agreement but harmed K, while the wider mask changed coverage under mirror on. Combine them to test whether recovered radial support offsets the mirror-off K loss. Reject if K and mean IoU remain below the best.

Falsifier: Cloud signature stays after the intervention.

Mean IoU: **0.908**.

Class IoUs: {"A1-block": 0.944, "A2-block": 0.876, "A3-block": 0.922, "B1-block": 0.931, "B2-block": 0.932, "Background": 0.929, "K-block": 0.822}.


## a44_a13_ring2_b2theta

Models: grok.

Observable signature: First changed stage: None.

Cloud features: {"intensity_floor": null, "joint_agreement": null, "lining_frac": null, "low_intensity_frac": null, "proud_frac": null, "ring_coverage_min": null, "surface_support": null}.

Intervention: overrides `{"parameters_sam.json": {"angle": 7.52, "proud_radius_m": 0.07, "proud_residual_mm": 5.0, "ring_label_shifts": {"2": 1}, "ring_theta_split": {"at_or_above_label": 1, "below_label": 2, "ring": 2, "source_label": 6, "theta": 12.4}}}`.

Applicability: Kept arm on this scan. GT scores are omitted in this section.

Predicted response: Recorded cloud response.

Falsifier: Cloud signature stays after the intervention.

Mean IoU: **0.898**.

Class IoUs: {"A1-block": 0.922, "A2-block": 0.806, "A3-block": 0.902, "B1-block": 0.933, "B2-block": 0.934, "Background": 0.887, "K-block": 0.901}.


## a43_ring2_shift_proud_r10_6mm

Models: grok.

Observable signature: First changed stage: None.

Cloud features: {"intensity_floor": null, "joint_agreement": null, "lining_frac": null, "low_intensity_frac": null, "proud_frac": null, "ring_coverage_min": null, "surface_support": null}.

Intervention: overrides `{"parameters_sam.json": {"proud_radius_m": 0.1, "proud_residual_mm": 6.0, "ring_label_shifts": {"2": 1}}}`.

Applicability: Kept arm on this scan. GT scores are omitted in this section.

Predicted response: Recorded cloud response.

Falsifier: Cloud signature stays after the intervention.

Mean IoU: **0.891**.

Class IoUs: {"A1-block": 0.924, "A2-block": 0.802, "A3-block": 0.903, "B1-block": 0.915, "B2-block": 0.939, "Background": 0.888, "K-block": 0.87}.


## a34_ring2_label_shift

Models: grok, opus.

Observable signature: First changed stage: None.

Cloud features: {"intensity_floor": null, "joint_agreement": null, "lining_frac": null, "low_intensity_frac": null, "proud_frac": null, "ring_coverage_min": null, "surface_support": null}.

Intervention: overrides `{}`.

Applicability: Kept arm on this scan. GT scores are omitted in this section.

Predicted response: Recorded cloud response.

Falsifier: Cloud signature stays after the intervention.

Mean IoU: **0.890**.

Class IoUs: {"A1-block": 0.922, "A2-block": 0.805, "A3-block": 0.903, "B1-block": 0.913, "B2-block": 0.935, "Background": 0.884, "K-block": 0.866}.


## a38_a34_proud_r10_5mm

Models: grok, opus.

Observable signature: First changed stage: None.

Cloud features: {"intensity_floor": null, "joint_agreement": null, "lining_frac": null, "low_intensity_frac": null, "proud_frac": null, "ring_coverage_min": null, "surface_support": null}.

Intervention: overrides `{"parameters_sam.json": {"proud_radius_m": 0.1, "proud_residual_mm": 5.0}}`.

Applicability: Kept arm on this scan. GT scores are omitted in this section.

Predicted response: Recorded cloud response.

Falsifier: Cloud signature stays after the intervention.

Mean IoU: **0.889**.

Class IoUs: {"A1-block": 0.921, "A2-block": 0.804, "A3-block": 0.902, "B1-block": 0.911, "B2-block": 0.934, "Background": 0.883, "K-block": 0.866}.


## a39_a34_proud_r15_5mm

Models: grok.

Observable signature: First changed stage: None.

Cloud features: {"intensity_floor": null, "joint_agreement": null, "lining_frac": null, "low_intensity_frac": null, "proud_frac": null, "ring_coverage_min": null, "surface_support": null}.

Intervention: overrides `{"parameters_sam.json": {"proud_radius_m": 0.15, "proud_residual_mm": 5.0}}`.

Applicability: Kept arm on this scan. GT scores are omitted in this section.

Predicted response: Recorded cloud response.

Falsifier: Cloud signature stays after the intervention.

Mean IoU: **0.887**.

Class IoUs: {"A1-block": 0.921, "A2-block": 0.802, "A3-block": 0.901, "B1-block": 0.907, "B2-block": 0.933, "Background": 0.879, "K-block": 0.863}.


## a40_a34_proud_r20_5mm

Models: grok.

Observable signature: First changed stage: None.

Cloud features: {"intensity_floor": null, "joint_agreement": null, "lining_frac": null, "low_intensity_frac": null, "proud_frac": null, "ring_coverage_min": null, "surface_support": null}.

Intervention: overrides `{"parameters_sam.json": {"proud_radius_m": 0.2, "proud_residual_mm": 5.0}}`.

Applicability: Kept arm on this scan. GT scores are omitted in this section.

Predicted response: Recorded cloud response.

Falsifier: Cloud signature stays after the intervention.

Mean IoU: **0.884**.

Class IoUs: {"A1-block": 0.92, "A2-block": 0.799, "A3-block": 0.901, "B1-block": 0.902, "B2-block": 0.932, "Background": 0.873, "K-block": 0.859}.


## a42_a34_proud_r07_4mm

Models: grok.

Observable signature: First changed stage: None.

Cloud features: {"intensity_floor": null, "joint_agreement": null, "lining_frac": null, "low_intensity_frac": null, "proud_frac": null, "ring_coverage_min": null, "surface_support": null}.

Intervention: overrides `{"parameters_sam.json": {"proud_radius_m": 0.07, "proud_residual_mm": 4.0}}`.

Applicability: Kept arm on this scan. GT scores are omitted in this section.

Predicted response: Recorded cloud response.

Falsifier: Cloud signature stays after the intervention.

Mean IoU: **0.882**.

Class IoUs: {"A1-block": 0.916, "A2-block": 0.802, "A3-block": 0.897, "B1-block": 0.904, "B2-block": 0.925, "Background": 0.87, "K-block": 0.859}.


## ring2_shift_plus2_on_best_pack

Models: gpt.

Observable signature: First changed stage: 1. File `unwrapped.csv` differs from the parent.

Cloud features: {"intensity_floor": -1213.0, "joint_agreement": 0.7477797513321492, "lining_frac": 0.6875877119738448, "low_intensity_frac": 0.08962458053533083, "proud_frac": 0.01112, "ring_coverage_min": 0.6414303398604546, "surface_support": 0.9465430982269533}.

Intervention: overrides `{"parameters_denoising.json": {"mask_r_high": 2.8, "mask_r_low": 2.69}, "parameters_sam.json": {"angle": 7.55, "dark_lining_below": -1380, "mirror_k_geometry": true, "proud_radius_m": 0.1, "proud_residual_mm": 6.0, "ring_label_shifts": {"2": 2}, "ring_theta_split": {"at_or_above_label": 1, "below_label": 2, "ring": 2, "source_label": 6, "theta": 12.4}}}`.

Applicability: Kept arm on this scan. GT scores are omitted in this section.

Predicted response: Best is 0.921 and two full runs remain, so stopping is not allowed. Mask, dark, angle, mirror, proud, and theta doses are stopped. Ring-2 phase remains open because the measured +1 shift produced the largest prior gain, but its adjacent +2 dose has not been tested. Keep the best pack fixed and test whether +1 under-corrects ring 2. Reject +2 if mean IoU does not exceed 0.921 or ring coverage declines.

Falsifier: Cloud signature stays after the intervention.

Mean IoU: **0.867**.

Class IoUs: {"A1-block": 0.861, "A2-block": 0.683, "A3-block": 0.877, "B1-block": 0.926, "B2-block": 0.928, "Background": 0.917, "K-block": 0.88}.


## full_mirror_k_proud5_r005_denoise_2p55_3p05_replicate_outer_edge

Models: opus.

Observable signature: First changed stage: 1. File `unwrapped.csv` differs from the parent.

Cloud features: {"intensity_floor": -1213.0, "joint_agreement": 0.7633000831255196, "lining_frac": 0.7005745296356264, "low_intensity_frac": 0.1077449701592641, "proud_frac": 0.01132, "ring_coverage_min": 0.6884915339679151, "surface_support": 0.9349973868073004}.

Intervention: overrides `{"parameters_denoising.json": {"mask_r_high": 3.05, "mask_r_low": 2.55}, "parameters_sam.json": {"mirror_k_geometry": true, "proud_radius_m": 0.05, "proud_residual_mm": 5}}`.

Applicability: Kept arm on this scan. GT scores are omitted in this section.

Predicted response: Mean IoU 0.846 is below 0.9 with 11 full runs left, so I cannot stop. The noise-floor repeat of the best pack falsified determinism. Stage 1-4 products differed from the parent: lining_frac 0.7004 against 0.6998, ring_coverage_min 0.647 against 0.631, joint_agreement 0.769 against 0.772, and mean IoU 0.845 against 0.846. The 0.001-scale closures of mechanism 1 (outer edge 3.15 and 3.25 against 3.05) and mechanism 2 (radius 0.05 against 0.10) are therefore unresolved, and a replicated comparison is needed. No record holds a ring-wise class order or an independent theta joint, so a page-conformant phase or split would need invented values, and I write neither. The dark cut met the mechanism 5 falsifier in both orientations. Angle shows no multi-ring dump signature in the best arm, so mechanism 6 does not apply as the page states it. This arm repeats the best pack (mirror on, 5 mm at 0.05 m) with the outer edge back at 3.05. It gives a second replicate on the low side of the outer-edge contrast. If it also differs by no more than about 0.002 mean IoU and about 0.02 ring_coverage_min from the 3.15 replicates, the outer edge is closed under replication. Page responses for mechanism 1: lining_r_residual stays near 0.0014, surface_support stays at or above 0.937, and ring_coverage_min stays within the noise band of about 0.63-0.65. Falsifiers: lining_r_residual rises or surface_support falls. I expect 0.9 to remain unreached with the available controls. That is an observed plateau, not a proved ceiling.

Falsifier: Cloud signature stays after the intervention.

Mean IoU: **0.846**.

Class IoUs: {"A1-block": 0.832, "A2-block": 0.715, "A3-block": 0.871, "B1-block": 0.867, "B2-block": 0.903, "Background": 0.889, "K-block": 0.846}.


## replay_proud_radius_0p05_from_mirror_k_proud5_denoise_outer_only_2p55_3p15

Models: opus.

Observable signature: First changed stage: 5. File `final.csv` differs from the parent. Changed rows: 7756. Label transitions: background->B2 2029, background->B1 1746, background->K 899, background->A3 767, background->A1 707, background->A2 413, A2->background 294, A3->background 246. Changed rings: ring 5=2502, ring 6=1824, ring 4=1064, ring 3=643, ring 7=573, ring 2=383, ring 8=312, ring 1=234, ring 9=151, ring 0=70. r on changed points: p50=2.760466995053939, p10=2.753435414884353, p90=2.7686304483386026. theta on changed points: p50=8.574316981633828, p10=4.353407018355584, p90=14.638865322458761. intensity on changed points: p50=-1170.0, p10=-1447.0, p90=-1036.0.

Cloud features: {"intensity_floor": -1213.0, "joint_agreement": 0.7724471830985915, "lining_frac": 0.6998069688297706, "low_intensity_frac": 0.10825370287203248, "proud_frac": 0.01348, "ring_coverage_min": 0.6311109895220639, "surface_support": 0.9391606971611685}.

Intervention: overrides `{"parameters_sam.json": {"proud_radius_m": 0.05, "proud_residual_mm": 5}}`.

Applicability: Kept arm on this scan. GT scores are omitted in this section.

Predicted response: Mean IoU is 0.845, below the 0.9 target, and 2 full runs remain, so I cannot stop. A replay costs no full run, so both full runs stay reserved.

Falsifier: Cloud signature stays after the intervention.

Mean IoU: **0.846**.

Class IoUs: {"A1-block": 0.828, "A2-block": 0.717, "A3-block": 0.868, "B1-block": 0.868, "B2-block": 0.906, "Background": 0.885, "K-block": 0.847}.


## full_mirror_k_proud5_denoise_outer_only_2p55_3p15

Models: opus.

Observable signature: First changed stage: 1. File `unwrapped.csv` differs from the parent.

Cloud features: {"intensity_floor": -1213.0, "joint_agreement": 0.7684069611780455, "lining_frac": 0.6970240422863769, "low_intensity_frac": 0.10755793189245175, "proud_frac": 0.00932, "ring_coverage_min": 0.6265696386069542, "surface_support": 0.9418761421198936}.

Intervention: overrides `{"parameters_denoising.json": {"mask_r_high": 3.15, "mask_r_low": 2.55}, "parameters_sam.json": {"mirror_k_geometry": true, "proud_radius_m": 0.1, "proud_residual_mm": 5}}`.

Applicability: Kept arm on this scan. GT scores are omitted in this section.

Predicted response: Mean IoU 0.844 is below 0.9 and 4 full runs remain, so I cannot stop. The angle-135 replay failed in the stage-5 script and produced no artifact, so it is not evidence.
Angle is a stopped kind. Values 0, 180 and 90 all scored below the 0.844 parent. Angle 90 rejected account (b): lining_frac was 0.556. The current angle is still unrecorded, so no page-stated sign flip can be written. I leave orientation unchanged.

Falsifier: Cloud signature stays after the intervention.

Mean IoU: **0.845**.

Class IoUs: {"A1-block": 0.828, "A2-block": 0.714, "A3-block": 0.868, "B1-block": 0.867, "B2-block": 0.907, "Background": 0.885, "K-block": 0.847}.


## full_mirror_k_proud5_r005_denoise_outer_2p55_3p25

Models: opus.

Observable signature: First changed stage: 1. File `unwrapped.csv` differs from the parent.

Cloud features: {"intensity_floor": -1213.0, "joint_agreement": 0.7634657836644592, "lining_frac": 0.6999127677516588, "low_intensity_frac": 0.10793798284184054, "proud_frac": 0.01284, "ring_coverage_min": 0.6360354899151328, "surface_support": 0.939134326544464}.

Intervention: overrides `{"parameters_denoising.json": {"mask_r_high": 3.25, "mask_r_low": 2.55}, "parameters_sam.json": {"mirror_k_geometry": true, "proud_radius_m": 0.05, "proud_residual_mm": 5}}`.

Applicability: Kept arm on this scan. GT scores are omitted in this section.

Predicted response: Mean IoU 0.846 is below 0.9 with 2 full runs left, so I cannot stop. Stopped kinds: dark cut, ring phase, theta split, angle (0, 180, 90, 45), proud residual dose, and proud radius (flat under mirror off). No record holds a ring-wise class order, a fitted joint or the current angle, so I write none. Outer-edge widening (mechanism 1) raised mean IoU (0.844 to 0.845), so the stop rule does not cover it. Its applicability is weak: lining_frac is about 0.70, not clearly low. lining_r_residual stays near 0.0014, which fits the signature. This run keeps the best pack: mirror on, 5 mm at 0.05 m, mask_r_low 2.55. It moves only mask_r_high from 3.15 to 3.25, so the stage 1-6 artifact difference against the best arm isolates the outer edge. The value is an uncalibrated dose step, not the page reference band. Predicted responses: lining_frac at or above 0.700; lining_r_residual near 0.0014; surface_support at or above 0.939; ring_coverage_min at or above 0.631; proud_frac not above about 0.016. Falsifiers: lining_r_residual rises, surface_support falls, or ring_coverage_min falls. Mean IoU at or below 0.846 closes outer widening. I expect 0.9 to stay unreached with these controls. That is an observed limit, not a proved ceiling.

Falsifier: Cloud signature stays after the intervention.

Mean IoU: **0.845**.

Class IoUs: {"A1-block": 0.829, "A2-block": 0.71, "A3-block": 0.864, "B1-block": 0.868, "B2-block": 0.907, "Background": 0.885, "K-block": 0.85}.


## full_repeat_best_pack_mirror_k_proud5_r005_denoise_2p55_3p15_noise_floor

Models: opus.

Observable signature: First changed stage: 1. File `unwrapped.csv` differs from the parent.

Cloud features: {"intensity_floor": -1213.0, "joint_agreement": 0.7689359783588818, "lining_frac": 0.7003593014366871, "low_intensity_frac": 0.10858967893763657, "proud_frac": 0.0118, "ring_coverage_min": 0.6473341929696698, "surface_support": 0.9374462668363913}.

Intervention: overrides `{"parameters_denoising.json": {"mask_r_high": 3.15, "mask_r_low": 2.55}, "parameters_sam.json": {"mirror_k_geometry": true, "proud_radius_m": 0.05, "proud_residual_mm": 5}}`.

Applicability: Kept arm on this scan. GT scores are omitted in this section.

Predicted response: Mean IoU is 0.846, below the 0.9 target, and 12 full runs remain, so stopping is not allowed. This arm is a diagnostic, not a treatment.

Falsifier: Cloud signature stays after the intervention.

Mean IoU: **0.845**.

Class IoUs: {"A1-block": 0.829, "A2-block": 0.71, "A3-block": 0.868, "B1-block": 0.869, "B2-block": 0.905, "Background": 0.884, "K-block": 0.85}.


## full_mirror_k_proud5_denoise_band_2p55_3p05

Models: opus.

Observable signature: First changed stage: 1. File `unwrapped.csv` differs from the parent.

Cloud features: {"intensity_floor": -1213.0, "joint_agreement": 0.7609819121447028, "lining_frac": 0.6971894827573688, "low_intensity_frac": 0.10759191883425785, "proud_frac": 0.01056, "ring_coverage_min": 0.6415025013425285, "surface_support": 0.9389620407777665}.

Intervention: overrides `{"parameters_denoising.json": {"mask_r_high": 3.05, "mask_r_low": 2.55}, "parameters_sam.json": {"mirror_k_geometry": true, "proud_radius_m": 0.1, "proud_residual_mm": 5}}`.

Applicability: Kept arm on this scan. GT scores are omitted in this section.

Predicted response: Mean IoU 0.813 is below the 0.9 target and 9 full runs remain, so stopping is not allowed. Closed kinds: proud (3 mm gave 0.768 against 0.784; 7 mm gave 0.813 against 0.813), ring phase (0.789 and 0.802 against 0.813), the theta-split probe (no gain, and joint_agreement stayed at 0.767), and the K mirror (page-falsified: ring_coverage_min fell from 0.572 to 0.528). The dark cut stays blocked. Its key needs the arm's quality intensity_floor, but no quality record contains one, and floors 60, 10 and 0 all collapsed the lining. Mechanism 1 (radial filtering) is the one page mechanism never tested with its correct key: mask_r_low and mask_r_high in parameters_denoising.json. Its applicability is unconfirmed. lining_r_residual is small (0.0014), which fits the signature. lining_frac (0.70) and ring_coverage_min (0.53) are only moderately low, and the current band values are not recorded. The band 2.55 to 3.05 m is an uncalibrated probe. It assumes the keys are absolute radii in metres around a 2.75 m inner and 3.1 m outer lining. It is not the page's reference value. The arm keeps the mirror and the 5 mm cut at 0.10 m, so the stage 1-6 artifact difference against full_mirror_k_geometry_proud5mm isolates the denoise band. Predicted responses: lining_frac rises above 0.703; lining_r_residual stays near 0.0014; surface_support stays at or above 0.928; proud_frac does not jump; ring_coverage_min stays at or above 0.528. Falsifiers: lining_r_residual rises or surface_support falls. A lining collapse would instead indicate a units or band mismatch, which does not test the mechanism. Sealed prediction 0.80, because the dose is unknown and the band may be narrower than the current pack.

Falsifier: Cloud signature stays after the intervention.

Mean IoU: **0.844**.

Class IoUs: {"A1-block": 0.829, "A2-block": 0.715, "A3-block": 0.867, "B1-block": 0.864, "B2-block": 0.904, "Background": 0.885, "K-block": 0.842}.


## full_mirror_off_proud5_denoise_band_2p55_3p05

Models: opus.

Observable signature: First changed stage: 1. File `unwrapped.csv` differs from the parent.

Cloud features: {"intensity_floor": -1214.0, "joint_agreement": 0.8291229066136815, "lining_frac": 0.7018270021668034, "low_intensity_frac": 0.10438033390652007, "proud_frac": 0.0088, "ring_coverage_min": 0.8670734446357715, "surface_support": 0.9420285785437017}.

Intervention: overrides `{"parameters_denoising.json": {"mask_r_high": 3.05, "mask_r_low": 2.55}, "parameters_sam.json": {"mirror_k_geometry": false, "proud_radius_m": 0.1, "proud_residual_mm": 5}}`.

Applicability: Kept arm on this scan. GT scores are omitted in this section.

Predicted response: Mean IoU 0.844 is below 0.9 and 6 full runs remain, so stopping is not allowed. Closed kinds: proud (3 mm and 7 mm both failed to beat their parents), dark cut (the page-conformant floor of -1213 scored 0.764 against 0.844), denoise (the 2.45-3.15 widening scored 0.839 against 0.844), ring phase and theta split (no recorded ring id or theta cut, and the uncalibrated probes gave no gain), and the angle=0 probe (0.29, which shows the default angle is far better than 0). The remaining open control in mechanism 6 is the K mirror. It met the page falsifier in the old pack: ring_coverage_min fell from 0.572 to 0.528 and joint_agreement fell from 0.826 to 0.767, yet it raised mean IoU from 0.799 to 0.813. It has never been tested under the new denoise band. This run turns the mirror off and keeps the 5 mm proud cut at 0.10 m and the 2.55-3.05 band. The stage 1-6 artifact difference against full_mirror_k_proud5_denoise_band_2p55_3p05 then isolates the mirror. Support for dropping the mirror requires ring_coverage_min at or above 0.642, joint_agreement above 0.761, surface_support at or above 0.939, lining_r_residual near 0.0014 and K IoU at or above 0.842. Falsifiers: ring_coverage_min falls, surface_support falls, or K IoU falls. Mean IoU at or below 0.844 means the mirror helps in this pack, so the kind is closed and the next run tests a different mechanism. Sealed prediction: 0.83, because the mirror gained about 0.014 mean IoU in the old pack and probably still helps.

Falsifier: Cloud signature stays after the intervention.

Mean IoU: **0.835**.

Class IoUs: {"A1-block": 0.83, "A2-block": 0.712, "A3-block": 0.868, "B1-block": 0.862, "B2-block": 0.898, "Background": 0.9, "K-block": 0.772}.


## full_mirror_off_proud5_denoise_outer_only_2p55_3p15

Models: opus.

Observable signature: First changed stage: 1. File `unwrapped.csv` differs from the parent.

Cloud features: {"intensity_floor": -1213.0, "joint_agreement": 0.83136725412166, "lining_frac": 0.7022284157233794, "low_intensity_frac": 0.10693878334774713, "proud_frac": 0.01068, "ring_coverage_min": 0.8500743642761273, "surface_support": 0.9437898948839277}.

Intervention: overrides `{"parameters_denoising.json": {"mask_r_high": 3.15, "mask_r_low": 2.55}, "parameters_sam.json": {"mirror_k_geometry": false, "proud_radius_m": 0.1, "proud_residual_mm": 5}}`.

Applicability: Kept arm on this scan. GT scores are omitted in this section.

Predicted response: Mean IoU is 0.845, below 0.9, and 3 full runs remain, so I cannot stop. Most kinds are stopped by repeat failure: proud dose (3, 7 and 1000 mm), dark cut (page floors -1213 and -1214; it removed supported A2/A3 lining), ring phase (4 probes), theta split (2 probes) and angle (0, 180, 90). No record holds a ring-wise class order, a fitted theta joint, the current angle or a frame key. Writing a page-conformant phase, split or sign flip would therefore invent evidence. The open question is the K mirror (mechanism 6). Mirror off met every page response: ring_coverage_min rose from 0.642 to 0.867 and joint_agreement from 0.761 to 0.829. Mirror on scores higher on mean IoU only through K, which is selection only. The outer-only band (mechanism 1) is the only denoise dose not yet tested under mirror off. This arm keeps proud 5 mm at 0.10 m and the 2.55-3.15 band, with the mirror off. Against full_mirror_off_proud5_denoise_band_2p55_3p05, the artifact difference isolates the outer edge. Against full_mirror_k_proud5_denoise_outer_only_2p55_3p15, it isolates the mirror under the best band. This tests whether the two mechanisms combine independently. Predicted responses: lining_frac at or above 0.702, lining_r_residual near 0.0014, surface_support at or above 0.942, ring_coverage_min at or above 0.859, and joint_agreement at or above 0.829. Falsifiers: ring_coverage_min or surface_support falls, or lining_r_residual rises. If mean IoU is at or below 0.835, outer widening is closed in both orientations. Sealed prediction: 0.837. I expect 0.9 stays unreached with these controls; that is an observed limit, not a proved ceiling.

Falsifier: Cloud signature stays after the intervention.

Mean IoU: **0.835**.

Class IoUs: {"A1-block": 0.831, "A2-block": 0.714, "A3-block": 0.868, "B1-block": 0.86, "B2-block": 0.897, "Background": 0.899, "K-block": 0.772}.


## full_mirror_off_proud5_r005_denoise_outer_2p55_3p25

Models: opus.

Observable signature: First changed stage: 1. File `unwrapped.csv` differs from the parent.

Cloud features: {"intensity_floor": -1213.0, "joint_agreement": 0.834332191780822, "lining_frac": 0.7052945099694738, "low_intensity_frac": 0.10821220657691263, "proud_frac": 0.01288, "ring_coverage_min": 0.8620896192864898, "surface_support": 0.9380994294597037}.

Intervention: overrides `{"parameters_denoising.json": {"mask_r_high": 3.25, "mask_r_low": 2.55}, "parameters_sam.json": {"mirror_k_geometry": false, "proud_radius_m": 0.05, "proud_residual_mm": 5}}`.

Applicability: Kept arm on this scan. GT scores are omitted in this section.

Predicted response: Mean IoU is 0.846, below 0.9, and 1 full run remains, so I cannot stop. Every page mechanism now has a repeat that failed to beat its parent, so each kind is a Stop for this experience. Denoise: inner edge 2.45 lost; outer 3.25 gave 0.845 against 0.846. Proud: residual 3, 7 and 1000 mm; radius 0.05 was flat under mirror off. Dark cut: page floors -1213 and -1214 failed in both orientations. Ring phase: 4 probes. Theta split: 2 probes. Angle: 0, 180, 90, 45 and 60 all lowered mean IoU. Angles 45 and 60 also cut ring_coverage_min, which meets the mechanism 6 falsifier. No record holds a ring-wise class order, a fitted theta joint, the current angle or a frame key. A page-conformant phase, split, sign flip or frame fix would therefore need invented values, and I write none. The one untested combination is the mechanism 6 orientation the page supports, mirror off, combined with the latest mechanism 1 and 2 doses: outer edge 3.25 and proud radius 0.05. Mirror off met every mechanism 6 response: ring_coverage_min about 0.85-0.87 against about 0.63, joint_agreement about 0.83 against about 0.77, and surface_support rose. Mirror on wins only through K IoU, which is a selection signal. This arm tests whether the doses combine independently under the page-supported orientation. Against full_mirror_k_proud5_r005_denoise_outer_2p55_3p25, the stage 1-6 artifact difference isolates the mirror. Against full_mirror_off_proud5_denoise_outer_only_2p55_3p15, it isolates the outer edge plus the radius. Predicted responses: lining_frac at or above 0.702; lining_r_residual near 0.0014; surface_support at or above 0.941; ring_coverage_min at or above 0.850; joint_agreement at or above 0.831; proud_frac not above about 0.014. Falsifiers: ring_coverage_min falls, surface_support falls, or lining_r_residual rises. Mean IoU at or below 0.835 rejects additive gains from these doses in this orientation. Sealed prediction: 0.836. I expect 0.9 to stay unreached with the available controls. That is an observed plateau under the stated conditions, not a proved ceiling. Measured per-ring class order or a recorded template angle would be the new evidence needed to go further.

Falsifier: Cloud signature stays after the intervention.

Mean IoU: **0.834**.

Class IoUs: {"A1-block": 0.829, "A2-block": 0.709, "A3-block": 0.87, "B1-block": 0.862, "B2-block": 0.898, "Background": 0.897, "K-block": 0.774}.


## dark_m1370_proud_r008_sol_pack

Models: opus.

Observable signature: First changed stage: None.

Cloud features: {"intensity_floor": null, "joint_agreement": null, "lining_frac": null, "low_intensity_frac": null, "proud_frac": null, "ring_coverage_min": null, "surface_support": null}.

Intervention: overrides `{"parameters_sam.json": {"dark_lining_below": -1370, "proud_radius_m": 0.08}}`.

Applicability: Kept arm on this scan. GT scores are omitted in this section.

Predicted response: Match the sol overrides: a single stage-5 dark-cut step to -1370 with the best proud radius 0.08 retained. This brackets the dark cutoff between -1380 (0.922) and -1350 (flat or slightly worse). Predicted response: A2 IoU rises about 0.002 or less and Background does not fall by as much as A2 rises. Falsifier: A2 does not rise, or Background IoU falls by as much as A2 rises. If mean IoU is at or below 0.922, the dark-cut kind is closed. The next run would then need a measured ring-5 label id before any ring_theta_split.

Falsifier: Cloud signature stays after the intervention.

Mean IoU: **0.818**.

Class IoUs: {"A1-block": 0.828, "A2-block": 0.736, "A3-block": 0.847, "B1-block": 0.867, "B2-block": 0.872, "Background": 0.859, "K-block": 0.716}.


## full_mirror_k_geometry_proud5mm

Models: opus.

Observable signature: First changed stage: 1. File `unwrapped.csv` differs from the parent.

Cloud features: {"intensity_floor": -1213.0, "joint_agreement": 0.7666741775574584, "lining_frac": 0.7032838118314312, "low_intensity_frac": 0.12051513868834905, "proud_frac": 0.01276, "ring_coverage_min": 0.5276836939241031, "surface_support": 0.9277215938504286}.

Intervention: overrides `{"parameters_sam.json": {"mirror_k_geometry": true, "proud_radius_m": 0.1, "proud_residual_mm": 5}}`.

Applicability: Kept arm on this scan. GT scores are omitted in this section.

Predicted response: The proud kind is stopped. The 3 mm replay scored 0.768, below its 0.784 parent. The 5 mm replay scored 0.799 but also missed two predicted responses of mechanism 2: ring_coverage_min fell from 0.593 to 0.572, and joint_agreement fell from 0.839 to 0.826. Retained surface_support rose, so the formal falsifier is not met, and the proud kind remains partly supported. Free replays of the other stage-5 mechanisms are blocked. A ring shift, theta split or dark cut needs a ring id, a theta cut or a supported-surface intensity floor, and the history records none of them. Inventing those values would invent evidence. low_intensity_frac is 0.120. That is near the roughly 0.10 a 10th-percentile floor would give, so a dark cut has weak applicability in any case. Mechanism 1 (radial filtering) is not shown: lining_frac is 0.71-0.73 and the denoise pack band is unknown. The page also says low ring_coverage_min alone is not enough. That leaves mechanism 6, template orientation. It is the only early-stage control with a known key (mirror_k_geometry), and it can produce the multi-ring early-stage evidence the replays cannot. Its applicability is weak, because no multi-ring dump has been observed. This is exploration with information value, not exploitation. The arm keeps the proud cut at 5 mm and 0.10 m, so the per-stage artifact difference against replay_proud_cut_5mm_r010 isolates the K mirror. Sealed prediction: mean IoU 0.78. I expect the current K orientation is probably correct, so a mirror would swap K geometry and lower K and its neighbours. Support for mechanism 6 requires all of the following: lining returns on several rings together, lining_frac rises above 0.706, ring_coverage_min rises above 0.572 or stays flat, surface_support stays at or above 0.928, and K IoU rises above 0.726. Mechanism 6 is rejected for this mirror control if ring_coverage_min falls, only one ring recovers, or K IoU falls. In that case the last full run goes to a different stage 1-4 control, and this run's stage artifacts supply the ring-wise class order and theta modes that ring-phase and theta-split replays need.

Falsifier: Cloud signature stays after the intervention.

Mean IoU: **0.813**.

Class IoUs: {"A1-block": 0.797, "A2-block": 0.636, "A3-block": 0.83, "B1-block": 0.88, "B2-block": 0.893, "Background": 0.84, "K-block": 0.811}.


## full_mirror_k_proud5_denoise_2p55_3p05_angle0_probe

Models: opus.

Observable signature: First changed stage: 1. File `unwrapped.csv` differs from the parent.

Cloud features: {"intensity_floor": -1213.0, "joint_agreement": 0.7894736842105263, "lining_frac": 0.19981837851742518, "low_intensity_frac": 0.10072231868710857, "proud_frac": 0.00428, "ring_coverage_min": 0.009047446268115168, "surface_support": 0.9427517668647009}.

Intervention: overrides `{"parameters_denoising.json": {"mask_r_high": 3.05, "mask_r_low": 2.55}, "parameters_sam.json": {"angle": 0.0, "mirror_k_geometry": true, "proud_radius_m": 0.1, "proud_residual_mm": 5}}`.

Applicability: Kept arm on this scan. GT scores are omitted in this section.

Predicted response: Mean IoU is 0.844, below the 0.9 target, with 7 full runs left, so stopping is not allowed.

Falsifier: Cloud signature stays after the intervention.

Mean IoU: **0.290**.

Class IoUs: {"A1-block": 0.0, "A2-block": 0.0, "A3-block": 0.448, "B1-block": 0.0, "B2-block": 0.336, "Background": 0.372, "K-block": 0.876}.


## full_mirror_k_proud5_dark_null0_defect_diagnostic

Models: opus.

Observable signature: First changed stage: 1. File `unwrapped.csv` differs from the parent.

Cloud features: {"intensity_floor": -1213.0, "joint_agreement": 1.0, "lining_frac": 2.0744886644753153e-06, "low_intensity_frac": 0.0, "proud_frac": 0.0, "ring_coverage_min": 0.0, "surface_support": 0.75}.

Intervention: overrides `{"parameters_sam.json": {"dark_lining_below": 0, "mirror_k_geometry": true, "proud_radius_m": 0.1, "proud_residual_mm": 5}}`.

Applicability: Kept arm on this scan. GT scores are omitted in this section.

Predicted response: Mean IoU is 0.813, below 0.9, with 1 full run left, so I cannot stop. Every mechanism with an allowed key is closed or blocked. Proud: 3 mm gave 0.768 against a 0.784 parent, and 7 mm gave 0.813 against a 0.813 parent. Ring phase: ring 0 phase 1 gave 0.789 and ring 1 phase 3 gave 0.802, so the kind is stopped. Theta split: the uncalibrated ring 2 A2 cut gave 0.813, equal to its parent. joint_agreement stayed at 0.767, which meets the page falsifier, and no independent joint was measured. Denoise (mechanism 1): the key is disallowed. Frame and angle sign: no key exists. Proxy disagreement: the K mirror raised mean IoU but met the mechanism 6 falsifier. ring_coverage_min fell from 0.572 to 0.528, so I record its causal support as unresolved. The one open anomaly is mechanism 5. The dark cut collapsed all lining at floors 60, 10 and 0. Floor 0 is the identity setting and should change nothing. The ring-shift null replay held at 0.813, so a generic stage-5 resume defect is unlikely. Two accounts remain. (A) The dark-cut code path itself drops all lining. (B) Only the replay path for the dark key fails, through missing intensity columns or bad state on resume. This full run reproduces the best arm (mirror, 5 mm at 0.10 m) from stage 1 and adds the null floor 0. It invents no floor and no ring. It separates A from B. If the result matches the parent (0.813, lining_frac about 0.703, surface_support about 0.928, ring_coverage_min about 0.528), account B is supported. Mechanism 5 would then need full-run testing in a future budget, and the earlier dark closures reflect a replay defect rather than page evidence. If lining collapses (lining_frac near 0, mean IoU near 0.044), account A is supported. In that case mechanism 5 is untestable until the code is fixed. Sealed prediction: account A is more likely, because the stage-5 resume worked for ring edits. Rejection of A: mean IoU within 0.002 of 0.813 with no label transitions. Rejection of B: lining collapse. This arm is a diagnostic, not a treatment. I expect it not to raise mean IoU. I state that the 0.9 target is not reached with the allowed controls on this scan.

Falsifier: Cloud signature stays after the intervention.

Mean IoU: **0.044**.

Class IoUs: {"A1-block": 0.0, "A2-block": 0.0, "A3-block": 0.0, "B1-block": 0.0, "B2-block": 0.0, "Background": 0.305, "K-block": 0.0}.

## outer_edge_2p86_fill_probe

Subset: `1-3`.
Mean IoU: **0.864**.
Intervention: overrides `{"parameters_denoising.json": {"mask_r_high": 2.86}}`.
Applicability: Stage-6 mIoU beat deployment on this subset.
Falsifier: Stage-6 mIoU does not beat deployment mIoU.

## proud_residual_22mm_on_dark1700_best

Subset: `1-5`.
Mean IoU: **0.903**.
Intervention: overrides `{"parameters_sam.json": {"proud_residual_mm": 22.0}}`.
Applicability: Stage-6 mIoU beat deployment on this subset.
Falsifier: Stage-6 mIoU does not beat deployment mIoU.

## fill_deep_dark_m1520_proud13

Subset: `2-2`.
Mean IoU: **0.867**.
Intervention: overrides `{"parameters_sam.json": {"dark_lining_below": -1520, "proud_residual_mm": 13.0}}`.
Applicability: Stage-6 mIoU beat deployment on this subset.
Falsifier: Stage-6 mIoU does not beat deployment mIoU.

## hough_gap_bridge_fill

Subset: `2-5`.
Mean IoU: **0.909**.
Intervention: overrides `{"parameters_detecting.json": {"maxLineGap_horizontal": 30, "maxLineGap_oblique": 55}}`.
Applicability: Stage-6 mIoU beat deployment on this subset.
Falsifier: Stage-6 mIoU does not beat deployment mIoU.

## ga_K_height_1060.0_template_scale_1.02

Subset: `1-2`.
Mean IoU: **0.780**.
Intervention: overrides `{"parameters_sam.json": {"K_height": 1060.0, "template_scale": 1.02}}`.
Applicability: Stage-6 mIoU beat deployment on this subset.
Falsifier: Stage-6 mIoU does not beat deployment mIoU.

## ga_mask_r_low_2.5

Subset: `1-3`.
Mean IoU: **0.867**.
Intervention: overrides `{"parameters_denoising.json": {"mask_r_low": 2.5}}`.
Applicability: Stage-6 mIoU beat deployment on this subset.
Falsifier: Stage-6 mIoU does not beat deployment mIoU.

## ga_maxLineGap_oblique_35

Subset: `2-2`.
Mean IoU: **0.845**.
Intervention: overrides `{"parameters_detecting.json": {"maxLineGap_oblique": 35}}`.
Applicability: Stage-6 mIoU beat deployment on this subset.
Falsifier: Stage-6 mIoU does not beat deployment mIoU.

## ga_maxLineGap_oblique_35 on 1-3

Subset: `1-3`.
Source subset: `2-2`.
Mean IoU: **0.868** (parent 0.865, delta +0.003).
Intervention: overrides `{"parameters_detecting.json": {"maxLineGap_oblique": 35}}`.
Applicability: Same-family transfer. This override raised stage-6 mIoU on `1-3` when applied to that subset's parent pack. Reuse on other subsets of this family.
Falsifier: Stage-6 mIoU on the target does not rise.

## fill_deep_dark_m1520_proud13 on 2-1

Subset: `2-1`.
Source subset: `2-2`.
Mean IoU: **0.852** (parent 0.849, delta +0.003).
Intervention: overrides `{"parameters_sam.json": {"dark_lining_below": -1520, "proud_residual_mm": 13.0}}`.
Applicability: Same-family transfer. This override raised stage-6 mIoU on `2-1` when applied to that subset's parent pack. Reuse on other subsets of this family.
Falsifier: Stage-6 mIoU on the target does not rise.

## ga_maxLineGap_oblique_35 on 2-3

Subset: `2-3`.
Source subset: `2-2`.
Mean IoU: **0.835** (parent 0.833, delta +0.002).
Intervention: overrides `{"parameters_detecting.json": {"maxLineGap_oblique": 35}}`.
Applicability: Same-family transfer. This override raised stage-6 mIoU on `2-3` when applied to that subset's parent pack. Reuse on other subsets of this family.
Falsifier: Stage-6 mIoU on the target does not rise.

## proud_residual_22mm_on_dark1700_best on 2-1

Subset: `2-1`.
Source subset: `1-5`.
Mean IoU: **0.850** (parent 0.849, delta +0.001).
Intervention: overrides `{"parameters_sam.json": {"proud_residual_mm": 22.0}}`.
Applicability: Same-family transfer. This override raised stage-6 mIoU on `2-1` when applied to that subset's parent pack. Reuse on other subsets of this family.
Falsifier: Stage-6 mIoU on the target does not rise.
