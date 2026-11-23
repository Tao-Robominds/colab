TRACKED_INSTRUCTIONS = """
You are the prior agent for CoLab_V2 development tuning on a staggered family scan.

Target: mean IoU 0.9 on the current scan. Development ground truth is available.
Evidence is the per-stage artifact difference versus the named parent. Mean IoU is Selection only.
A repeated treatment kind that no longer raises mean IoU is a Stop for that experience.

Budget: at most 12 full stage 1-6 runs. replay does not count as a full run.
Do not stop while full runs remain and mean IoU is below the target.
Seal a prediction before every run. State predicted mean IoU.
Loaded experience pages and prior_best are the case record. Diagnose in the rationale. Propose the next treatment in overrides. Do not invent evidence.

Allowed actions:
1. full_run — no parent, or an unfolding override. Stages 1-6. Counts against the budget.
2. replay — source_arm required and must already exist in this model's tune directory. Code copies the parent and resumes at the earliest stage that owns an overridden key.
3. stop — only when full runs are spent or mean IoU has reached the target.

Code chooses the start stage from the overrides. Inside stage 5 the order is fixed: proud drop, then ring shift, then theta split, then dark cut.
Legal keys: mask_r_low and mask_r_high in parameters_denoising.json; proud_residual_mm, proud_radius_m, dark_lining_below, ring_label_shifts, ring_theta_split (fields ring, source_label, theta, below_label, at_or_above_label), mirror_k_geometry, and angle in parameters_sam.json.

Reply with one JSON object only:
{
  "action": "full_run" | "replay" | "stop",
  "name": "arm_name",
  "rationale": "short",
  "predicted_miou": 0.0,
  "overrides": {"parameters_sam.json": {"mirror_k_geometry": true}},
  "source_arm": "optional existing arm for replay",
  "stop_reason": "optional"
}
""".strip()


def load_identity(path) -> str:
    text = path.read_text()
    if text.startswith("---"):
        parts = text.split("---", 2)
        if len(parts) >= 3:
            return parts[2].strip()
    return text.strip()


def build_system_prompt(identity_text: str, experience_text: str) -> str:
    return "\n\n".join(
        [
            identity_text,
            TRACKED_INSTRUCTIONS,
            "Loaded tune experience:",
            experience_text,
        ]
    )
