# 3-1 deployment proxy measurements

Status: closed. Scan `data/scans/3-1.txt`. Family `continuous`.

A finished deployment scored 113 arms with `staggered_quality_v2`. Those scores are not mean IoU.
The labelled continuous baseline remains **0.850** at `data/development/3-1/baseline`.

Pain and stop rule: [`dikw/wisdom/continuous_tune_experience.md`](../wisdom/continuous_tune_experience.md).
Proxy note: [`dikw/wisdom/continuous_miou_proxy.md`](../wisdom/continuous_miou_proxy.md).

Do not reopen the arm list. Do not use a deployment arm as a parent for a continuous ground-truth try.
