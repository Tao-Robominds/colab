# Staggered tune experience (opus)

Model: `opus`.
Scan: `data/scans/1-1.txt`.
Arms: `data/development/1-1/opus/tune`.

Other model experience pages were not modified.

## baseline_1_1_default

Quality measurement: {"features": {"intensity_contrast": 95.0, "lining_frac": 0.7277866346918814, "lining_r_residual": 0.0014720178889719993, "low_intensity_frac": 0.12779803150840727, "proud_frac": 0.0368, "ring_concentration": 0.34221354347500854, "theta_breaks": 0.010093293845684624}, "intensity_floor": -1213.0, "safeguards": {"joint_agreement": 0.8386755153911325, "ring_coverage_min": 0.5934944528360853, "surface_support": 0.9037894745843393}}.

Mechanism: No arm exists yet, so there is no parent for replay. This run uses the current parameter pack with no overrides. It measures the GT-free features of final.csv: lining fraction, background fraction, lining radius median, proud fraction, dark-lining fraction, ring-wise class order and per-class theta modes. Those measurements test which of the five prior mechanisms apply to this cloud before any treatment spends budget. Sealed prediction: about 0.60 mean IoU. This is a weak prior guess with no cloud evidence behind it. The prediction is rejected if the result falls outside 0.45-0.75. Mean IoU is used for selection only; the stage artifacts are the evidence. This uses 1 of the 3 full runs left. Later treatments should use replay from this arm where the override keys allow it.

Observable signature: First changed stage: 1. File `unwrapped.csv` differs from the parent.

Intervention: overrides `{}`.

Applicability: Kept arm on this scan.

Predicted response: No arm exists yet, so there is no parent for replay. This run uses the current parameter pack with no overrides. It measures the GT-free features of final.csv: lining fraction, background fraction, lining radius median, proud fraction, dark-lining fraction, ring-wise class order and per-class theta modes. Those measurements test which of the five prior mechanisms apply to this cloud before any treatment spends budget. Sealed prediction: about 0.60 mean IoU. This is a weak prior guess with no cloud evidence behind it. The prediction is rejected if the result falls outside 0.45-0.75. Mean IoU is used for selection only; the stage artifacts are the evidence. This uses 1 of the 3 full runs left. Later treatments should use replay from this arm where the override keys allow it.

Falsifier: Signature stays after the intervention.

## full_mirror_k_geometry_proud5mm

Quality measurement: {"features": {"intensity_contrast": 97.0, "lining_frac": 0.7032838118314312, "lining_r_residual": 0.001422615058295662, "low_intensity_frac": 0.12051513868834905, "proud_frac": 0.01276, "ring_concentration": 0.3387118237166534, "theta_breaks": 0.006545423439341269}, "intensity_floor": -1213.0, "safeguards": {"joint_agreement": 0.7666741775574584, "ring_coverage_min": 0.5276836939241031, "surface_support": 0.9277215938504286}}.

Mechanism: The proud kind is stopped. The 3 mm replay scored 0.768, below its 0.784 parent. The 5 mm replay scored 0.799 but also missed two predicted responses of mechanism 2: ring_coverage_min fell from 0.593 to 0.572, and joint_agreement fell from 0.839 to 0.826. Retained surface_support rose, so the formal falsifier is not met, and the proud kind remains partly supported. Free replays of the other stage-5 mechanisms are blocked. A ring shift, theta split or dark cut needs a ring id, a theta cut or a supported-surface intensity floor, and the history records none of them. Inventing those values would invent evidence. low_intensity_frac is 0.120. That is near the roughly 0.10 a 10th-percentile floor would give, so a dark cut has weak applicability in any case. Mechanism 1 (radial filtering) is not shown: lining_frac is 0.71-0.73 and the denoise pack band is unknown. The page also says low ring_coverage_min alone is not enough. That leaves mechanism 6, template orientation. It is the only early-stage control with a known key (mirror_k_geometry), and it can produce the multi-ring early-stage evidence the replays cannot. Its applicability is weak, because no multi-ring dump has been observed. This is exploration with information value, not exploitation. The arm keeps the proud cut at 5 mm and 0.10 m, so the per-stage artifact difference against replay_proud_cut_5mm_r010 isolates the K mirror. Sealed prediction: mean IoU 0.78. I expect the current K orientation is probably correct, so a mirror would swap K geometry and lower K and its neighbours. Support for mechanism 6 requires all of the following: lining returns on several rings together, lining_frac rises above 0.706, ring_coverage_min rises above 0.572 or stays flat, surface_support stays at or above 0.928, and K IoU rises above 0.726. Mechanism 6 is rejected for this mirror control if ring_coverage_min falls, only one ring recovers, or K IoU falls. In that case the last full run goes to a different stage 1-4 control, and this run's stage artifacts supply the ring-wise class order and theta modes that ring-phase and theta-split replays need.

Observable signature: First changed stage: 1. File `unwrapped.csv` differs from the parent.

Intervention: overrides `{"parameters_sam.json": {"mirror_k_geometry": true, "proud_radius_m": 0.1, "proud_residual_mm": 5}}`.

Applicability: Kept arm on this scan.

Predicted response: The proud kind is stopped. The 3 mm replay scored 0.768, below its 0.784 parent. The 5 mm replay scored 0.799 but also missed two predicted responses of mechanism 2: ring_coverage_min fell from 0.593 to 0.572, and joint_agreement fell from 0.839 to 0.826. Retained surface_support rose, so the formal falsifier is not met, and the proud kind remains partly supported. Free replays of the other stage-5 mechanisms are blocked. A ring shift, theta split or dark cut needs a ring id, a theta cut or a supported-surface intensity floor, and the history records none of them. Inventing those values would invent evidence. low_intensity_frac is 0.120. That is near the roughly 0.10 a 10th-percentile floor would give, so a dark cut has weak applicability in any case. Mechanism 1 (radial filtering) is not shown: lining_frac is 0.71-0.73 and the denoise pack band is unknown. The page also says low ring_coverage_min alone is not enough. That leaves mechanism 6, template orientation. It is the only early-stage control with a known key (mirror_k_geometry), and it can produce the multi-ring early-stage evidence the replays cannot. Its applicability is weak, because no multi-ring dump has been observed. This is exploration with information value, not exploitation. The arm keeps the proud cut at 5 mm and 0.10 m, so the per-stage artifact difference against replay_proud_cut_5mm_r010 isolates the K mirror. Sealed prediction: mean IoU 0.78. I expect the current K orientation is probably correct, so a mirror would swap K geometry and lower K and its neighbours. Support for mechanism 6 requires all of the following: lining returns on several rings together, lining_frac rises above 0.706, ring_coverage_min rises above 0.572 or stays flat, surface_support stays at or above 0.928, and K IoU rises above 0.726. Mechanism 6 is rejected for this mirror control if ring_coverage_min falls, only one ring recovers, or K IoU falls. In that case the last full run goes to a different stage 1-4 control, and this run's stage artifacts supply the ring-wise class order and theta modes that ring-phase and theta-split replays need.

Falsifier: Signature stays after the intervention.

## full_mirror_k_proud5_dark_null0_defect_diagnostic

Quality measurement: {"features": {"intensity_contrast": -352.0, "lining_frac": 2.0744886644753153e-06, "lining_r_residual": 0.0032075913695270852, "low_intensity_frac": 0.0, "proud_frac": 0.0, "ring_concentration": 0.8333333333333334, "theta_breaks": 0.5}, "intensity_floor": -1213.0, "safeguards": {"joint_agreement": 1.0, "ring_coverage_min": 0.0, "surface_support": 0.75}}.

Mechanism: Template orientation. With `mirror_k_geometry` true, the K blocks are mirrored, which sends lining mass to background across several rings at once rather than within one ring. The proud cut (5 mm at 0.1 m) and the null dark drop (`dark_lining_below` 0) are held fixed, so this arm diagnoses the K-mirror defect and not a spill mechanism.

Observable signature: `lining_frac` is 2.0744886644753153e-06 and `ring_coverage_min` is 0.0, the multi-ring dump-to-background pattern. `lining_r_residual` is 0.0032075913695270852 and `surface_support` is 0.75. `proud_frac` and `low_intensity_frac` are both 0.0, so neither spill signature is present. `ring_concentration` is 0.8333333333333334, `theta_breaks` is 0.5, `intensity_contrast` is -352.0 against `intensity_floor` -1213.0, and `joint_agreement` is 1.0. The first changed stage is 1 (`unwrapped.csv`), but every stage reads `no_parent`, so the diff does not localise an early-stage change.

Intervention: Overrides `{"parameters_sam.json": {"dark_lining_below": 0, "mirror_k_geometry": true, "proud_radius_m": 0.1, "proud_residual_mm": 5}}`, with no source arm. To diagnose, set `mirror_k_geometry` back to false, keep the proud cut at 5 mm and 0.1 m and the dark setting at 0, write no ring-local phase, and remeasure `lining_frac`, `ring_coverage_min` and `surface_support` against this arm's values.

Applicability: Use this when several rings lose lining together and K geometry is swapped under a mirror. Here that shows as `ring_coverage_min` at 0.0 and near-zero `lining_frac`, while `proud_frac` and `low_intensity_frac` stay at 0.0. It does not apply when only one ring disagrees with the expected stagger. It is a single-scan record with no parent.

Predicted response: Lining returns on the affected rings together, with `lining_frac` rising from 2.0744886644753153e-06 and `ring_coverage_min` rising from 0.0. `surface_support` stays at or above 0.75, and `joint_agreement` does not fall from 1.0. No one-ring phase is needed for the multi-ring recovery.

Falsifier: The account is rejected if, after un-mirroring, only one ring recovers while its neighbours stay dumped to background. It is also rejected if `ring_coverage_min` stays at 0.0 or falls, if `surface_support` falls below 0.75, or if recovery requires a ring phase even though the signature was already multi-ring. Competing accounts are a frame or template-angle-sign error, which also moves several rings but is not fixed by the K-mirror control, and a single-ring phase disagreement, which belongs to the ring-phase mechanism.

