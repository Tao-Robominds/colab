# Architecture audit

Architecture contract bugs and fixes.
Historic entries stay. Set status to `solved` when the bug is fixed.
`close_plan` auto-repairs findings that have a repair, then re-scans.
Remaining open findings must be fixed at once, then re-run `close_plan`.

## diagnose_arm_class6

- status: solved
- inconsistency: `diagnose_arm` was locked to the 7-class map.

### What it is trying to do

- Name each class id for a 7-segment complex schema.

### Where it stops making sense

- Scan 3-1 uses a 6-class schema.
- On scan 3-1, class 6 is B2.

## rebuild_shelves_complex_hardcoded

- status: solved
- inconsistency: `rebuild_gt_shelves` hardcoded Family `complex` for every tunnel.

### What it is trying to do

- Write one shelf format for GT arms.

### Where it stops making sense

- 3-1 is continuous and 6-class.
- Shelf headers and refs must follow the family.

## missing_plan_rules

- status: solved
- inconsistency: Shared plan stop rules were not in one module.

### What it is trying to do

- Share stop rules across gt_push families.

### Where it stops making sense

- Without shared rules, plan end and budget reset drift.

## continuous_sam_ungated

- status: solved
- inconsistency: `filter_overrides` did not reject continuous-unsupported SAM keys.

### What it is trying to do

- Allow only knobs the continuous SAM stage applies.

### Where it stops making sense

- continuous/5_sam.py does not apply proud, dark, or ring split keys.

## instructions_gain_pain_owner

- status: solved
- inconsistency: Docs said close_plan writes gain and pain directly.

### What it is trying to do

- Record gain and pain when a plan ends.

### Where it stops making sense

- `write_stored_best` owns the gain/pain write into stored_best.md.

## continuous_cleaner_skips_kept_tip

- status: solved
- inconsistency: The stored-best writer did not discover the highest kept tip for continuous.

### What it is trying to do

- Write stored_best from the labelled seed arm.

### Where it stops making sense

- A kept rise above the seed must become the stored best.
- close_plan must promote that tip when `write_stored_best` misses it.

## stored_best_lags_kept_tip

- status: solved
- inconsistency: `stored_best.md` lagged a kept tip on disk (continuous stored=0.850 tip=0.872).

### What it is trying to do

- Record the parent score after a plan ends.

### Where it stops making sense

- The highest kept mean IoU on disk is the stored best.
- A stale stored best opens the next plan on the wrong parent.
