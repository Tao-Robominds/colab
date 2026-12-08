# Best

Open this file before a run. One section per family.
The best is the parent. A best never falls.

## staggered

- scan: 1-1
- case: staggered
- pack: `configs/families/staggered`
- floor: 0.784
- best: 0.922
- arm: `data/development/1-1/gemini-3.5-flash/tune/replay_angle_7p55_on_best_dark_m1380`

### Gain

- 0.784 -> 0.921 | mask_r_low=2.7; mask_r_high=2.79; angle=7.52; dark_lining_below=-1400; mirror_k_geometry=True; proud_radius_m=0.1; proud_residual_mm=6.0; ring_label_shifts={'2': 1}; ring_theta_split={'ring': 2, 'source_label': 6, 'theta': 12.4, 'below_label': 2, 'at_or_above_label': 1} | Testing a hybrid denoise mask of 2.70-2.79 on the best Sol pack configuration. This hybrid balances K-block and A2-block preservation from the 2.70 inner boundary with the Background spill reduction of the 2.79 outer boundary to cross 0.920 mIoU. | arm=`full_sol_pack_mask270_279`
- 0.921 -> 0.922 | dark_lining_below=-1380 | Replaying the best arm full_sol_pack_mask270_279 with a slightly shallower dark lining cutoff of -1380 to cut out low-intensity noise, aiming to further lift the bottleneck A2-block and K-block classes. | arm=`replay_dark_m1380_on_sol_pack_mask270_279`
- 0.653 -> 0.864 | mask_r_high=2.86 | refinement stage-6 on `1-3` | arm=`outer_edge_2p86_fill_probe`
- 0.602 -> 0.903 | proud_residual_mm=22.0 | refinement stage-6 on `1-5` | arm=`proud_residual_22mm_on_dark1700_best`
- 0.704 -> 0.867 | dark_lining_below=-1520; proud_residual_mm=13.0 | refinement stage-6 on `2-2` | arm=`fill_deep_dark_m1520_proud13`
- 0.729 -> 0.909 | maxLineGap_horizontal=30; maxLineGap_oblique=55 | refinement stage-6 on `2-5` | arm=`hough_gap_bridge_fill`
- 0.774 -> 0.780 | K_height=1060.0; template_scale=1.02 | refinement stage-6 on `1-2` | arm=`ga_K_height_1060.0_template_scale_1.02`
- 0.863 -> 0.867 | mask_r_low=2.5 | refinement stage-6 on `1-3` | arm=`ga_mask_r_low_2.5`
- 0.672 -> 0.845 | maxLineGap_oblique=35 | refinement stage-6 on `2-2` | arm=`ga_maxLineGap_oblique_35`

### Pain

- none yet

## complex

- scan: 5-1
- case: complex
- pack: `configs/families/complex`
- floor: 0.818
- best: 0.869
- arm: `data/development/5-1/grok/tune/replay_proud_r010_6mm_on_parent_band_3p72_3p85`

### Gain

- 0.818 -> 0.838 | mask_r_low=3.72; mask_r_high=3.85 | Seeded from deployment arm that beat the labelled baseline under post-hoc GT. Denoise band 3.72-3.85 is the only change from the complex pack. | arm=`parent_band_3p72_3p85`
- 0.838 -> 0.869 | proud_radius_m=0.1; proud_residual_mm=6.0 | Proud cut alone on the kept denoise band. | arm=`replay_proud_r010_6mm_on_parent_band_3p72_3p85`
- 0.784 -> 0.821 | K_height=1200.0; maxLineGap_oblique=75; proud_residual_mm=24.0 | refinement stage-6 on `4-4` | arm=`ga_K_height_1200.0_maxLineGap_oblique_75_proud_residual_mm_24.0`
- 0.775 -> 0.794 | maxLineGap_oblique=65 | refinement stage-6 on `5-5` | arm=`ga_maxLineGap_oblique_65`

### Pain

- none yet

## continuous

- scan: 3-1
- case: continuous
- pack: `configs/families/continuous`
- floor: 0.850
- best: 0.902
- arm: `data/development/3-1/grok/tune/replay_proud_r010_6mm_on_replay_proud_r010_4mm_on_replay_crop_taper_800_on_replay_k_height_860_on_replay_k_height_840_on_replay_template_scale_1p02_on_best`

### Gain

- 0.850 -> 0.861 | mirror_k_geometry=False | K FN is mostly Background on ring 1 / theta [8.5,10); try opposite mirror. | arm=`replay_mirror_off_from_baseline`
- 0.861 -> 0.872 | template_scale=1.02 | Grow K/AB templates; residual K/B1 FN is Background. | arm=`replay_template_scale_1p02_on_best`
- 0.872 -> 0.874 | K_height=840.0 | K height micro-step above 823.8 for residual K FN. | arm=`replay_k_height_840_on_replay_template_scale_1p02_on_best`
- 0.874 -> 0.879 | K_height=860.0 | K height step above 840 on the current parent. | arm=`replay_k_height_860_on_replay_k_height_840_on_replay_template_scale_1p02_on_best`
- 0.879 -> 0.880 | crop_taper_mm=800 | Increase crop taper on the current parent. | arm=`replay_crop_taper_800_on_replay_k_height_860_on_replay_k_height_840_on_replay_template_scale_1p02_on_best`
- 0.880 -> 0.896 | proud_radius_m=0.1; proud_residual_mm=4.0 | Stage-5 proud lining drop; continuous finds its own residual. | arm=`replay_proud_r010_4mm_on_replay_crop_taper_800_on_replay_k_height_860_on_replay_k_height_840_on_replay_template_scale_1p02_on_best`
- 0.896 -> 0.902 | proud_radius_m=0.1; proud_residual_mm=6.0 | Stage-5 proud lining drop residual 6mm at radius 0.10. | arm=`replay_proud_r010_6mm_on_replay_proud_r010_4mm_on_replay_crop_taper_800_on_replay_k_height_860_on_replay_k_height_840_on_replay_template_scale_1p02_on_best`
- 0.631 -> 0.634 | angle=6.27 | refinement stage-6 on `3-2` | arm=`ga_angle_6.27`
- 0.622 -> 0.629 | mask_r_low=2.88 | refinement stage-6 on `3-4` | arm=`ga_mask_r_low_2.88`
- 0.845 -> 0.847 | AB_height=1200.0; maxLineGap_oblique=25; angle=6.27 | refinement stage-6 on `3-7` | arm=`ga_AB_height_1200.0_maxLineGap_oblique_25_angle_6.27`
- 0.723 -> 0.724 | grad_threshold=0.19 | refinement stage-6 on `3-8` | arm=`ga_grad_threshold_0.19`

### Pain

- mask_theta_low 1.55->1.20 | 0.850 -> 0.642 | do not move the theta gate this far on a working 0.850 pack | arm=`full_theta_low_1p20_from_baseline`
- mask_r_high 3.00->2.97 | 0.850 -> 0.209 | do not move mask_r_* on a working 0.850 pack; it also resets the SAM depth scale | arm=`full_band_2p85_2p97_from_baseline`
- mask_r_low 2.85->2.82 | 0.850 -> 0.239 | do not move mask_r_* on a working 0.850 pack; it also resets the SAM depth scale | arm=`full_band_2p82_3p00_from_baseline`