## full_mirror_k_proud5_denoise_2p55_3p05_angle0_probe

Quality measurement: {"features": {"intensity_contrast": 87.0, "lining_frac": 0.19981837851742518, "lining_r_residual": 0.001402177321593534, "low_intensity_frac": 0.10072231868710857, "proud_frac": 0.00428, "ring_concentration": 0.43633882186641415, "theta_breaks": 4.931388808861965e-05}, "intensity_floor": -1213.0, "safeguards": {"joint_agreement": 0.7894736842105263, "ring_coverage_min": 0.009047446268115168, "surface_support": 0.9427517668647009}}.

Mechanism: Mean IoU is 0.844, below the 0.9 target, with 7 full runs left, so stopping is not allowed.

Closed treatment kinds:
- Proud cut: 3 mm scored 0.768 against a 0.784 parent; 7 mm scored 0.813 against a 0.813 parent.
- Dark cut: at the page-conformant floor of -1213 it scored 0.764 against 0.844. ring_coverage_min fell from 0.642 to 0.554 and joint_agreement fell from 0.761 to 0.732.
- Ring phase: the uncalibrated probes scored 0.789 and 0.802 against 0.813.
- Theta split: no gain, and joint_agreement stayed low.
- Denoise band: the repeat widening to 2.45-3.15 scored 0.839, below the 0.844 parent, so the kind is stopped.

The K mirror raised mean IoU but met the mechanism 6 falsifier, because ring_coverage_min fell from 0.572 to 0.528. Its causal role stays unresolved.

The angle key is the one orientation control in mechanism 6 that has never been tested. No record gives the current template angle. I therefore cannot write a true sign flip. Setting angle to 0.0 is an uncalibrated sensitivity probe, not a page-stated correction.

I keep the best-arm pack: mirror, 5 mm at 0.10 m, and the 2.55-3.05 band. The artifact difference against full_mirror_k_proud5_denoise_band_2p55_3p05 then isolates the angle. I assume the angle key lives in parameters_sam.json.

Support for mechanism 6 requires all of the following:
- Lining returns on several rings together.
- lining_frac rises above 0.697.
- ring_coverage_min stays at or above 0.642.
- surface_support stays at or above 0.939.
- lining_r_residual stays near 0.0014.

Falsifiers:
- Only one ring recovers.
- ring_coverage_min falls.
- surface_support falls.

A multi-ring dump to background would show that the current angle is better than 0. That result would bound the control, not support a treatment.

Sealed prediction: 0.82. I expect the default angle is closer to correct than 0. If the falsifiers are met, the next run tests a different control.

Observable signature: First changed stage: 1. File `unwrapped.csv` differs from the parent.

Intervention: overrides `{"parameters_denoising.json": {"mask_r_high": 3.05, "mask_r_low": 2.55}, "parameters_sam.json": {"angle": 0.0, "mirror_k_geometry": true, "proud_radius_m": 0.1, "proud_residual_mm": 5}}`.

Applicability: Kept arm on this scan.

Predicted response: Mean IoU is 0.844, below the 0.9 target, with 7 full runs left, so stopping is not allowed.

Closed treatment kinds:
- Proud cut: 3 mm scored 0.768 against a 0.784 parent; 7 mm scored 0.813 against a 0.813 parent.
- Dark cut: at the page-conformant floor of -1213 it scored 0.764 against 0.844. ring_coverage_min fell from 0.642 to 0.554 and joint_agreement fell from 0.761 to 0.732.
- Ring phase: the uncalibrated probes scored 0.789 and 0.802 against 0.813.
- Theta split: no gain, and joint_agreement stayed low.
- Denoise band: the repeat widening to 2.45-3.15 scored 0.839, below the 0.844 parent, so the kind is stopped.

The K mirror raised mean IoU but met the mechanism 6 falsifier, because ring_coverage_min fell from 0.572 to 0.528. Its causal role stays unresolved.

The angle key is the one orientation control in mechanism 6 that has never been tested. No record gives the current template angle. I therefore cannot write a true sign flip. Setting angle to 0.0 is an uncalibrated sensitivity probe, not a page-stated correction.

I keep the best-arm pack: mirror, 5 mm at 0.10 m, and the 2.55-3.05 band. The artifact difference against full_mirror_k_proud5_denoise_band_2p55_3p05 then isolates the angle. I assume the angle key lives in parameters_sam.json.

Support for mechanism 6 requires all of the following:
- Lining returns on several rings together.
- lining_frac rises above 0.697.
- ring_coverage_min stays at or above 0.642.
- surface_support stays at or above 0.939.
- lining_r_residual stays near 0.0014.

Falsifiers:
- Only one ring recovers.
- ring_coverage_min falls.
- surface_support falls.

A multi-ring dump to background would show that the current angle is better than 0. That result would bound the control, not support a treatment.

Sealed prediction: 0.82. I expect the default angle is closer to correct than 0. If the falsifiers are met, the next run tests a different control.

Falsifier: Signature stays after the intervention.

## full_mirror_k_proud5_denoise_band_2p45_3p15

Quality measurement: {"features": {"intensity_contrast": 67.0, "lining_frac": 0.7005843834567826, "lining_r_residual": 0.001392461278971524, "low_intensity_frac": 0.11055130187725273, "proud_frac": 0.00956, "ring_concentration": 0.3433887938048166, "theta_breaks": 0.006674281585689677}, "intensity_floor": -1213.0, "safeguards": {"joint_agreement": 0.774622892635315, "ring_coverage_min": 0.6459339332748024, "surface_support": 0.941258771283711}}.

Mechanism: A denoise radial mask widened to 2.45–3.15 keeps geometrically supported lining that a tighter mask would send to background. The proud cut (5 mm residual at 0.1 m) returns proud contamination to background, and `mirror_k_geometry` true sets the K-block orientation.

Observable signature: The arm has no parent, so stages 1 to 5 all report `no_parent` and the first changed stage is 1 (`unwrapped.csv`). No feature change can be attributed to any single control. `final.csv` measures `lining_frac` 0.7005843834567826, `lining_r_residual` 0.001392461278971524, `proud_frac` 0.00956, `low_intensity_frac` 0.11055130187725273 against `intensity_floor` -1213.0, `intensity_contrast` 67.0, `ring_concentration` 0.3433887938048166 and `theta_breaks` 0.006674281585689677. Safeguards are `surface_support` 0.941258771283711, `joint_agreement` 0.774622892635315 and `ring_coverage_min` 0.6459339332748024.

Intervention: Set `mask_r_low` 2.45 and `mask_r_high` 3.15 in `parameters_denoising.json`. Set `mirror_k_geometry` true, `proud_radius_m` 0.1 and `proud_residual_mm` 5 in `parameters_sam.json`. Then remeasure against a parent without these overrides.

Applicability: Single-scan record only. With a null parent there is no measured before/after, so it cannot attribute any signature to one of the three controls, and an unseen tunnel needs its own measurements.

Predicted response: Against a parent without these overrides, `lining_frac` rises and `lining_r_residual` stays small. `proud_frac` falls, and the removed points show weaker `surface_support` than the retained lining. Retained-lining `surface_support` stays at or above 0.941258771283711, `joint_agreement` stays at or above 0.774622892635315, and `ring_coverage_min` stays at or above 0.6459339332748024.

Falsifier: The arm is rejected if recovered points sit off the independent surface, so `lining_r_residual` rises or `surface_support` falls even as `lining_frac` rises. It is also rejected if the proud-removed set forms its own coherent surface or `ring_coverage_min` falls. Competing accounts are a bad template orientation, missing returns, and a coordinate or mask error that shifts the whole surface.

## full_mirror_k_proud5_denoise_band_2p55_3p05

Quality measurement: {"features": {"intensity_contrast": 66.0, "lining_frac": 0.6971894827573688, "lining_r_residual": 0.0013930952126810503, "low_intensity_frac": 0.10759191883425785, "proud_frac": 0.01056, "ring_concentration": 0.3458883669865512, "theta_breaks": 0.006909115524607029}, "intensity_floor": -1213.0, "safeguards": {"joint_agreement": 0.7609819121447028, "ring_coverage_min": 0.6415025013425285, "surface_support": 0.9389620407777665}}.

Mechanism: Three controls are bundled in one arm with no source arm: the denoise radial mask widened to `mask_r_low` 2.55 and `mask_r_high` 3.05, `mirror_k_geometry` set to true, and a one-sided proud cut of `proud_residual_mm` 5 at `proud_radius_m` 0.1.

Observable signature: The first changed stage is 1 (`unwrapped.csv`), and every stage file reports `no_parent`, so no change can be attributed to a single control. `final.csv` measures `lining_frac` 0.6971894827573688, `lining_r_residual` 0.0013930952126810503, `proud_frac` 0.01056, `low_intensity_frac` 0.10759191883425785 against `intensity_floor` -1213.0, `intensity_contrast` 66.0, `ring_concentration` 0.3458883669865512 and `theta_breaks` 0.006909115524607029. Safeguards are `surface_support` 0.9389620407777665, `ring_coverage_min` 0.6415025013425285 and `joint_agreement` 0.7609819121447028.

Intervention: Set `mask_r_low` 2.55 and `mask_r_high` 3.05 in `parameters_denoising.json`. Set `mirror_k_geometry` true, `proud_radius_m` 0.1 and `proud_residual_mm` 5 in `parameters_sam.json`. Then rerun with each control reverted one at a time against a common parent, and remeasure `lining_frac`, `lining_r_residual`, `proud_frac`, `surface_support`, `ring_coverage_min` and `joint_agreement`.

Applicability: Use this on this scan as an absolute reference point only. With a null parent there is no measured before/after, so no feature movement can be assigned to the mask, the mirror or the proud cut. An unseen tunnel needs its own measurements.

