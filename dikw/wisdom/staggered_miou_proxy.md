# Staggered mean IoU proxy

Status: `development_fit_pending`. Family staggered. Scan `data/scans/1-1.txt`.

Try rule: keep a try only if the proxy score rises versus the parent cloud **and** no safeguard falls among `surface_support`, `joint_agreement`, and `ring_coverage_min`. Leave-one-arm-out MAE (v2): **0.033**. In-sample MAE (v2): **0.032**. A proxy rise smaller than that error is noise, not a win. Do not load this page as accepted wisdom.

## v1

```json
{
  "proxy_id": "staggered_quality_v1",
  "target": "final_3d_semantic_miou",
  "status": "development_fit_pending",
  "scope": {
    "family": "staggered",
    "scan": "data/scans/1-1.txt",
    "case_id": "1-1",
    "group_id": "1-1",
    "rows": [
      "data/development/1-1/gemini-3.5-flash/tune",
      "data/development/1-1/gpt-5.6-sol/tune",
      "data/development/1-1/grok/tune",
      "data/development/1-1/opus/tune"
    ]
  },
  "feature_ids": [
    "lining_frac",
    "lining_r_residual",
    "proud_frac",
    "intensity_contrast",
    "low_intensity_frac",
    "ring_concentration",
    "theta_breaks"
  ],
  "safeguard_ids": [
    "surface_support",
    "joint_agreement",
    "ring_coverage_min"
  ],
  "centres": [
    0.6739119434252995,
    0.0014325770116142454,
    0.010806545454545454,
    52.49090909090909,
    0.09283835091675921,
    0.356929388878283,
    0.015686437207470438
  ],
  "scales": [
    0.09758995122749747,
    0.00042375380969773233,
    0.004267020343468056,
    35.56447294052296,
    0.01701911330569777,
    0.06529959689739252,
    0.05636427180971618
  ],
  "weights": [
    0.04874390772695847,
    0.10999132374019738,
    -0.0033951306694866706,
    -0.16347545315645984,
    0.0066367328365361175,
    -0.16205146656670127,
    -0.18282899346824427
  ],
  "intercept": 0.8527127272727273,
  "evidence_contract_digest": "staggered-quality-proxy-v1",
  "backend": "staggered_quality",
  "validation_receipt": "development_fit_pending",
  "fit_rows_digest": "4b0f9efdbbcd3db8078806386c8c28995d7c0b88568d8ca251e2307fb75d896e",
  "n_rows": 275,
  "in_sample_mae": 0.035560416447506654,
  "leave_one_arm_out_mae": 0.04009329744379181,
  "best_run_id": "gemini-3.5-flash/full_transfer_opus_best_pack_mask271_279",
  "best_observed_miou": 0.919,
  "best_proxy_score": 0.9279687087102272,
  "equation": "clip(intercept + sum(weight_i * (x_i - centre_i) / scale_i), 0, 1)",
  "notes": "Quality proxy fitted on GT-free measurements of final.csv from data/development/1-1/gemini-3.5-flash/tune, data/development/1-1/gpt-5.6-sol/tune, data/development/1-1/grok/tune, data/development/1-1/opus/tune. Score features only enter fit_proxy. surface_support, joint_agreement, and ring_coverage_min are validity checks stored per arm and are not score inputs. Arms without intensity are dropped. Ground truth is the training target only. In-sample and leave-one-arm-out MAE are still one scan. Leave-one-arm-out is not an unseen tunnel. Not a released proxy. Not accepted wisdom.",
  "deployment_correction": {
    "kind": "ring_concentration_deficit_hinge",
    "ring_concentration_floor": 0.33606529058718804,
    "deficit_scale": 0.06529959689739252,
    "deficit_weight": -2.4064608728641654,
    "absolute_min_including_wrap_theta": 0.2957349842117403,
    "source_arm": "mth_11p0",
    "source_scan": "data/scans/2-1.txt",
    "source_gt_mean_iou": 0.68,
    "note": "Seven linear weights stay frozen. Closed wrap_theta rows set the absolute development min (~0.296); the support floor excludes them. Below that floor, one hinge weight on max(0, floor - ring_concentration) is solved so mth_11p0 scores its ground-truth mIoU. On the 1-1 / 2-1 cluster the hinge is zero. Status remains development_fit_pending."
  }
}
```

