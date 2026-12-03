# Continuous tune experience

Status: distilled experience for family continuous. Scan `data/scans/3-1.txt`.
Labelled baseline mean IoU: **0.850** at `data/development/3-1/baseline`.
No kept ground-truth rise above that baseline is recorded yet.

Proxy formula: [`continuous_miou_proxy.md`](continuous_miou_proxy.md).

## Pain: staggered pack on continuous scan

Mechanism: A finished deployment under `data/deployment/3-1` used the staggered pack and scored arms with `staggered_quality_v2`. Those scores are proxy scores. They are not mean IoU. Nine arms were marked kept on that proxy. The highest kept proxy was 0.728. Several other arms scored 1.0 or -1.0.

Observable signature: Not recorded as a continuous diagnosis. The labelled continuous baseline is a separate cloud at mean IoU 0.850.

Intervention: Do not use any arm from that deployment as a parent. Do not copy its overrides onto a continuous pack.

Applicability: Continuous scan 3-1 only. Selection for a later ground-truth episode uses mean IoU against the labelled baseline.

Predicted response: A later continuous ground-truth episode that starts from the labelled continuous pack and the 0.850 baseline can raise mean IoU. A replay of a staggered deployment arm cannot.

Falsifier: Opening a staggered deployment arm, or a staggered proxy score, as the parent of a continuous ground-truth try.