Predicted response: Against a parent without these overrides, `lining_frac` should rise, `lining_r_residual` should stay small near 0.0013930952126810503, and `proud_frac` should fall. Retained-lining `surface_support` should stay at or above 0.9389620407777665, and `ring_coverage_min` should stay at or above 0.6415025013425285. None of this is testable until a parented comparison exists.

Falsifier: In a one-control ablation, the arm is rejected if recovered points sit off the independent surface, so `lining_r_residual` rises or `surface_support` falls below 0.9389620407777665 even as `lining_frac` rises. It is also rejected if `ring_coverage_min` falls below 0.6415025013425285, if the K mirror recovers only one ring while its neighbours stay dumped to background, or if the points removed by the proud cut form their own coherent surface.

## full_mirror_k_proud5_denoise_outer_only_2p55_3p15

Quality measurement: {"features": {"intensity_contrast": 62.0, "lining_frac": 0.6970240422863769, "lining_r_residual": 0.0013948522865763202, "low_intensity_frac": 0.10755793189245175, "proud_frac": 0.00932, "ring_concentration": 0.3465447531736392, "theta_breaks": 0.006669682557634272}, "intensity_floor": -1213.0, "safeguards": {"joint_agreement": 0.7684069611780455, "ring_coverage_min": 0.6265696386069542, "surface_support": 0.9418761421198936}}.

Mechanism: Three controls are applied together: a wider denoise radial mask (`mask_r_low` 2.55, `mask_r_high` 3.15), `mirror_k_geometry` true for template orientation, and a one-sided proud cut (`proud_residual_mm` 5 at `proud_radius_m` 0.1). The arm has no source arm and its parent is null.

Observable signature: `final.csv` measures `lining_frac` 0.6970240422863769, `lining_r_residual` 0.0013948522865763202, `proud_frac` 0.00932, `low_intensity_frac` 0.10755793189245175 against `intensity_floor` -1213.0, `intensity_contrast` 62.0, `ring_concentration` 0.3465447531736392 and `theta_breaks` 0.006669682557634272. The safeguards are `surface_support` 0.9418761421198936, `joint_agreement` 0.7684069611780455 and `ring_coverage_min` 0.6265696386069542. The first changed stage is 1 (`unwrapped.csv`), and every file in stages 1 to 5 reports `no_parent`, so no single control can be credited with any of these values.

Intervention: Set `parameters_denoising.json` to {`mask_r_high` 3.15, `mask_r_low` 2.55} and `parameters_sam.json` to {`mirror_k_geometry` true, `proud_radius_m` 0.1, `proud_residual_mm` 5}. Leave ring-local phase alone. Then remeasure `lining_frac`, `lining_r_residual`, `proud_frac`, `ring_coverage_min`, `joint_agreement` and `surface_support` on the removed set and on the retained lining, against a parent run without these overrides.

Applicability: Use this arm as a single-scan reference only. With no parent measurement there is no before/after, so no rise or fall in any feature or safeguard can be attributed to the mask, the mirror or the proud cut. It does not apply to a single-ring stagger disagreement, which belongs to the ring-phase mechanism, and an unseen tunnel needs its own measurements.

Predicted response: Against a parent without these overrides, `lining_frac` should rise and `lining_r_residual` should stay small, near 0.0013948522865763202. `proud_frac` should fall from a parent value, with the removed points showing weaker `surface_support` than the retained lining. Retained-lining `surface_support` should stay at or above 0.9418761421198936, and `ring_coverage_min` should stay at or above 0.6265696386069542. These are predictions, not measured deltas, because the record has no parent.

Falsifier: In a parent-matched rerun, the arm is rejected if recovered lining sits off the independent surface, so that `lining_r_residual` rises or `surface_support` falls below 0.9418761421198936 even as `lining_frac` rises. It is also rejected if the proud-removed set forms its own coherent surface, if only one ring recovers while its neighbours stay in background, or if `ring_coverage_min` falls below 0.6265696386069542. Competing accounts are a single-ring phase error, a frame or angle-sign error, and missing returns.

## full_mirror_k_proud5_r005_denoise_2p55_3p05_replicate_outer_edge

Quality measurement: {"features": {"intensity_contrast": 66.0, "lining_frac": 0.7005745296356264, "lining_r_residual": 0.0013979011565039556, "low_intensity_frac": 0.1077449701592641, "proud_frac": 0.01132, "ring_concentration": 0.3463447782238432, "theta_breaks": 0.007124466442312106}, "intensity_floor": -1213.0, "safeguards": {"joint_agreement": 0.7633000831255196, "ring_coverage_min": 0.6884915339679151, "surface_support": 0.9349973868073004}}.

Mechanism: Mean IoU 0.846 is below 0.9 with 11 full runs left, so I cannot stop. The noise-floor repeat of the best pack falsified determinism. Stage 1-4 products differed from the parent: lining_frac 0.7004 against 0.6998, ring_coverage_min 0.647 against 0.631, joint_agreement 0.769 against 0.772, and mean IoU 0.845 against 0.846. The 0.001-scale closures of mechanism 1 (outer edge 3.15 and 3.25 against 3.05) and mechanism 2 (radius 0.05 against 0.10) are therefore unresolved, and a replicated comparison is needed. No record holds a ring-wise class order or an independent theta joint, so a page-conformant phase or split would need invented values, and I write neither. The dark cut met the mechanism 5 falsifier in both orientations. Angle shows no multi-ring dump signature in the best arm, so mechanism 6 does not apply as the page states it. This arm repeats the best pack (mirror on, 5 mm at 0.05 m) with the outer edge back at 3.05. It gives a second replicate on the low side of the outer-edge contrast. If it also differs by no more than about 0.002 mean IoU and about 0.02 ring_coverage_min from the 3.15 replicates, the outer edge is closed under replication. Page responses for mechanism 1: lining_r_residual stays near 0.0014, surface_support stays at or above 0.937, and ring_coverage_min stays within the noise band of about 0.63-0.65. Falsifiers: lining_r_residual rises or surface_support falls. I expect 0.9 to remain unreached with the available controls. That is an observed plateau, not a proved ceiling.

Observable signature: First changed stage: 1. File `unwrapped.csv` differs from the parent.

Intervention: overrides `{"parameters_denoising.json": {"mask_r_high": 3.05, "mask_r_low": 2.55}, "parameters_sam.json": {"mirror_k_geometry": true, "proud_radius_m": 0.05, "proud_residual_mm": 5}}`.

Applicability: Kept arm on this scan.

Predicted response: Mean IoU 0.846 is below 0.9 with 11 full runs left, so I cannot stop. The noise-floor repeat of the best pack falsified determinism. Stage 1-4 products differed from the parent: lining_frac 0.7004 against 0.6998, ring_coverage_min 0.647 against 0.631, joint_agreement 0.769 against 0.772, and mean IoU 0.845 against 0.846. The 0.001-scale closures of mechanism 1 (outer edge 3.15 and 3.25 against 3.05) and mechanism 2 (radius 0.05 against 0.10) are therefore unresolved, and a replicated comparison is needed. No record holds a ring-wise class order or an independent theta joint, so a page-conformant phase or split would need invented values, and I write neither. The dark cut met the mechanism 5 falsifier in both orientations. Angle shows no multi-ring dump signature in the best arm, so mechanism 6 does not apply as the page states it. This arm repeats the best pack (mirror on, 5 mm at 0.05 m) with the outer edge back at 3.05. It gives a second replicate on the low side of the outer-edge contrast. If it also differs by no more than about 0.002 mean IoU and about 0.02 ring_coverage_min from the 3.15 replicates, the outer edge is closed under replication. Page responses for mechanism 1: lining_r_residual stays near 0.0014, surface_support stays at or above 0.937, and ring_coverage_min stays within the noise band of about 0.63-0.65. Falsifiers: lining_r_residual rises or surface_support falls. I expect 0.9 to remain unreached with the available controls. That is an observed plateau, not a proved ceiling.

Falsifier: Signature stays after the intervention.

## full_mirror_k_proud5_r005_denoise_outer_2p55_3p25

Quality measurement: {"features": {"intensity_contrast": 62.0, "lining_frac": 0.6999127677516588, "lining_r_residual": 0.0013977587866458308, "low_intensity_frac": 0.10793798284184054, "proud_frac": 0.01284, "ring_concentration": 0.34856750957136634, "theta_breaks": 0.006713289200496161}, "intensity_floor": -1213.0, "safeguards": {"joint_agreement": 0.7634657836644592, "ring_coverage_min": 0.6360354899151328, "surface_support": 0.939134326544464}}.

Mechanism: Mean IoU 0.846 is below 0.9 with 2 full runs left, so I cannot stop. Stopped kinds: dark cut, ring phase, theta split, angle (0, 180, 90, 45), proud residual dose, and proud radius (flat under mirror off). No record holds a ring-wise class order, a fitted joint or the current angle, so I write none. Outer-edge widening (mechanism 1) raised mean IoU (0.844 to 0.845), so the stop rule does not cover it. Its applicability is weak: lining_frac is about 0.70, not clearly low. lining_r_residual stays near 0.0014, which fits the signature. This run keeps the best pack: mirror on, 5 mm at 0.05 m, mask_r_low 2.55. It moves only mask_r_high from 3.15 to 3.25, so the stage 1-6 artifact difference against the best arm isolates the outer edge. The value is an uncalibrated dose step, not the page reference band. Predicted responses: lining_frac at or above 0.700; lining_r_residual near 0.0014; surface_support at or above 0.939; ring_coverage_min at or above 0.631; proud_frac not above about 0.016. Falsifiers: lining_r_residual rises, surface_support falls, or ring_coverage_min falls. Mean IoU at or below 0.846 closes outer widening. I expect 0.9 to stay unreached with these controls. That is an observed limit, not a proved ceiling.

Observable signature: First changed stage: 1. File `unwrapped.csv` differs from the parent.

Intervention: overrides `{"parameters_denoising.json": {"mask_r_high": 3.25, "mask_r_low": 2.55}, "parameters_sam.json": {"mirror_k_geometry": true, "proud_radius_m": 0.05, "proud_residual_mm": 5}}`.

