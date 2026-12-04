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

## Read the completed analysis

Open the [findings, three-seed tables and limitations](../results/part3/residual_diagnostics/README.md). Compact per-image records and source identities are preserved in that directory's records.zip and hash manifest. These records are for inspection, not a substitute for the trained checkpoints produced by the reproduction sequence. The [report figure](../report/final/figures/residual_corrections.png) shows the fixed examples. Reading these files needs no datasets, model downloads or inference.

Full panels and fixed raw arrays remain under `outputs/part3_improvement/residual_diagnostics_20261204/` on the original machine. They are generated artifacts, so a fresh Git clone does not contain them.

## Recalculate from a completed study

Use the model environment from [reproduction](reproduction.md). Recalculation needs the following local inputs:

| Input | Required content |
|---|---|
| NYUv2 and original UniDepth | Prepared RGB/depth pairs, pinned official source and pretrained weights |
| Completed sample-efficiency study | `frozen.json`, `source.zip`, `test_frozen.json` and the recorded experiment configuration |
| Selected checkpoints | `runs/{R,L,S,J}_n577_seed{320112,320113,320114}/best.pt`, plus each run's configuration |
| Existing test outputs | `final_test/B0/original/` and each selected run's `best/` result, metrics, per-image scores and fixed predictions |

Complete Part 3's training and test sequence first if these inputs are absent. Recalculation performs 13 inference passes over the same 654 images; it does not train models. Use a new diagnostic output directory to keep the published analysis intact:

```powershell
$py = ".\.venv-cuda\Scripts\python.exe"
$study = "outputs/part3_improvement/sample_efficiency_20261127"
$diagnostics = "outputs/part3_improvement/residual_diagnostics_rerun"
& $py -X utf8 scripts/part3_improvement/analyze_residual_corrections.py preflight --study $study --output $diagnostics
if ($LASTEXITCODE -ne 0) { throw "Diagnostic preflight failed" }
& $py -X utf8 scripts/part3_improvement/analyze_residual_corrections.py infer --study $study --output $diagnostics
if ($LASTEXITCODE -ne 0) { throw "Diagnostic inference failed" }
& $py -X utf8 scripts/part3_improvement/analyze_residual_corrections.py summarize --study $study --output $diagnostics
if ($LASTEXITCODE -ne 0) { throw "Diagnostic summary failed" }
# Optional: remove temporary full-dataset prediction arrays after success.
& $py -X utf8 scripts/part3_improvement/analyze_residual_corrections.py clean --study $study --output $diagnostics
```

`--config` defaults to `configs/residual_diagnostics_20261204.json`; `--study` and `--output` override its paths without editing the recorded configuration. Relative paths are resolved from the repository root. Pass the same options to every phase. The diagnostic covers the declared n=577 best models; other sample counts require a separate analysis design.

`preflight` checks numerical sources, checkpoint identities and output compatibility without loading a model or creating output records. New studies use exact hashes for the current boundary module and edge helper. Historical studies also permit the recorded helper relocation, after checking archive hashes, the unchanged boundary implementation and both edge functions. Inference additionally checks unchanged model buffers, every saved per-image AbsRel/RMSE/delta1 and the fixed predictions.

The originating Git commit stays in `identity.json`. A later documentation-only commit does not invalidate an otherwise identical analysis. Changed analysis code, numerical sources, configuration or checkpoints cannot be mixed into an existing output directory; use a new `--output`. Never edit freeze hashes to bypass a mismatch. The original published output remains tied to its original analysis version.

`summarize` writes tables and panels from the matching inference outputs. `clean` removes only named temporary B0/R/L prediction arrays; fixed arrays, summaries, reproduction checks and original study artifacts remain available.
