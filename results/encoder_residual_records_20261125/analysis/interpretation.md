# S0 decoder / ES0 encoder comparison

Three fixed seeds, 577 fitting / 218 scene-disjoint validation. No new test evaluation.

ES0 AbsRel 0.104583 versus S0 0.099848: +4.74% relative error.
Boundary F1 +0.002720 and boundary-band AbsRel -0.000954 are small average changes; their paired scene intervals include zero.
AbsRel difference CI also includes zero; report higher error on this fixed validation set, not proven population-wide inferiority.
Delta1 is lower by 0.036951; exploratory paired scene interval [-0.075065,-0.001706], without multiplicity correction.

All three runs have lower fitting loss but worse final validation AbsRel than the selected best point. These are signs consistent with overfitting/validation instability, not just the existence of a train/validation gap.
Best epochs 22/36/40; final epochs 32/46/50. One AMP overflow in seed320114 occurred after its best point; the skipped optimizer step and scaler recovery are retained.

ES0 30,737 trainable parameters versus S0 28,689. ES0 training peak allocated memory 442.92 MiB; three training/scoring runs total 26.84 minutes (excludes cache loading/extraction).
Same-session batch1 cached-refiner medians: S0 0.9235 ms, ES0 0.9951 ms; excludes foundation and IO. Do not call these full UniDepth pipeline latency.

Important source limit: S0 decoder init is derived from the block3 input branch plus camera conditioning; ES0 uses block12. This is a complete feature-source comparison, not a pure before/after-decoder transformation.

At this stage, F3 remained selected. The remaining encoder counterparts had not yet been evaluated, so this record made no queue-wide selection.

| NYUv2 sample | Viewed observation |
|---|---|
| 0005 | ES0 has higher error than S0 on the tabletop and parts of the background. Most contours look unchanged, and missing boundaries such as the whiteboard are not recovered; a slightly higher boundary F1 does not replace the boundary-band depth-error measure. |
| 0598 | ES0 lowers error across large wall, floor, and tabletop regions relative to S0, but thin sofa and table-leg structures remain missing. AbsRel improves on this image while boundary F1 falls. |
| 1440 | ES0 reduces wall error relative to S0, but both remain worse overall than the original B0. High errors on the chair back and countertop remain, with little change in the boundary map. |
| 0226 | ES0 reduces S0's depth overestimate in the distant background, but large high-error areas remain around the person and furniture. Thin structures such as branches still mismatch, and boundary F1 is nearly unchanged. |
| 0246 | ES0 predicts parts of the distant background as closer, increasing errors near the wall, ceiling, and shelves. Improvements in some right-side areas do not offset the overall regression. |
| 0080 | ES0 slightly reduces large-region error, but the fixed threshold detects fewer shelf boundaries than S0, so boundary F1 falls. All three methods miss most GT shelf contours. |