Applicability: Kept arm on this scan.

Predicted response: Mean IoU 0.846 is below 0.9 with 2 full runs left, so I cannot stop. Stopped kinds: dark cut, ring phase, theta split, angle (0, 180, 90, 45), proud residual dose, and proud radius (flat under mirror off). No record holds a ring-wise class order, a fitted joint or the current angle, so I write none. Outer-edge widening (mechanism 1) raised mean IoU (0.844 to 0.845), so the stop rule does not cover it. Its applicability is weak: lining_frac is about 0.70, not clearly low. lining_r_residual stays near 0.0014, which fits the signature. This run keeps the best pack: mirror on, 5 mm at 0.05 m, mask_r_low 2.55. It moves only mask_r_high from 3.15 to 3.25, so the stage 1-6 artifact difference against the best arm isolates the outer edge. The value is an uncalibrated dose step, not the page reference band. Predicted responses: lining_frac at or above 0.700; lining_r_residual near 0.0014; surface_support at or above 0.939; ring_coverage_min at or above 0.631; proud_frac not above about 0.016. Falsifiers: lining_r_residual rises, surface_support falls, or ring_coverage_min falls. Mean IoU at or below 0.846 closes outer widening. I expect 0.9 to stay unreached with these controls. That is an observed limit, not a proved ceiling.

Falsifier: Signature stays after the intervention.

## full_mirror_off_proud5_denoise_band_2p45_3p15

Quality measurement: {"features": {"intensity_contrast": 70.0, "lining_frac": 0.7045767368915654, "lining_r_residual": 0.001397261070556155, "low_intensity_frac": 0.10982624921331856, "proud_frac": 0.00976, "ring_concentration": 0.3450081726648334, "theta_breaks": 0.010433144039070925}, "intensity_floor": -1213.0, "safeguards": {"joint_agreement": 0.831875264568929, "ring_coverage_min": 0.8587690025954765, "surface_support": 0.9376006124153973}}.

Mechanism: Mean IoU 0.844 is below 0.9 and 5 full runs remain, so stopping is not allowed. No arm records a ring-wise class order, a theta joint or a template angle. A page-stated ring phase, theta split or angle-sign flip would therefore need invented values, and I will not write them. The dark cut and the proud dose are stopped kinds. Mechanism 6 reading: going from mirror on to mirror off (same denoise and proud pack) matched every predicted response on the page. ring_coverage_min rose from 0.642 to 0.867, joint_agreement from 0.761 to 0.829, surface_support from 0.939 to 0.942, and lining_frac from 0.697 to 0.702, and no falsifier was met. Mirror on matched the page falsifier twice. So the page supports mirror off as the orientation, even though mean IoU ranks it lower (0.835; K fell from 0.842 to 0.772). The page says to fix orientation before other edits. The denoise widening to 2.45-3.15 was tested only under the page-falsified mirror-on orientation. There it raised K (0.847) and joint_agreement (0.775) but not mean IoU. This is a weak argument that the stop was context-bound, and I record the denoise kind as stopped under mirror on only. This arm tests the band dose under the page-supported orientation. Parent: full_mirror_off_proud5_denoise_band_2p55_3p05; the only difference is the band. Predicted responses: lining_frac above 0.702, lining_r_residual near 0.0014, surface_support at or above 0.942, ring_coverage_min at or above 0.867, proud_frac not above about 0.012. Falsifiers: lining_r_residual rises, surface_support falls, or ring_coverage_min falls. If mean IoU is at or below 0.835, denoise is closed in both orientations. I also expect that 0.9 is not reachable without per-ring measurements. Sealed prediction: 0.838.

Observable signature: First changed stage: 1. File `unwrapped.csv` differs from the parent.

Intervention: overrides `{"parameters_denoising.json": {"mask_r_high": 3.15, "mask_r_low": 2.45}, "parameters_sam.json": {"mirror_k_geometry": false, "proud_radius_m": 0.1, "proud_residual_mm": 5}}`.

Applicability: Kept arm on this scan.

Predicted response: Mean IoU 0.844 is below 0.9 and 5 full runs remain, so stopping is not allowed. No arm records a ring-wise class order, a theta joint or a template angle. A page-stated ring phase, theta split or angle-sign flip would therefore need invented values, and I will not write them. The dark cut and the proud dose are stopped kinds. Mechanism 6 reading: going from mirror on to mirror off (same denoise and proud pack) matched every predicted response on the page. ring_coverage_min rose from 0.642 to 0.867, joint_agreement from 0.761 to 0.829, surface_support from 0.939 to 0.942, and lining_frac from 0.697 to 0.702, and no falsifier was met. Mirror on matched the page falsifier twice. So the page supports mirror off as the orientation, even though mean IoU ranks it lower (0.835; K fell from 0.842 to 0.772). The page says to fix orientation before other edits. The denoise widening to 2.45-3.15 was tested only under the page-falsified mirror-on orientation. There it raised K (0.847) and joint_agreement (0.775) but not mean IoU. This is a weak argument that the stop was context-bound, and I record the denoise kind as stopped under mirror on only. This arm tests the band dose under the page-supported orientation. Parent: full_mirror_off_proud5_denoise_band_2p55_3p05; the only difference is the band. Predicted responses: lining_frac above 0.702, lining_r_residual near 0.0014, surface_support at or above 0.942, ring_coverage_min at or above 0.867, proud_frac not above about 0.012. Falsifiers: lining_r_residual rises, surface_support falls, or ring_coverage_min falls. If mean IoU is at or below 0.835, denoise is closed in both orientations. I also expect that 0.9 is not reachable without per-ring measurements. Sealed prediction: 0.838.

Falsifier: Signature stays after the intervention.

## full_mirror_off_proud5_denoise_band_2p55_3p05

Quality measurement: {"features": {"intensity_contrast": 62.0, "lining_frac": 0.7018270021668034, "lining_r_residual": 0.0013900437174649838, "low_intensity_frac": 0.10438033390652007, "proud_frac": 0.0088, "ring_concentration": 0.34700785336269313, "theta_breaks": 0.010413426018638053}, "intensity_floor": -1214.0, "safeguards": {"joint_agreement": 0.8291229066136815, "ring_coverage_min": 0.8670734446357715, "surface_support": 0.9420285785437017}}.

Mechanism: Two edits act on different stages. A denoise radial mask widened to 2.55–3.05 (`mask_r_low` 2.55, `mask_r_high` 3.05) keeps geometrically supported lining from being sent to background. A one-sided proud cut (`proud_residual_mm` 5 at `proud_radius_m` 0.1) returns proud contamination to background. `mirror_k_geometry` is false, so no K-geometry swap is introduced.

Observable signature: There is no parent, so the first changed stage is 1 (`unwrapped.csv`), and every stage file reports `no_parent`. `final.csv` measures `lining_frac` 0.7018270021668034, `lining_r_residual` 0.0013900437174649838, `proud_frac` 0.0088, `low_intensity_frac` 0.10438033390652007 against `intensity_floor` -1214.0, `intensity_contrast` 62.0, `ring_concentration` 0.34700785336269313 and `theta_breaks` 0.010413426018638053. Safeguards are `surface_support` 0.9420285785437017, `joint_agreement` 0.8291229066136815 and `ring_coverage_min` 0.8670734446357715.

Intervention: Set `mask_r_low` 2.55 and `mask_r_high` 3.05 in `parameters_denoising.json`. Set `mirror_k_geometry` false, `proud_radius_m` 0.1 and `proud_residual_mm` 5 in `parameters_sam.json`. Then remeasure `lining_frac`, `lining_r_residual`, `proud_frac`, `surface_support` on the removed set and on the retained lining, `joint_agreement` and `ring_coverage_min` against a parented comparison.

Applicability: Use this on a scan showing sparse lining with a denoise pack below the mid radial band while unwrapped radii still sit near the tube surface, and no multi-ring dump under a mirror or angle error. It is a single-scan reference with no parent, so no feature change can yet be attributed to one edit, and an unseen tunnel needs its own measurements.

Predicted response: Against a parent without these edits, `lining_frac` rises while `lining_r_residual` stays small (measured 0.0013900437174649838). `proud_frac` falls (measured 0.0088), and the removed proud points show weaker `surface_support` than the retained lining. Retained `surface_support` stays flat or rises from 0.9420285785437017, and `ring_coverage_min` and `joint_agreement` do not fall from 0.8670734446357715 and 0.8291229066136815.

Falsifier: The arm is rejected if recovered points sit off the independent surface, so `lining_r_residual` rises above 0.0013900437174649838 or `surface_support` falls below 0.9420285785437017 even as `lining_frac` rises. It is also rejected if `ring_coverage_min` falls below 0.8670734446357715, or if the removed proud set forms its own coherent surface. Competing accounts are a bad template orientation, missing returns, and a coordinate or mask error that shifts the whole surface.

## full_mirror_off_proud5_denoise_outer_only_2p55_3p15

Quality measurement: {"features": {"intensity_contrast": 62.0, "lining_frac": 0.7022284157233794, "lining_r_residual": 0.001387962612295901, "low_intensity_frac": 0.10693878334774713, "proud_frac": 0.01068, "ring_concentration": 0.3458310702688179, "theta_breaks": 0.010392702656593996}, "intensity_floor": -1213.0, "safeguards": {"joint_agreement": 0.83136725412166, "ring_coverage_min": 0.8500743642761273, "surface_support": 0.9437898948839277}}.

