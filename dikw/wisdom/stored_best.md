# Stored best

Open this file before a run. One section per family.
The stored best is the parent. A stored best never falls.

## staggered

- scan: 1-1
- case: staggered
- pack: `configs/families/staggered`
- floor: 0.784
- stored best: 0.922
- arm: `data/development/1-1/gemini-3.5-flash/tune/replay_angle_7p55_on_best_dark_m1380`

### Gain

- 0.784 -> 0.921 | mask_r_low=2.7; mask_r_high=2.79; angle=7.52; dark_lining_below=-1400; mirror_k_geometry=True; proud_radius_m=0.1; proud_residual_mm=6.0; ring_label_shifts={'2': 1}; ring_theta_split={'ring': 2, 'source_label': 6, 'theta': 12.4, 'below_label': 2, 'at_or_above_label': 1} | Testing a hybrid denoise mask of 2.70-2.79 on the best Sol pack configuration. This hybrid balances K-block and A2-block preservation from the 2.70 inner boundary with the Background spill reduction of the 2.79 outer boundary to cross 0.920 mIoU. | arm=`full_sol_pack_mask270_279`
- 0.921 -> 0.922 | dark_lining_below=-1380 | Replaying the best arm full_sol_pack_mask270_279 with a slightly shallower dark lining cutoff of -1380 to cut out low-intensity noise, aiming to further lift the bottleneck A2-block and K-block classes. | arm=`replay_dark_m1380_on_sol_pack_mask270_279`

### Pain

- none yet

## complex

- scan: 5-1
- case: complex
- pack: `configs/families/complex`
- floor: 0.818
- stored best: 0.869
- arm: `data/development/5-1/grok/tune/replay_proud_r010_6mm_on_parent_band_3p72_3p85`

### Gain

- 0.818 -> 0.838 | mask_r_low=3.72; mask_r_high=3.85 | Seeded from deployment arm that beat the labelled baseline under post-hoc GT. Denoise band 3.72-3.85 is the only change from the complex pack. | arm=`parent_band_3p72_3p85`
- 0.838 -> 0.869 | proud_radius_m=0.1; proud_residual_mm=6.0 | Proud cut alone on the kept denoise band. | arm=`replay_proud_r010_6mm_on_parent_band_3p72_3p85`

### Pain

- none yet

## continuous

- scan: 3-1
- case: continuous
- pack: `configs/families/continuous`
- floor: 0.850
- stored best: 0.850
- arm: `data/development/3-1/baseline`

### Gain

- 0.850 -> 0.850 | labelled baseline | stored best is the baseline | arm=`data/development/3-1/baseline`

### Pain

- none yet
