# What does the Residual correct?

Post-hoc diagnosis of the frozen n=577 validation-best models: 654 test images and seeds 320112, 320113, 320114. No retraining, tuning or model reselection. The test set was already inspected.

## Main findings

R makes useful, broad corrections of original UniDepth, including meaningful improvements within the GT boundary band. Its lower overall accuracy than independently trained LoRA cannot be explained by simply ignoring boundaries. R and L improve many of the same pixels, but neither improvement set contains the other.

After LoRA, the selected S corrections are small and their local benefits are largely offset by new errors; one seed selects the zero-initialized residual. In J, most of the mean accuracy advantage over independently trained L is already present in its adapted base before adding the branch. The branch has mixed overall effects across seeds, improves boundary-band depth error, and lowers boundary F1 in all three seeds. This does not identify the branch's role during training.

## Correction and net error change

References: R versus B0; S versus its exact frozen L-best parent; J versus its own jointly adapted base before adding its residual. These are different baselines, not a ranking of standalone methods. Values are image-macro means, then equal three-seed mean +/- sample SD. Positive gain means lower AbsRel.

| Route | Mean absolute correction (m) | Overall AbsRel gain | Boundary-band gain | Interior gain |
|---|---:|---:|---:|---:|
| R | 0.168381 +/- 0.013473 | 0.021571 +/- 0.000563 | 0.025268 +/- 0.001431 | 0.021362 +/- 0.000543 |
| S | 0.008868 +/- 0.008305 | 0.000289 +/- 0.000406 | 0.002380 +/- 0.002092 | 0.000182 +/- 0.000360 |
| J | 0.016443 +/- 0.011450 | 0.000173 +/- 0.000343 | 0.005862 +/- 0.003409 | -0.000111 +/- 0.000190 |

Gain decomposes into the mean positive pixel benefit minus the mean magnitude of pixel harm. This explains a small net gain without claiming that every pixel is unchanged.

| Route | Positive benefit | Harm magnitude | Net gain | Harm / benefit |
|---|---:|---:|---:|---:|
| R | 0.037405 | 0.015834 | 0.021571 | 42.3% |
| S | 0.002097 | 0.001808 | 0.000289 | 86.2% |
| J | 0.003562 | 0.003389 | 0.000173 | 95.1% |

## Every training seed

| Route | Seed | Mean absolute correction (m) | Overall gain | Boundary-band gain |
|---|---:|---:|---:|---:|
| R | 320112 | 0.167415 | +0.021897 | +0.024510 |
| R | 320113 | 0.182310 | +0.021895 | +0.026919 |
| R | 320114 | 0.155417 | +0.020921 | +0.024376 |
| S | 320112 | 0.010142 | +0.000115 | +0.003211 |
| S | 320113 | 0.016462 | +0.000753 | +0.003928 |
| S | 320114 | 0.000000 | +0.000000 | +0.000000 |
| J | 320112 | 0.008644 | -0.000223 | +0.001925 |
| J | 320113 | 0.011096 | +0.000379 | +0.007824 |
| J | 320114 | 0.029589 | +0.000363 | +0.007837 |

S seed 320114 has exactly zero correction because the original validation rule selected step 0. It remains in all three-seed error/magnitude averages. Its high-pass ratio is undefined; the S roughness summary uses two nonzero seeds, with counts recorded.

## Spatial interpretation

R improves 61.28% and worsens 38.61% of evaluated pixels. Its raw correction has a mean absolute magnitude of 0.1684 m; Gaussian high-pass RMS / total RMS at sigma=8 pixels is 0.2039 +/- 0.0123. This indicates broad spatial corrections with local components at the stated scale; it is not a frequency energy fraction or a proof about semantic boundaries.

The boundary-band mean gain is 0.025268 versus 0.021362 in the interior. Interior pixels supply 94.68% of total gain but constitute 95.89% of the evaluated region. The boundary band is not ineffective: its per-pixel average gain is larger. Recovering discontinuities remains distinct from reducing depth errors near them.

## Overlap with LoRA

Using a 1e-6 AbsRel gain tolerance, 77.80% +/- 2.05 percentage points of R-improved pixels are also improved by L; L independently improves 60.73% of evaluated pixels. The improvement-set Jaccard is 0.6411 +/- 0.0116. Across all pixels, 47.66% improve under both, 13.61% only under R, 13.07% only under L, and 25.65% under neither. Conditional rates pool pixels within each seed, followed by seed mean/SD.

Overlap supports limited complementary scope, but it does not prove redundancy: there are substantial R-only and L-only regions. In the S follow-up, the locations of extra gain are seed-dependent. Seed 320112 adds net benefit mainly where L had not improved; seed 320113 adds net benefit where L had improved, while harming the complementary region. Seed 320114 adds nothing. We therefore do not claim that S consistently repairs a particular class of leftover LoRA errors.

## Joint-model branch intervention

The base below uses the same J weights and forward pass as the full prediction. This is not independently trained L.

| Seed | J own-base AbsRel | Full J AbsRel | Branch gain | J own-base F1 | Full J F1 |
|---|---:|---:|---:|---:|---:|
| 320112 | 0.082887 | 0.083110 | -0.000223 | 0.481704 | 0.480770 |
| 320113 | 0.084549 | 0.084170 | +0.000379 | 0.471679 | 0.443290 |
| 320114 | 0.084926 | 0.084562 | +0.000363 | 0.487273 | 0.463862 |

J own-base mean AbsRel is 0.084121, full J is 0.083948, versus independently trained L at 0.085892. Adding the branch changes mean F1 from 0.480219 to 0.462641, while improving boundary-band AbsRel by 0.005862. Thus small dense-error gains can accompany weaker thresholded edge recovery.

The inference comparison does not establish that removing the Residual during training would give the same base. Joint training changes both paths and their gradients. No checkpoint is replaced or selected using this post-hoc test intervention.

## Visual evidence

All three original fixed IDs (0001, 0770, 1449) and seed 320112 are retained. Room 0001 benefits from R's broad negative correction; kitchen 0770 is harmed by a similar tendency; dining room 1449 mixes foreground gains with local/background harm. S/J maps have much lower amplitudes on the common scale, with some localized outline changes. Read the paired gain maps to distinguish change from correctness. These examples are not population-frequency estimates.

Full panels and native/upsampled residual outputs are in the local output folder and the submission ZIP under `part3/residual_diagnostics/`. The ZIP fixed-output arrays contain model outputs only, not dataset RGB or GT arrays. `visual_review.json` records the observed cases and their exact numerical gains.

## Reproduction and checks

See [protocol](../../../docs/residual_correction_diagnostics.md) and `configs/residual_diagnostics_20261204.json`. `analyze_residual_corrections.py infer` reads the frozen models; `summarize` produces the tables and panels; `clean` removes only its temporary full-dataset prediction arrays.

Detailed JSON/CSV records, including `visual_review.json`, are preserved in [records.zip](records.zip); [records_manifest.json](records_manifest.json) lists the original file hashes. Summary tables remain directly browsable here.

All 13 inference passes (8,502 predictions) exactly match the saved per-image AbsRel/RMSE/delta1. All 39 fixed final predictions match exactly; 27 fixed residual outputs independently pass additive reconstruction and gain recomputation. Checkpoint files and model buffers remain unchanged. Full-data arrays are temporary; fixed outputs, per-image statistics, source/config identity and verification are retained.

This addition does not change the frozen study's selection or replace its original best/final results. Training-time causal attribution, other data quantities and generalization to other datasets remain untested by this diagnostic.