Mechanism: Mean IoU is 0.845, below 0.9, and 3 full runs remain, so I cannot stop. Most kinds are stopped by repeat failure: proud dose (3, 7 and 1000 mm), dark cut (page floors -1213 and -1214; it removed supported A2/A3 lining), ring phase (4 probes), theta split (2 probes) and angle (0, 180, 90). No record holds a ring-wise class order, a fitted theta joint, the current angle or a frame key. Writing a page-conformant phase, split or sign flip would therefore invent evidence. The open question is the K mirror (mechanism 6). Mirror off met every page response: ring_coverage_min rose from 0.642 to 0.867 and joint_agreement from 0.761 to 0.829. Mirror on scores higher on mean IoU only through K, which is selection only. The outer-only band (mechanism 1) is the only denoise dose not yet tested under mirror off. This arm keeps proud 5 mm at 0.10 m and the 2.55-3.15 band, with the mirror off. Against full_mirror_off_proud5_denoise_band_2p55_3p05, the artifact difference isolates the outer edge. Against full_mirror_k_proud5_denoise_outer_only_2p55_3p15, it isolates the mirror under the best band. This tests whether the two mechanisms combine independently. Predicted responses: lining_frac at or above 0.702, lining_r_residual near 0.0014, surface_support at or above 0.942, ring_coverage_min at or above 0.859, and joint_agreement at or above 0.829. Falsifiers: ring_coverage_min or surface_support falls, or lining_r_residual rises. If mean IoU is at or below 0.835, outer widening is closed in both orientations. Sealed prediction: 0.837. I expect 0.9 stays unreached with these controls; that is an observed limit, not a proved ceiling.

Observable signature: First changed stage: 1. File `unwrapped.csv` differs from the parent.

Intervention: overrides `{"parameters_denoising.json": {"mask_r_high": 3.15, "mask_r_low": 2.55}, "parameters_sam.json": {"mirror_k_geometry": false, "proud_radius_m": 0.1, "proud_residual_mm": 5}}`.

Applicability: Kept arm on this scan.

Predicted response: Mean IoU is 0.845, below 0.9, and 3 full runs remain, so I cannot stop. Most kinds are stopped by repeat failure: proud dose (3, 7 and 1000 mm), dark cut (page floors -1213 and -1214; it removed supported A2/A3 lining), ring phase (4 probes), theta split (2 probes) and angle (0, 180, 90). No record holds a ring-wise class order, a fitted theta joint, the current angle or a frame key. Writing a page-conformant phase, split or sign flip would therefore invent evidence. The open question is the K mirror (mechanism 6). Mirror off met every page response: ring_coverage_min rose from 0.642 to 0.867 and joint_agreement from 0.761 to 0.829. Mirror on scores higher on mean IoU only through K, which is selection only. The outer-only band (mechanism 1) is the only denoise dose not yet tested under mirror off. This arm keeps proud 5 mm at 0.10 m and the 2.55-3.15 band, with the mirror off. Against full_mirror_off_proud5_denoise_band_2p55_3p05, the artifact difference isolates the outer edge. Against full_mirror_k_proud5_denoise_outer_only_2p55_3p15, it isolates the mirror under the best band. This tests whether the two mechanisms combine independently. Predicted responses: lining_frac at or above 0.702, lining_r_residual near 0.0014, surface_support at or above 0.942, ring_coverage_min at or above 0.859, and joint_agreement at or above 0.829. Falsifiers: ring_coverage_min or surface_support falls, or lining_r_residual rises. If mean IoU is at or below 0.835, outer widening is closed in both orientations. Sealed prediction: 0.837. I expect 0.9 stays unreached with these controls; that is an observed limit, not a proved ceiling.

Falsifier: Signature stays after the intervention.

## full_mirror_off_proud5_r005_denoise_outer_2p55_3p25

Quality measurement: {"features": {"intensity_contrast": 64.0, "lining_frac": 0.7052945099694738, "lining_r_residual": 0.001391837290125597, "low_intensity_frac": 0.10821220657691263, "proud_frac": 0.01288, "ring_concentration": 0.34672246592689865, "theta_breaks": 0.010306344622810288}, "intensity_floor": -1213.0, "safeguards": {"joint_agreement": 0.834332191780822, "ring_coverage_min": 0.8620896192864898, "surface_support": 0.9380994294597037}}.

Mechanism: Excessive radial filtering: the reference denoise mask was too tight and sent geometrically supported lining to background, so this arm widens it to mask_r_low 2.55 and mask_r_high 3.25. It also sets mirror_k_geometry to false and applies a one-sided proud cut of 5 mm at 0.05 m after labels exist, so the K orientation is not swapped and proud contamination is returned to background.

Observable signature: The arm has no parent, and the first changed stage is 1 (unwrapped.csv) with every stage file reading no_parent, so no feature movement is attributable to a single control. final.csv measures lining_frac 0.7052945099694738 with lining_r_residual 0.001391837290125597, so the retained lining sits near the independent surface. It also measures proud_frac 0.01288, low_intensity_frac 0.10821220657691263 against intensity_floor -1213.0, intensity_contrast 64.0, ring_concentration 0.34672246592689865 and theta_breaks 0.010306344622810288, with safeguards surface_support 0.9380994294597037, joint_agreement 0.834332191780822 and ring_coverage_min 0.8620896192864898. No mean IoU or class IoUs appear in this record.

Intervention: Set mask_r_low 2.55 and mask_r_high 3.25 in parameters_denoising.json, and set mirror_k_geometry false, proud_radius_m 0.05 and proud_residual_mm 5 in parameters_sam.json, with no source arm and no ring-local phase. Then remeasure lining_frac, lining_r_residual, proud_frac, surface_support on the removed set and on the retained lining, joint_agreement and ring_coverage_min against a parent without these overrides.

Applicability: Use it when lining coverage is sparse under a denoise pack below the mid radial band, unwrapped radii still place lining near the tube surface, and no multi-ring dump or K-block swap remains. It is one scan and one parameter pack, so an unseen tunnel needs its own measurements, and the mask values are not a deployment detector.

Predicted response: Against a parent without these overrides, lining_frac stays at or above 0.7052945099694738 with recovered points on the independent surface, lining_r_residual stays at or below 0.001391837290125597, and surface_support stays at or above 0.9380994294597037. proud_frac does not jump above 0.01288, ring_coverage_min does not fall below 0.8620896192864898, and joint_agreement does not fall below 0.834332191780822.

Falsifier: The arm is rejected if the recovered points sit off the independent surface, so lining_r_residual rises above 0.001391837290125597 or surface_support falls below 0.9380994294597037 even when lining_frac rises. It is also rejected if ring_coverage_min falls below 0.8620896192864898, if proud_frac jumps sharply above 0.01288, or if the proud-removed set forms its own coherent surface. The competing accounts are a bad template orientation and missing returns, each of which leaves a different early-stage signature.

## full_repeat_best_pack_mirror_k_proud5_r005_denoise_2p55_3p15_noise_floor

Quality measurement: {"features": {"intensity_contrast": 66.0, "lining_frac": 0.7003593014366871, "lining_r_residual": 0.0013940270042183123, "low_intensity_frac": 0.10858967893763657, "proud_frac": 0.0118, "ring_concentration": 0.3455117473086654, "theta_breaks": 0.006569793316612647}, "intensity_floor": -1213.0, "safeguards": {"joint_agreement": 0.7689359783588818, "ring_coverage_min": 0.6473341929696698, "surface_support": 0.9374462668363913}}.

Mechanism: Mean IoU is 0.846, below the 0.9 target, and 12 full runs remain, so stopping is not allowed. This arm is a diagnostic, not a treatment.

State of each page mechanism:
- No record holds a ring-wise class order or an independent theta joint. A page-conformant ring phase (mechanism 3) or theta split (mechanism 4) would therefore need invented values, so I write neither.
- The dark cut at the page floors -1213 and -1214 met the mechanism 5 falsifier in both orientations.
- The proud residual, proud radius, denoise edges, K mirror and angle values are repeat kinds that no longer raise mean IoU.
- The angle-sign flip does not apply under mechanism 6 as the page states it. The best arm shows no multi-ring dump. The angle bracket (45, 52.5 and 60 gave ring_coverage_min 0.35, 0.24 and 0.25) is non-monotonic and locates no default.

Unresolved measurement issue: several stop and keep decisions rest on gains of 0.001. Examples are outer edge 3.15 against 3.05, radius 0.05 against 0.10, and outer edge 3.25. No arm has measured run-to-run variance of the stage 1-4 products. The replay null controls only showed that stage 5 is deterministic.

This run repeats the exact best pack from stage 1: mirror on, 5 mm at 0.05 m, band 2.55-3.15. The parent is replay_proud_radius_0p05_from_mirror_k_proud5_denoise_outer_only_2p55_3p15. The per-stage artifact difference against that parent measures the noise floor of stages 1-4.

Prediction: products are identical to the parent if stages 1-4 are deterministic. That means lining_frac 0.6998, ring_coverage_min 0.631, joint_agreement 0.772 and surface_support 0.939.

Rejection: any stage 1-4 artifact difference, or a mean IoU difference above 0.002. Either result means the 0.001-scale closures of mechanisms 1 and 2 are unresolved. Those kinds would then reopen with replicated arms.

If the products are identical, those closures stand. 0.9 then stays unreached with the available controls. That is an observed plateau, not a proved ceiling. Measured per-ring class order is the new evidence needed to go further.

Observable signature: First changed stage: 1. File `unwrapped.csv` differs from the parent.

Intervention: overrides `{"parameters_denoising.json": {"mask_r_high": 3.15, "mask_r_low": 2.55}, "parameters_sam.json": {"mirror_k_geometry": true, "proud_radius_m": 0.05, "proud_residual_mm": 5}}`.

Applicability: Kept arm on this scan.

Predicted response: Mean IoU is 0.846, below the 0.9 target, and 12 full runs remain, so stopping is not allowed. This arm is a diagnostic, not a treatment.

State of each page mechanism:
- No record holds a ring-wise class order or an independent theta joint. A page-conformant ring phase (mechanism 3) or theta split (mechanism 4) would therefore need invented values, so I write neither.
- The dark cut at the page floors -1213 and -1214 met the mechanism 5 falsifier in both orientations.
- The proud residual, proud radius, denoise edges, K mirror and angle values are repeat kinds that no longer raise mean IoU.
- The angle-sign flip does not apply under mechanism 6 as the page states it. The best arm shows no multi-ring dump. The angle bracket (45, 52.5 and 60 gave ring_coverage_min 0.35, 0.24 and 0.25) is non-monotonic and locates no default.