## v2

```json
{
  "proxy_id": "staggered_quality_v2",
  "target": "final_3d_semantic_miou",
  "status": "development_fit_pending",
  "scope": {
    "family": "staggered",
    "scan": "data/scans/1-1.txt",
    "case_id": "1-1",
    "group_id": "1-1",
    "rows": [
      "data/development/1-1/gemini-3.5-flash/tune",
      "data/development/1-1/gpt-5.6-sol/tune",
      "data/development/1-1/grok/tune",
      "data/development/1-1/opus/tune"
    ]
  },
  "feature_ids": [
    "lining_frac",
    "lining_r_residual",
    "proud_frac",
    "intensity_contrast",
    "low_intensity_frac",
    "ring_concentration",
    "theta_breaks",
    "ring_concentration_deficit"
  ],
  "safeguard_ids": [
    "surface_support",
    "joint_agreement",
    "ring_coverage_min"
  ],
  "centres": [
    0.6739119434252995,
    0.0014325770116142454,
    0.010806545454545454,
    52.49090909090909,
    0.09283835091675921,
    0.356929388878283,
    0.015686437207470438,
    0.0008438777206619484
  ],
  "scales": [
    0.09758995122749747,
    0.00042375380969773233,
    0.004267020343468056,
    35.56447294052296,
    0.01701911330569777,
    0.06529959689739252,
    0.05636427180971618,
    0.005651470922101425
  ],
  "weights": [
    0.07142985337041118,
    0.07175482662861879,
    -0.007902723929157396,
    -0.0852122380044408,
    -0.013151957714986635,
    -0.12705888635405072,
    -0.08915467059562276,
    -0.049279152822938085
  ],
  "intercept": 0.8527127272727272,
  "evidence_contract_digest": "staggered-quality-proxy-v2",
  "backend": "staggered_quality",
  "validation_receipt": "development_fit_pending",
  "fit_rows_digest": "531c0d76ea5ded58ca385ed8a14431d75da9e97058355584ccd797e772eba7c5",
  "n_rows": 275,
  "in_sample_mae": 0.03165819459719592,
  "leave_one_arm_out_mae": 0.032688445213469614,
  "best_run_id": "gemini-3.5-flash/replay_grok_proud_on_opus_pack",
  "best_observed_miou": 0.917,
  "best_proxy_score": 0.9132814679480403,
  "equation": "clip(intercept + sum(weight_i * (x_i - centre_i) / scale_i), 0, 1)",
  "notes": "Quality proxy v2 fitted on 1-1 only. Eighth feature is ring_concentration_deficit = max(0, floor - ring_concentration), where floor is the minimum ring_concentration among non-wrap_theta 1-1 arms. No 2-1 labels enter the fit. No deployment_correction hinge. Not a released proxy. Not accepted wisdom.",
  "ring_concentration_floor": 0.33606529058718804,
  "wrap_theta_gate": {
    "passed": true,
    "standing_mae": 0.08406413581276975,
    "v2_mae": 0.011156968714347142
  },
  "verification": {
    "leave_one_arm_out_mae_1_1": 0.032688445213469614,
    "standing_leave_one_arm_out_mae_1_1": 0.04009329744379181,
    "holdout_mae_2_1_v2": 0.033554499251405814,
    "holdout_mae_2_1_standing_predict": 0.022436539037959162,
    "argmax_2_1": {
      "arm": "replay_proud_radius_0p05_from_mirror_k_proud5_denoise_outer_only_2p55_3p15",
      "proxy_score": 0.8830180722400581,
      "gt_mean_iou": 0.847,
      "best_gt_mean_iou": 0.851,
      "gap_to_best_gt": 0.0040000000000000036
    },
    "n_holdout_arms": 72
  }
}
```
