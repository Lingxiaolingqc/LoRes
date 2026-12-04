# Additional Residual Input Study: 2026-11-19

This additional study preserved the previously frozen results and examined Residual inputs separately. It did not include LoRA.

## Fixed conditions

The split was 577 fitting images and 218 scene-disjoint validation images. The earlier 654-image test set had already been viewed; this was additional exploration using validation again. The frozen UniDepthV2 base, original depth prediction, CNN, additive output, AbsRel, 240×320 resolution, AdamW at 3e-4, effective batch 8, 80-epoch cap, and original early-stopping rule remained fixed. Seed 320112 was used for screening and 320113/320114 for confirmation. Each final method was refitted on all 795 development images for a fixed number of epochs; only the frozen final iterate was evaluated.

## Candidates

S0 uses RGB, the log of the original prediction, and the initial latent. Its earlier result served as the reference and was checked for implementation parity. Six new candidates were defined: I1 removes RGB; I2 adds Sobel edges from predicted depth; I3 adds joint RGB/depth Sobel edges; I4 adds confidence; M1 uses only late decoder features; and M2 uses initial plus late features. A single branch projects to 16 channels; two branches project to 8 each, preserving a total budget of 16. The base model and backbone remain frozen; projections are trainable.

Intermediate and final outputs come from the official `depth_layer.ups`, while the initial latent comes from official `infer` `depth_features`. Official resizing/padding and original prediction parity must be checked. The official source is not changed and ground-truth features are not inputs. Features keep their native spatial grids and are aligned to the correction grid after projection. If a fixed NYU image has nonzero padding, resolve and independently verify its alignment before comparing methods; do not silently change the reference.

## Prespecified advancement and stopping rules

A primary candidate must reduce same-seed AbsRel by at least 1% relative to S0, lower F1 by no more than 0.002, and increase boundary-region error by no more than 1%. A boundary-specific candidate may advance if F1 increases by at least 0.002 while AbsRel increases by no more than 0.2%; it does not automatically replace the main accuracy model. At most two candidates receive the other two seeds, ranked first by qualifying AbsRel. A primary candidate must retain the mean-gain condition across three seeds and have an upper bound below zero for the scene-bootstrap AbsRel difference. These intervals are exploratory and not corrected for multiple comparisons.

Only if M2 is a primary advancement is M3, combining initial/middle/late features with 6/5/5 projection channels, tried once. Only if an edge candidate and a multi-stage candidate each advance as primary candidates is their combination tried once. At most two extra conditional candidates are allowed. Confirmed multi-branch candidates receive a same-architecture zeroed-branch control. If removing RGB wins, the existing full-input method is its control. Retain negative results and do not expand architecture, loss, or parameter searches after no gain.

Freeze the final method, seeds, median best development epoch per seed, and 80-epoch cosine schedule. Only confirmed candidates require new full-795 refits and 654-image test evaluations; the previous three-seed S0 final results are reused. Report per-stage tables, qualitative failures, and latency/cost whether or not there is a gain.

## Records and storage

Each run retains configuration, data/source hashes, complete history, best and final weights, AMP events, per-image metrics, and qualitative previews. Failed attempts remain recorded. Afterward, clean only rebuildable feature caches and redundant resume state with no remaining dependencies; verify retained weights and record the deletion manifest first. Configurations, curves, per-image metrics, and reports are kept in Git; weights and large arrays remain local.

## Method and rerun entry points

The correction input grid is 240×320. Scale RGB to [-1,1] and use `log(D0)/2` for depth input. Initial, middle, and late features are respectively official `infer()['depth_features']`, `pixel_decoder.depth_layer.ups[-2]`, and `ups[-1]`. These are decoder stages, not a different ViT backbone. Each branch uses a trainable 1×1 projection at its native grid, followed by bilinear alignment and concatenation. The fixed CNN has three 32-channel 3×3 convolutions with GELU and a zero-initialized output convolution. Its one-channel residual is restored to 480×640, added to D0, and clipped below at 0.001 m. UniDepthV2 stays frozen. Sobel inputs are computed only from RGB and predicted depth, with normalization reused from the earlier fitting-side calibration; no ground-truth edges enter the model.

From the repository root with the configured CUDA environment and previous data cache:

```powershell
$py = ".\.venv-cuda\Scripts\python.exe"
& $py -X utf8 scripts/part3_improvement/prepare_input_study.py
& $py -X utf8 scripts/part3_improvement/run_input_study.py
& $py -X utf8 scripts/part3_improvement/analyze_input_study.py --section screen --select
```

Run conditional candidates and confirmation seeds only if the prespecified thresholds above are met. The exact selected names are in `screen_selection.json` and later decision records. Do not run every combination and then choose by test performance.

```powershell
# Replace NAME with at most two methods in the decision record; do not retrain completed seed 320112 runs.
& $py -X utf8 scripts/part3_improvement/run_input_study.py --names NAME --seeds 320113 320114 --phase confirm
& $py -X utf8 scripts/part3_improvement/analyze_input_study.py --section development --decide-confirmation NAME
```

If `confirmation_decision.json` retains no method, stop expansion and report the negative result. For retained methods, use `finalize_input_study.py --action freeze --names NAME`, then `--action refit`, `prepare_input_study.py --split test`, `finalize_input_study.py --action evaluate`, and `analyze_input_test.py` in order. Do not change numerical implementation or configuration after freezing.

`render_input_study_cases.py --run <run directory>` produces S0/candidate comparisons for the same images: three fixed cases plus the largest improvement, median change, and largest regression by per-image AbsRel. `benchmark_input_study.py --checkpoints <S0 weights> <candidate weights> --tag <new tag>` measures the full RGB-to-CPU-depth path and should run separately after training stops. A three-seed summary averages metrics from separately trained models; it is not a prediction ensemble.

Outputs are under `outputs/part3_improvement/residual_inputs_20261119/`. `jobs/` stores immutable run configurations, `followups/` stores training records, `stage_cache/` and `derived_inputs/` are rebuildable caches, `analysis/` contains quantitative and qualitative evidence, and `final_test/` appears only for methods that passed confirmation. Existing complete results are verified and reused. Resume interrupted training with `--resume`; do not overwrite records.