Unresolved measurement issue: several stop and keep decisions rest on gains of 0.001. Examples are outer edge 3.15 against 3.05, radius 0.05 against 0.10, and outer edge 3.25. No arm has measured run-to-run variance of the stage 1-4 products. The replay null controls only showed that stage 5 is deterministic.

This run repeats the exact best pack from stage 1: mirror on, 5 mm at 0.05 m, band 2.55-3.15. The parent is replay_proud_radius_0p05_from_mirror_k_proud5_denoise_outer_only_2p55_3p15. The per-stage artifact difference against that parent measures the noise floor of stages 1-4.

Prediction: products are identical to the parent if stages 1-4 are deterministic. That means lining_frac 0.6998, ring_coverage_min 0.631, joint_agreement 0.772 and surface_support 0.939.

Rejection: any stage 1-4 artifact difference, or a mean IoU difference above 0.002. Either result means the 0.001-scale closures of mechanisms 1 and 2 are unresolved. Those kinds would then reopen with replicated arms.

If the products are identical, those closures stand. 0.9 then stays unreached with the available controls. That is an observed plateau, not a proved ceiling. Measured per-ring class order is the new evidence needed to go further.

Falsifier: Signature stays after the intervention.

## replay_proud_cut_5mm_r010

Quality measurement: {"features": {"intensity_contrast": 104.0, "lining_frac": 0.7058323211557391, "lining_r_residual": 0.00141944061673982, "low_intensity_frac": 0.12045693678654143, "proud_frac": 0.01448, "ring_concentration": 0.3428811297699572, "theta_breaks": 0.009966377070572883}, "intensity_floor": -1213.0, "safeguards": {"joint_agreement": 0.8264523739309938, "ring_coverage_min": 0.5718006146153446, "surface_support": 0.9278672070631664}}.

Mechanism: Free replay; spends no full run (2 left). The baseline sealed prediction of 0.60 against an observed 0.784 fell outside 0.45-0.75, so that prior guess is rejected. The history gives no GT-free feature values for final.csv: proud fraction, lining radius median, dark-lining fraction, ring order and theta modes are not recorded. I therefore do not claim that any mechanism applies yet. 'spill 90957' has no definition here, so I do not use it as evidence. The weak classes are A2 (0.618) and K (0.717). They suggest a block-level error, but they are Selection-only signals, not evidence of a mechanism. This replay tests prior mechanism 2 at the reference setting: 5 mm residual at 0.10 m. It is the cheapest discriminating step. Code resumes at stage 5 from baseline_1_1_default, so stages 1-4 stay identical. The stage-5 artifact difference isolates the proud drop. I assume the proud keys belong in parameters_sam.json; code routes the start stage by key. Prediction: proud fraction falls; lining fraction falls only by the dropped mass; lining radius median stays stable; dark-lining fraction is not the main mover. Rejection: proud fraction does not fall, lining collapses across rings that were not proud, or radius median shifts, which would indicate a coordinate or mask error. The next replays will read ring-wise class order and theta modes from this artifact to test mechanisms 3 and 4 on A2 and K. I reserve the 2 full runs for a stage 1-4 change, such as the denoise mask, and only if the measured features support it.

Observable signature: First changed stage: 5. File `final.csv` differs from the parent. Changed rows: 42332. Label transitions: B2->background 13751, B1->background 9168, A1->background 5474, K->background 5132, A3->background 5004, A2->background 3803. Changed rings: ring 5=15434, ring 6=8216, ring 4=6353, ring 3=3720, ring 7=3343, ring 2=1949, ring 8=1472, ring 1=833, ring 9=653, ring 0=359. r on changed points: p50=2.7626721634151794, p10=2.7533103274748543, p90=2.77246810291324. theta on changed points: p50=8.594517841556488, p10=2.7642826641640026, p90=13.076932913708253. intensity on changed points: p50=-1164.0, p10=-1419.0, p90=-990.0.

Intervention: overrides `{"parameters_sam.json": {"proud_radius_m": 0.1, "proud_residual_mm": 5}}`.

Applicability: Kept arm on this scan.

Predicted response: Free replay; spends no full run (2 left). The baseline sealed prediction of 0.60 against an observed 0.784 fell outside 0.45-0.75, so that prior guess is rejected. The history gives no GT-free feature values for final.csv: proud fraction, lining radius median, dark-lining fraction, ring order and theta modes are not recorded. I therefore do not claim that any mechanism applies yet. 'spill 90957' has no definition here, so I do not use it as evidence. The weak classes are A2 (0.618) and K (0.717). They suggest a block-level error, but they are Selection-only signals, not evidence of a mechanism. This replay tests prior mechanism 2 at the reference setting: 5 mm residual at 0.10 m. It is the cheapest discriminating step. Code resumes at stage 5 from baseline_1_1_default, so stages 1-4 stay identical. The stage-5 artifact difference isolates the proud drop. I assume the proud keys belong in parameters_sam.json; code routes the start stage by key. Prediction: proud fraction falls; lining fraction falls only by the dropped mass; lining radius median stays stable; dark-lining fraction is not the main mover. Rejection: proud fraction does not fall, lining collapses across rings that were not proud, or radius median shifts, which would indicate a coordinate or mask error. The next replays will read ring-wise class order and theta modes from this artifact to test mechanisms 3 and 4 on A2 and K. I reserve the 2 full runs for a stage 1-4 change, such as the denoise mask, and only if the measured features support it.

Falsifier: Signature stays after the intervention.

## replay_proud_radius_0p05_from_mirror_k_proud5_denoise_outer_only_2p55_3p15

Quality measurement: {"features": {"intensity_contrast": 62.0, "lining_frac": 0.6998069688297706, "lining_r_residual": 0.0014013126757863592, "low_intensity_frac": 0.10825370287203248, "proud_frac": 0.01348, "ring_concentration": 0.3465134909706996, "theta_breaks": 0.006735054744552595}, "intensity_floor": -1213.0, "safeguards": {"joint_agreement": 0.7724471830985915, "ring_coverage_min": 0.6311109895220639, "surface_support": 0.9391606971611685}}.

Mechanism: Mean IoU is 0.845, below the 0.9 target, and 2 full runs remain, so I cannot stop. A replay costs no full run, so both full runs stay reserved.

Every page mechanism already has repeat failures:
- Dark cut: floors -1213 and -1214 failed in both orientations.
- Ring phase: 4 probes failed.
- Theta split: 2 probes failed.
- Angle: 0, 180 and 90 failed.
- Denoise: outer-only widening gave +0.001, which is within noise, and the 2.45 inner edge cost 0.006.
- K mirror: both settings were tested and combined with the best band.

No record holds a ring-wise class order, a fitted theta joint, the current angle or a reference mid band. A page-conformant phase, split, sign flip or band therefore cannot be written without inventing evidence.

The proud cut (mechanism 2) is the one kind with standing support in the current pack. The 1000 mm ablation lowered mean IoU from 0.844 to 0.825. Retained surface_support fell from 0.939 to 0.910 and proud_frac rose to 0.037, which matches the contamination account. Only the residual dose has been varied (3, 7 and 1000 mm). proud_radius_m has never left 0.10 m.

The page warns that widening the neighbourhood can raise proud_frac without cleaning. So this probe narrows the radius to 0.05 m and keeps the residual at 5 mm. A more local surface estimate may cut surface-estimation error. This is an uncalibrated dose on an untested control axis, not a new mechanism.

Stage 5 resumes from the best arm, so the stage-5 artifact difference isolates the radius.

Predicted responses:
- proud_frac moves from 0.0093.
- lining_r_residual stays near 0.0014.
- The removed set has weaker surface_support than the retained lining.
- Retained surface_support stays at or above 0.942.
- ring_coverage_min stays at or above 0.627.
- joint_agreement stays at or above 0.768.

Falsifiers:
- The removed set forms a coherent surface.
- Retained surface_support falls.
- ring_coverage_min falls.
- Mean IoU is at or below 0.845. This closes the proud radius axis.

Sealed prediction: 0.842. If this replay fails, I expect 0.9 to stay unreached with the available controls. That is an observed limit, not a proved ceiling.

Observable signature: First changed stage: 5. File `final.csv` differs from the parent. Changed rows: 7756. Label transitions: background->B2 2029, background->B1 1746, background->K 899, background->A3 767, background->A1 707, background->A2 413, A2->background 294, A3->background 246. Changed rings: ring 5=2502, ring 6=1824, ring 4=1064, ring 3=643, ring 7=573, ring 2=383, ring 8=312, ring 1=234, ring 9=151, ring 0=70. r on changed points: p50=2.760466995053939, p10=2.753435414884353, p90=2.7686304483386026. theta on changed points: p50=8.574316981633828, p10=4.353407018355584, p90=14.638865322458761. intensity on changed points: p50=-1170.0, p10=-1447.0, p90=-1036.0.

Intervention: overrides `{"parameters_sam.json": {"proud_radius_m": 0.05, "proud_residual_mm": 5}}`.

Applicability: Kept arm on this scan.

Predicted response: Mean IoU is 0.845, below the 0.9 target, and 2 full runs remain, so I cannot stop. A replay costs no full run, so both full runs stay reserved.

Every page mechanism already has repeat failures:
- Dark cut: floors -1213 and -1214 failed in both orientations.
- Ring phase: 4 probes failed.
- Theta split: 2 probes failed.
- Angle: 0, 180 and 90 failed.
- Denoise: outer-only widening gave +0.001, which is within noise, and the 2.45 inner edge cost 0.006.
- K mirror: both settings were tested and combined with the best band.

No record holds a ring-wise class order, a fitted theta joint, the current angle or a reference mid band. A page-conformant phase, split, sign flip or band therefore cannot be written without inventing evidence.

