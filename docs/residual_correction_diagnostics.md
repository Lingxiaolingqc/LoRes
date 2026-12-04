# What does the Residual correct?

This post-hoc analysis explains the existing final study. It uses the frozen validation-best checkpoints at 577 fitting images, seeds 320112/320113/320114, and all 654 official test images. It does not retrain, tune thresholds, change model selection, or replace the earlier results. The test set has already been inspected.

## Comparisons

| Route | Before | After | Meaning |
|---|---|---|---|
| R | Original UniDepth B0 | Frozen F3 Residual output | Correction of the original model |
| S | Its matching frozen LoRA-best parent | Parent plus trained Residual | Added correction after LoRA |
| J | The jointly trained checkpoint's own adapted base depth | That depth plus its Residual | Dependence on the residual branch within co-adapted weights |

J with its branch removed is an inference intervention, not an independently trained LoRA-only baseline. Independently trained L remains the fair training-route comparison. S parent checkpoint hashes must match the recorded L checkpoint.

## Measurements

The script captures the actual additive network output before the positivity floor, retains its native resolution for fixed examples, and upsamples it exactly as inference does. It verifies `prediction = max(before + delta, 0.001)` at every pixel. The raw signed correction is measured in meters. Red means farther; blue means nearer.

Error gain uses the existing course crop, GT mask and prediction clipping to [0.001, 10] m:

`gain = (abs(clipped_before - GT) - abs(clipped_after - GT)) / GT`.

Positive gain is improvement. Corrections and error gains have separate color maps because a large change need not be useful. Fixed panels show all three existing IDs (0001, 0770, 1449), seed 320112. Display ranges are fixed at +/-0.5 m for correction and +/-0.15 for AbsRel gain.

For the full course region, the existing 2-pixel GT boundary band and its complement, report mean correction magnitude, signed quantiles, error gain, positive benefits, negative harms and improved/worsened/unchanged pixel fractions. The improvement tolerance is 1e-6 AbsRel. Regional contributions use the full GT denominator and add to the full-image gain; regional mean errors use their own region sizes.

A Gaussian high-pass diagnostic (sigma 8 pixels at 480x640) measures `RMS(delta - Gaussian(delta)) / RMS(delta)`. This is a scale-dependent roughness measure, not an orthogonal energy fraction. An all-zero correction has undefined roughness and is counted explicitly. It does not prove recovery or loss of a semantic boundary.

R/L overlap counts pixels improved over B0 by both, only R, only L or neither. Conditional overlap does not by itself prove redundancy. S is separately evaluated against its actual parent, including regions L already improved and regions it did not. J's own base is evaluated with the same dense and boundary metrics before adding its branch.

Image-level diagnostic quantities are averaged equally across 654 images, then across three seeds, with sample SD. Conditional overlap rates pool pixels within each seed. These descriptive observations supplement the earlier scene-bootstrap performance comparisons; they are not new model-selection tests.

## Reproduction

Requires the completed final study, original data/weights and saved best checkpoints. The script checks checkpoint identities, relevant historical numerical source, unchanged model buffers, and agreement with every saved per-image AbsRel/RMSE/delta1. It also checks the saved fixed predictions. The historical relocation of `log_edge_strength` is accepted only after verifying that its function syntax and the importing module are unchanged except for the import path.

```powershell
$py = ".\.venv-cuda\Scripts\python.exe"
& $py -X utf8 scripts/part3_improvement/analyze_residual_corrections.py infer
& $py -X utf8 scripts/part3_improvement/analyze_residual_corrections.py summarize
& $py -X utf8 scripts/part3_improvement/analyze_residual_corrections.py clean
```

Configuration: `configs/residual_diagnostics_20261204.json`. Output: `outputs/part3_improvement/residual_diagnostics_20261204/`. Compact analysis and interpretations: [records](../results/residual_diagnostics_20261204/README.md). Only named temporary B0/R/L prediction arrays are cleaned; fixed arrays, summaries, reproduction checks and original study artifacts remain available.