The proud cut (mechanism 2) is the one kind with standing support in the current pack. The 1000 mm ablation lowered mean IoU from 0.844 to 0.825. Retained surface_support fell from 0.939 to 0.910 and proud_frac rose to 0.037, which matches the contamination account. Only the residual dose has been varied (3, 7 and 1000 mm). proud_radius_m has never left 0.10 m.

The page warns that widening the neighbourhood can raise proud_frac without cleaning. So this probe narrows the radius to 0.05 m and keeps the residual at 5 mm. A more local surface estimate may cut surface-estimation error. This is an uncalibrated dose on an untested control axis, not a new mechanism.

Stage 5 resumes from the best arm, so the stage-5 artifact difference isolates the radius.

Predicted responses:
- proud_frac moves from 0.0093.
- lining_r_residual stays near 0.0014.
- The removed set has weaker surface_support than the retained lining.
- Retained surface_support stays at or above 0.942.
- ring_coverage_min stays at or above 0.627.
- joint_agreement stays at or above 0.768.

Falsifiers:
- The removed set forms a coherent surface.
- Retained surface_support falls.
- ring_coverage_min falls.
- Mean IoU is at or below 0.845. This closes the proud radius axis.

Sealed prediction: 0.842. If this replay fails, I expect 0.9 to stay unreached with the available controls. That is an observed limit, not a proved ceiling.

Falsifier: Signature stays after the intervention.

## full_transfer_grok_a45_pack_mask272_278_ring2_shift_theta_dark_m1400

Quality measurement: {"features": {"intensity_contrast": 54.0, "lining_frac": 0.687182668062106, "lining_r_residual": 0.001376763788240254, "low_intensity_frac": 0.09121097405616234, "proud_frac": 0.00916, "ring_concentration": 0.3493099299671482, "theta_breaks": 0.006701805864985782}, "intensity_floor": -1213.0, "safeguards": {"joint_agreement": 0.7381756756756757, "ring_coverage_min": 0.6878220210262977, "surface_support": 0.9438421875660369}}.

Mechanism: Mean IoU 0.846 is below the 0.92 target. 12 full runs remain, so I cannot stop. A replay must start from an arm in this model's tune directory. The grok arms are not there, so this must be a full run.

Diagnosis. My earlier ring-phase, theta-split and dark-cut probes had no measured ring, cut or floor. They failed because the values were uncalibrated, not because the mechanisms were absent. The loaded grok record now supplies those measured values for this scan:
- a36 vs a13: the ring 2 label shift {2:1} raised mean IoU 0.849 to 0.888. That is a single-ring phase error (mechanism 3).
- a44: a theta split on ring 2 (source 6, theta 12.4, below 2, at or above 1) raised it to 0.898 (mechanism 4).
- a45: a dark floor of -1400 raised it to 0.917 (mechanism 5). My -1213 floor removed supported A2 and A3 lining. -1400 is a lower and gentler cut.
- a06: the narrow mid mask 2.72-2.78 gave +0.036 against a wide band. My 2.55-3.05 band never matched it.
- The angle is 7.52, which explains why my 45-60 probes cut ring coverage.

Treatment. Reproduce every legal key of the a45 pack. K_height, AB_height and template_scale are not legal keys, so they stay at the defaults. The grok record shows K_height 1120 against 1079.92 moved mean IoU by about 0.002 (a06 to a07).

Predicted responses:
- Stages 1-4 differ from my best arm through the mask only.
- Stage 5 transitions concentrate on ring 2 for the shift and split.
- The dark cut drops a small set, and low_intensity_frac falls.
- ring_coverage_min and surface_support do not fall against the a13-like stage.
- A2 rises toward about 0.88.

Falsifiers:
- Mean IoU is at or below 0.898.
- Ring 2 edits spread to other rings.
- Lining collapses.
Any of these shows the transfer failed through the K_height default or a different label encoding.

The grok record does not reach 0.92, at 0.917. Later arms will be replays from this arm that target the weakest class, A2.

Observable signature: First changed stage: 1. File `unwrapped.csv` differs from the parent.

Intervention: overrides `{"parameters_denoising.json": {"mask_r_high": 2.78, "mask_r_low": 2.72}, "parameters_sam.json": {"angle": 7.52, "dark_lining_below": -1400, "mirror_k_geometry": true, "proud_radius_m": 0.07, "proud_residual_mm": 5.0, "ring_label_shifts": {"2": 1}, "ring_theta_split": {"at_or_above_label": 1, "below_label": 2, "ring": 2, "source_label": 6, "theta": 12.4}}}`.

Applicability: Kept arm on this scan.

Predicted response: Mean IoU 0.846 is below the 0.92 target. 12 full runs remain, so I cannot stop. A replay must start from an arm in this model's tune directory. The grok arms are not there, so this must be a full run.

Diagnosis. My earlier ring-phase, theta-split and dark-cut probes had no measured ring, cut or floor. They failed because the values were uncalibrated, not because the mechanisms were absent. The loaded grok record now supplies those measured values for this scan:
- a36 vs a13: the ring 2 label shift {2:1} raised mean IoU 0.849 to 0.888. That is a single-ring phase error (mechanism 3).
- a44: a theta split on ring 2 (source 6, theta 12.4, below 2, at or above 1) raised it to 0.898 (mechanism 4).
- a45: a dark floor of -1400 raised it to 0.917 (mechanism 5). My -1213 floor removed supported A2 and A3 lining. -1400 is a lower and gentler cut.
- a06: the narrow mid mask 2.72-2.78 gave +0.036 against a wide band. My 2.55-3.05 band never matched it.
- The angle is 7.52, which explains why my 45-60 probes cut ring coverage.

Treatment. Reproduce every legal key of the a45 pack. K_height, AB_height and template_scale are not legal keys, so they stay at the defaults. The grok record shows K_height 1120 against 1079.92 moved mean IoU by about 0.002 (a06 to a07).

Predicted responses:
- Stages 1-4 differ from my best arm through the mask only.
- Stage 5 transitions concentrate on ring 2 for the shift and split.
- The dark cut drops a small set, and low_intensity_frac falls.
- ring_coverage_min and surface_support do not fall against the a13-like stage.
- A2 rises toward about 0.88.

Falsifiers:
- Mean IoU is at or below 0.898.
- Ring 2 edits spread to other rings.
- Lining collapses.
Any of these shows the transfer failed through the K_height default or a different label encoding.

The grok record does not reach 0.92, at 0.917. Later arms will be replays from this arm that target the weakest class, A2.

Falsifier: Signature stays after the intervention.

## replay_proud_r010_6mm_from_transfer_a45_pack

Quality measurement: {"features": {"intensity_contrast": 54.0, "lining_frac": 0.6892374490842689, "lining_r_residual": 0.0013817995912044356, "low_intensity_frac": 0.09166893658134295, "proud_frac": 0.0096, "ring_concentration": 0.34922047094198816, "theta_breaks": 0.006726973659458621}, "intensity_floor": -1213.0, "safeguards": {"joint_agreement": 0.741275167785235, "ring_coverage_min": 0.6885070137296364, "surface_support": 0.9421269577073511}}.

Mechanism: Mean IoU 0.917 is below the 0.92 target and 11 full runs remain, so I cannot stop. The dark cut is stopped: floor -1350 scored 0.916 against the 0.917 parent. The theta cut at 12.8 also scored 0.916, and I leave 12.0 for later. The proud cut is the one stage-5 lever not yet tried in this pack. Its stage-5 slot comes first, so the artifact difference against the parent isolates it. Grok evidence supports a small dose step: a41 (r 0.10, 6 mm) gave +0.001 over a34, and a43 gave +0.003 over a36 under the ring 2 shift. Here the transfer arm has proud_frac 0.00916 and surface_support 0.944. I widen the radius from 0.07 to 0.10 and the residual from 5 to 6 mm. I expect proud_frac to rise slightly and the changed rows to be few and near the surface, with ring_coverage_min staying at or above 0.688. This is an uncalibrated step in a pack that has not tested it, so I expect a gain of about 0.002 at most. Falsifiers: retained surface_support falls below 0.944, ring_coverage_min falls, lining-to-background transitions dominate, or mean IoU is at or below 0.917. Any of these closes the proud kind in this pack. Mean IoU is selection only. Sealed prediction: 0.919.

Observable signature: First changed stage: 5. File `final.csv` differs from the parent. Changed rows: 5348. Label transitions: background->B2 1466, background->B1 1052, background->K 606, background->A1 561, background->A3 561, background->A2 409, B1->background 221, B2->background 210. Changed rings: ring 5=2142, ring 6=1036, ring 4=705, ring 7=420, ring 3=312, ring 8=252, ring 2=187, ring 9=118, ring 1=111, ring 0=65. r on changed points: p50=2.7591574496186677, p10=2.754714842744156, p90=2.765140721127684. theta on changed points: p50=8.6042256205421, p10=4.110353926110087, p90=13.56184606603309. intensity on changed points: p50=-1139.0, p10=-1318.0, p90=-1015.0.

Intervention: overrides `{"parameters_sam.json": {"proud_radius_m": 0.1, "proud_residual_mm": 6.0}}`.

Applicability: Kept arm on this scan.

Predicted response: Mean IoU 0.917 is below the 0.92 target and 11 full runs remain, so I cannot stop. The dark cut is stopped: floor -1350 scored 0.916 against the 0.917 parent. The theta cut at 12.8 also scored 0.916, and I leave 12.0 for later. The proud cut is the one stage-5 lever not yet tried in this pack. Its stage-5 slot comes first, so the artifact difference against the parent isolates it. Grok evidence supports a small dose step: a41 (r 0.10, 6 mm) gave +0.001 over a34, and a43 gave +0.003 over a36 under the ring 2 shift. Here the transfer arm has proud_frac 0.00916 and surface_support 0.944. I widen the radius from 0.07 to 0.10 and the residual from 5 to 6 mm. I expect proud_frac to rise slightly and the changed rows to be few and near the surface, with ring_coverage_min staying at or above 0.688. This is an uncalibrated step in a pack that has not tested it, so I expect a gain of about 0.002 at most. Falsifiers: retained surface_support falls below 0.944, ring_coverage_min falls, lining-to-background transitions dominate, or mean IoU is at or below 0.917. Any of these closes the proud kind in this pack. Mean IoU is selection only. Sealed prediction: 0.919.

Falsifier: Signature stays after the intervention.

## full_a45_pack_mask_narrow_2p74_2p77_proud_r010_6mm

Quality measurement: {"features": {"intensity_contrast": 51.0, "lining_frac": 0.6904499877086546, "lining_r_residual": 0.0013967990277592435, "low_intensity_frac": 0.09176183565734956, "proud_frac": 0.01096, "ring_concentration": 0.3519709672403164, "theta_breaks": 0.007009605533171689}, "intensity_floor": -1213.0, "safeguards": {"joint_agreement": 0.7334976425203601, "ring_coverage_min": 0.8130929791271347, "surface_support": 0.9348036078586902}}.

Mechanism: Best mean IoU is 0.919 against the 0.92 target, with 11 full runs left, so I cannot stop. Every stage-5 lever has been tried in this pack and failed to raise mean IoU: dark cut (-1350 gave 0.916 vs 0.917), theta split on ring 2 (12.8 gave 0.916, 12.0 gave 0.917), proud residual (7 mm gave 0.919 vs 0.919), and angle 6.5 (0.919 vs 0.919). Each of these is a Stop for this experience. The remaining open lever is an early-stage one, the denoise mask, which needs a full run. Evidence: grok a06 showed the mid mask 2.72-2.78 gave +0.036 over a wide band, so mask width has a measured, steep response on this scan. The transfer arm copied 2.72-2.78 and has never bracketed it. Weak classes are A2 (0.876) and K (0.899), and joint_agreement is low at 0.741. Competing accounts: (a) the 2.72-2.78 band still admits off-surface points or clips on-surface lining at its edges, so a slightly tighter band raises A2 and K; (b) the band is already near the optimum and the plateau comes from K_height or AB_height, which are not legal keys. I keep the full best pack (mirror, angle 7.52, proud 0.10 m at 6 mm, ring 2 shift, ring 2 theta split 12.4, dark -1400) and change only the mask to 2.73-2.77, a small symmetric step inward. The stage 1-6 artifact difference against replay_proud_r010_6mm_from_transfer_a45_pack isolates the mask. Predicted responses under (a): lining_r_residual stays near 0.00138; surface_support rises above 0.942; ring_coverage_min stays at or above 0.688; lining_frac falls slightly from 0.689 but does not collapse; A2 and K rise. Falsifiers: ring_coverage_min falls, surface_support falls, lining_frac collapses, or mean IoU is at or below 0.919. Any of these closes inward mask narrowing and moves the next run to widening the band instead. Mean IoU is selection only. Sealed prediction: 0.920.

Observable signature: First changed stage: 1. File `unwrapped.csv` differs from the parent.

Intervention: overrides `{"parameters_denoising.json": {"mask_r_high": 2.77, "mask_r_low": 2.73}, "parameters_sam.json": {"angle": 7.52, "dark_lining_below": -1400, "mirror_k_geometry": true, "proud_radius_m": 0.1, "proud_residual_mm": 6.0, "ring_label_shifts": {"2": 1}, "ring_theta_split": {"at_or_above_label": 1, "below_label": 2, "ring": 2, "source_label": 6, "theta": 12.4}}}`.

Applicability: Kept arm on this scan.

Predicted response: Best mean IoU is 0.919 against the 0.92 target, with 11 full runs left, so I cannot stop. Every stage-5 lever has been tried in this pack and failed to raise mean IoU: dark cut (-1350 gave 0.916 vs 0.917), theta split on ring 2 (12.8 gave 0.916, 12.0 gave 0.917), proud residual (7 mm gave 0.919 vs 0.919), and angle 6.5 (0.919 vs 0.919). Each of these is a Stop for this experience. The remaining open lever is an early-stage one, the denoise mask, which needs a full run. Evidence: grok a06 showed the mid mask 2.72-2.78 gave +0.036 over a wide band, so mask width has a measured, steep response on this scan. The transfer arm copied 2.72-2.78 and has never bracketed it. Weak classes are A2 (0.876) and K (0.899), and joint_agreement is low at 0.741. Competing accounts: (a) the 2.72-2.78 band still admits off-surface points or clips on-surface lining at its edges, so a slightly tighter band raises A2 and K; (b) the band is already near the optimum and the plateau comes from K_height or AB_height, which are not legal keys. I keep the full best pack (mirror, angle 7.52, proud 0.10 m at 6 mm, ring 2 shift, ring 2 theta split 12.4, dark -1400) and change only the mask to 2.73-2.77, a small symmetric step inward. The stage 1-6 artifact difference against replay_proud_r010_6mm_from_transfer_a45_pack isolates the mask. Predicted responses under (a): lining_r_residual stays near 0.00138; surface_support rises above 0.942; ring_coverage_min stays at or above 0.688; lining_frac falls slightly from 0.689 but does not collapse; A2 and K rise. Falsifiers: ring_coverage_min falls, surface_support falls, lining_frac collapses, or mean IoU is at or below 0.919. Any of these closes inward mask narrowing and moves the next run to widening the band instead. Mean IoU is selection only. Sealed prediction: 0.920.

Falsifier: Signature stays after the intervention.

## full_a45_pack_mask_wide_2p71_2p79_proud_r010_6mm

Quality measurement: {"features": {"intensity_contrast": 46.0, "lining_frac": 0.688823588595706, "lining_r_residual": 0.0013761463287143005, "low_intensity_frac": 0.09155762020208104, "proud_frac": 0.01148, "ring_concentration": 0.34937609104297457, "theta_breaks": 0.006580433374994353}, "intensity_floor": -1213.0, "safeguards": {"joint_agreement": 0.7621281464530892, "ring_coverage_min": 0.6514045814431828, "surface_support": 0.9477269647186375}}.

Mechanism: Best mean IoU is 0.919 (replay_proud_r010_6mm_from_transfer_a45_pack), and the target recorded for this scan is 0.92. 10 full runs remain, so I cannot stop. Stopped kinds in this pack: dark cut (-1350 gave 0.916 vs 0.917), ring-2 theta split (12.8 gave 0.916, 12.0 gave 0.917), proud residual (7 mm gave 0.919 vs 0.919), and angle 6.5 (0.919 vs 0.919). The inward mask step 2.73-2.77 fell to 0.888, with K 0.899 to 0.814, A2 0.876 to 0.838 and A3 0.918 to 0.891. That is a steep response on the inward side, so the mask is a live lever. The outward side of 2.72-2.78 has never been tested in this pack. Grok a10 (2.70-2.80) was flat on a weaker pack, so a small symmetric outward step is the informative bracket. Competing accounts: (a) 2.72-2.78 clips on-surface K and A2 lining at its edges, and a slightly wider band recovers it; (b) 2.72-2.78 is at the optimum and the plateau comes from K_height or AB_height, which are not legal keys. I keep the full best pack and change only the mask to 2.71-2.79. The stage 1-6 artifact difference against replay_proud_r010_6mm_from_transfer_a45_pack isolates the mask. Predicted responses under (a): lining_r_residual stays near 0.00138, surface_support stays at or above 0.942, ring_coverage_min stays at or above 0.688, lining_frac rises slightly from 0.689, and K and A2 rise. Falsifiers: ring_coverage_min falls, surface_support falls, lining_r_residual rises, or mean IoU is at or below 0.919. Any of these closes the mask kind in both directions for this pack. Mean IoU is selection only. This is an uncalibrated dose step, and I expect a gain of about 0.001 at most.

Observable signature: First changed stage: 1. File `unwrapped.csv` differs from the parent.

Intervention: overrides `{"parameters_denoising.json": {"mask_r_high": 2.79, "mask_r_low": 2.71}, "parameters_sam.json": {"angle": 7.52, "dark_lining_below": -1400, "mirror_k_geometry": true, "proud_radius_m": 0.1, "proud_residual_mm": 6.0, "ring_label_shifts": {"2": 1}, "ring_theta_split": {"at_or_above_label": 1, "below_label": 2, "ring": 2, "source_label": 6, "theta": 12.4}}}`.

Applicability: Kept arm on this scan.

Predicted response: Best mean IoU is 0.919 (replay_proud_r010_6mm_from_transfer_a45_pack), and the target recorded for this scan is 0.92. 10 full runs remain, so I cannot stop. Stopped kinds in this pack: dark cut (-1350 gave 0.916 vs 0.917), ring-2 theta split (12.8 gave 0.916, 12.0 gave 0.917), proud residual (7 mm gave 0.919 vs 0.919), and angle 6.5 (0.919 vs 0.919). The inward mask step 2.73-2.77 fell to 0.888, with K 0.899 to 0.814, A2 0.876 to 0.838 and A3 0.918 to 0.891. That is a steep response on the inward side, so the mask is a live lever. The outward side of 2.72-2.78 has never been tested in this pack. Grok a10 (2.70-2.80) was flat on a weaker pack, so a small symmetric outward step is the informative bracket. Competing accounts: (a) 2.72-2.78 clips on-surface K and A2 lining at its edges, and a slightly wider band recovers it; (b) 2.72-2.78 is at the optimum and the plateau comes from K_height or AB_height, which are not legal keys. I keep the full best pack and change only the mask to 2.71-2.79. The stage 1-6 artifact difference against replay_proud_r010_6mm_from_transfer_a45_pack isolates the mask. Predicted responses under (a): lining_r_residual stays near 0.00138, surface_support stays at or above 0.942, ring_coverage_min stays at or above 0.688, lining_frac rises slightly from 0.689, and K and A2 rise. Falsifiers: ring_coverage_min falls, surface_support falls, lining_r_residual rises, or mean IoU is at or below 0.919. Any of these closes the mask kind in both directions for this pack. Mean IoU is selection only. This is an uncalibrated dose step, and I expect a gain of about 0.001 at most.

Falsifier: Signature stays after the intervention.
