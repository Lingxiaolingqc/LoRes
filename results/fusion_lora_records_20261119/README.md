# Independent Residual and LoRA selection record

Status at this stage: the independent selection experiments and result checks were complete; comparison between the two methods was deferred to a later study.

## Research question and scope

Select Residual and LoRA independently from predeclared candidate sets. The Residual comparison varies feature fusion, the number of feature stages, and spatial gating; the LoRA comparison varies insertion location, rank, and learning rate. "Best" means best under these candidates and development-validation rules, not a global optimum.

This stage did not compare the two method families, run matched-data-quantity experiments, refit on all 795 development images, or evaluate a new 654-image test result. Earlier experiments, frozen decisions, and test-exposure history remain unchanged.

## Shared data and evaluation

- The fixed 577 fitting and 218 validation images come from disjoint scenes. GT is used only for training supervision and evaluation, never as an inference input.
- All runs use the same original UniDepthV2 Small weights, predicted camera parameters, course crop, and 0.001–10 m evaluation range. Predictions are not fitted to validation or test GT with per-image scale alignment.
- The primary selection metric is image-macro AbsRel. RMSE, delta1, image-macro boundary F1, boundary-band AbsRel, parameter count, and compute cost are reported separately. Boundary F1 and boundary-band depth error answer different questions and are not interchangeable.
- Standard deviation across three training seeds reflects training randomness; paired-scene bootstrap intervals reflect sampling variation among the current validation scenes. These are different sources of uncertainty. All paired intervals are exploratory and uncorrected for multiple comparisons.
- A three-seed mean is a mean of metrics, not an ensemble of three models' predictions. Validation was used repeatedly, so development results are not a new blind-test performance claim.
- Boundary F1 uses this project's fixed diagnostic: a depth edge is an absolute log-depth difference above ln(1.1) between horizontally or vertically adjacent valid pixels, with 2 px matching tolerance and image-macro F1. Boundary-band error is measured within 2 px of GT edges. These metrics describe depth discontinuities, not RGB texture edges or another official primary NYUv2 metric.

## Residual design

Freeze original UniDepth and learn an additive depth residual from RGB, log-depth, and internal decoder features. All candidates share the CNN body, AbsRel loss, 240×320 correction grid, batch size 8, AdamW, learning rate 3e-4, maximum 80 epochs, and the same early-stopping rule.

| ID | Feature stages | Fusion | Training seeds |
|---|---|---|---:|
| S0 | initial | Previous single-stage reference; reuse verified records | 3 |
| F2 | initial + late | Project, resize to a common grid, then concatenate | 3 |
| F3 | initial + middle + late | Project, resize to a common grid, then concatenate | 3 |
| P2 | initial + late | Progressive fusion at native stage resolutions | 3 |
| P3 | initial + middle + late | Progressive fusion at native stage resolutions | 3 |
| G2 | initial + late | P2 with a spatial sigmoid gate | 3 |
| G3 | initial + middle + late | P3 with a spatial sigmoid gate | 3 |
| C2 / C3 | Same as P2 / P3 | Same graph and parameter count as P, but resized to the final grid earlier | 1 each |
| Zero-middle for the selected three-stage design | Same graph as the original design | Zero the middle input while retaining parameter count | 3 |

These stages are the initial latent, middle, and late outputs of the UniDepth decoder, not arbitrary ViT layers or a reproduction of StyleSketch. Two-stage projection uses 8+8 channels; three-stage projection uses 6+5+5, fixing total projected width at 16. C2/C3 probe spatial processing and extra parameters; as predefined, they do not open an unbounded candidate search. Zero-middle zeros the middle feature before projection while leaving the projection bias trainable. It removes image-dependent middle information without deleting the branch. This control retains nominal parameter count but not necessarily all effective capacity.

Selection compares three-seed mean AbsRel for S0 and the six main candidates. Within a 0.2% relative tie, prefer fewer parameters, then lower AbsRel. After selecting a three-stage design, complete the zero-middle control before freezing it. The duration recorded for later training is the median best development epoch.

## LoRA design

The original base model remains frozen; only low-rank adapters on attention linear layers are trained, and output still follows the official metric-depth path. Official RGB preprocessing, predicted camera parameters, and depth postprocessing are retained. A zero adapter must numerically match the original prediction, and base-weight hashes are checked before and after training.

The search has 2 locations × 2 ranks × 2 learning rates, for 8 configurations:

- Location: decoder attention (including CameraHead and DepthHead) or attention in the final four encoder ViT blocks.
- Rank: 4 / 8; learning rate: 1e-4 / 3e-4; alpha=rank and dropout=0.
- Fix 2,000 attempted updates, effective batch size 8, and 16,000 image exposures; evaluate every 200 updates and select the best validation checkpoint.
- First run all 8 configurations with seed320112. Add seed320113 and seed320114 for the two lowest validation-AbsRel candidates. Freeze by three-seed mean AbsRel using the same 0.2% simplicity tie rule; use the median best update as training duration.
- Show single-seed screening and three-seed confirmation separately; rows with different seed counts are not equally strong evidence. Count AMP-skipped updates separately.
- The two insertion locations have different numbers of attention projections and trainable parameters. This compares two adapter target sets, so their difference cannot be attributed solely to location. Actual target paths and parameter counts are retained.

## Engineering record and cost boundaries

All failed numerical preflights before formal LoRA training were retained. The default AMP scale of 65536 overflowed camera-branch gradients; early small gradients underflowed at scale 1. At initial scale 128, both locations passed a five-step, batch-8 engineering preflight, but that brief check did not cover numerical endpoint issues in real data. This was a numerical viability check, not architecture selection using validation results.

The first formal LoRA job under the original protocol was then stopped and excluded: a normalized camera-ray value of exactly 1 made the `acos` endpoint derivative infinite, causing the AMP scale to decline persistently. Full failure evidence was retained. All restarted LoRA candidates used `finite_rays_v2`: only during training backpropagation, the denominator of the `acos` derivative was bounded below by the square root of floating-point epsilon. Forward values, original official code, and no-gradient inference were unchanged. This is a bounded surrogate gradient at the endpoint. Normal AMP fallback remained in place, and runs stopped if scale fell below 1. The revised protocol preflighted both locations and both ranks on 200 distinct fitting batches; those weights were not used in formal results.

Residual P2 seed320114 was interrupted by insufficient available system CPU memory. The original error record was retained; the run resumed from the checkpoint after the 12th complete epoch without changing parameters, data, seed, optimizer, or numerical code. Its recorded cumulative time omits reload time and some work in the incomplete epoch, so it is not a strict speed benchmark. Standalone Residual forward timing excludes the frozen base model and feature-cache construction and cannot be directly compared with full-model LoRA forward timing.

Each run retains configuration, source snapshot, data and weight identities, full learning curves, best/final weights, per-image metrics, and failure records. Published records exclude large array caches and model weights; locally retained weights have explicit paths and hashes.

## Reproduction entry point and prerequisite data

Run from the repository root after configuring the CUDA environment, the official UniDepthV2 Small paths in `configs/paths.local.yaml`, and `data/nyuv2/nyu_depth_v2_labeled.mat`. This stage reused the parent study's development prediction cache, B0 evaluation, edge-calibration metadata, and three `frozen_features_seed...` S0 weights and evaluations in `outputs/part3_improvement/residual_study_20261118/`. Existing artifacts can be reused. From empty outputs, the corresponding entry points are `prepare_residual_cache.py --split development`, `run_residual_study.py --action bases`, `--action edges`, and `--action train --candidate frozen_features --seed SEED` for the three declared seeds. See the [Residual research plan](../../docs/residual_research_plan.md) for parent-study context.

Main entry point for this stage:

```powershell
$py = ".\.venv-cuda\Scripts\python.exe"
& $py -X utf8 scripts/part3_improvement/run_adaptation_selection.py
```

See the [stage plan](../../docs/fusion_lora_study_plan.md) for exact scope. Completed records are checked and reused, and frozen records are not overwritten. Large array caches can be regenerated after cleanup; best/final weights and run records remain local, while Git contains compact records and source snapshots. Qualitative figures actually inspected and the main analysis figures are published with the records. Additional report assembly, endpoint diagnostics, and paired-analysis helpers reside in the source ZIP rather than the main experiment script directory.

## Results, visual review, and final selections

All results below use 218 validation images. Lower AbsRel, RMSE, and boundary-band AbsRel are better; higher delta1 and boundary F1 are better. Values are means of per-image metrics. Parameter counts are additional trainable parameters and exclude the frozen base model.

### 1. Main three-seed Residual experiments

| Method | AbsRel | Seed SD | RMSE(m) | delta1 | Boundary F1 | Boundary-band AbsRel | Parameters | Best epoch by seed |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| S0 | 0.099848 | 0.000875 | 0.436360 | 0.919802 | 0.462688 | 0.163552 | 28689 | 76, 74, 80 |
| F2 | 0.095242 | 0.000446 | 0.413001 | 0.924496 | 0.451753 | 0.155780 | 27153 | 60, 78, 58 |
| F3 | 0.094364 | 0.000835 | 0.413314 | 0.925772 | 0.452682 | 0.154347 | 27089 | 68, 50, 68 |
| P2 | 0.094976 | 0.000801 | 0.412855 | 0.924219 | 0.459376 | 0.156190 | 31793 | 76, 78, 76 |
| P3 | 0.094862 | 0.000734 | 0.416551 | 0.925794 | 0.455223 | 0.155640 | 34049 | 68, 50, 68 |
| G2 | 0.095455 | 0.001017 | 0.417269 | 0.923689 | 0.462182 | 0.157475 | 31810 | 56, 80, 74 |
| G3 | 0.095400 | 0.000287 | 0.420336 | 0.925256 | 0.461978 | 0.156349 | 34083 | 52, 66, 46 |

### 2. Paired single-factor changes

Changes are always calculated as the latter configuration minus the former. Brackets show paired-scene bootstrap 95% intervals. An interval crossing zero means this analysis does not establish the direction of the change; it does not mean the configurations are identical.

| Comparison | AbsRel change [interval] | Boundary F1 change [interval] |
| --- | --- | --- |
| F2 → P2 | -0.000266 [-0.001073, +0.000445] | +0.007623 [+0.005068, +0.010269] |
| F3 → P3 | +0.000498 [-0.000150, +0.001138] | +0.002541 [+0.000761, +0.004292] |
| P2 → G2 | +0.000479 [-0.000120, +0.001052] | +0.002807 [+0.001643, +0.003927] |
| P3 → G3 | +0.000538 [-0.000069, +0.001138] | +0.006754 [+0.005445, +0.008225] |
| F2 → F3 | -0.000878 [-0.002104, +0.000440] | +0.000930 [-0.001068, +0.002947] |
| P2 → P3 | -0.000114 [-0.001453, +0.001237] | -0.004152 [-0.006081, -0.002502] |
| G2 → G3 | -0.000056 [-0.001262, +0.001297] | -0.000205 [-0.001371, +0.000783] |

Interaction tests (difference in differences):

| Contrast | AbsRel change [interval] | Boundary F1 change [interval] |
| --- | --- | --- |
| (P3−F3)−(P2−F2) | +0.000764 [-0.000251, +0.002045] | -0.005082 [-0.007747, -0.002712] |
| (G3−P3)−(G2−P2) | +0.000059 [-0.000626, +0.000733] | +0.003947 [+0.002755, +0.005410] |

Both AbsRel interaction intervals cross zero. Boundary F1 suggests a larger benefit from progressive fusion at two stages and a larger benefit from gating at three stages. These are exploratory findings without correction for multiple comparisons.

### 3. Control experiments

| Method | Seed count | AbsRel | RMSE (m) | delta1 | Boundary F1 | Boundary-band AbsRel | Parameter count |
| --- | --- | --- | --- | --- | --- | --- | --- |
| C2 | 1 | 0.094771 | 0.409725 | 0.923776 | 0.455238 | 0.155428 | 31793 |
| C3 | 1 | 0.094541 | 0.412067 | 0.925381 | 0.453597 | 0.154895 | 34049 |
| F3_zero_mid | 3 | 0.096031 | 0.418696 | 0.923403 | 0.457251 | 0.156924 | 27089 |

| Matched-seed comparison | Seed count | AbsRel change [interval] | Boundary F1 change [interval] |
| --- | --- | --- | --- |
| C2 → P2 | 1 | +0.001121 [+0.000297, +0.002171] | +0.008570 [+0.005053, +0.012336] |
| C3 → P3 | 1 | -0.000517 [-0.001560, +0.000649] | -0.005036 [-0.007092, -0.002986] |
| F3_zero_mid → F3 | 3 | -0.001667 [-0.003444, -0.000173] | -0.004569 [-0.006290, -0.002846] |

### 4. Frozen Residual result

The prespecified rule selected **F3**, with three-seed mean AbsRel=0.094364. The recorded duration for a later retraining run is **68 epochs** (retraining was not performed in this phase). See `residual_frozen.json`. The near-tie rule favoring fewer parameters applies only within the declared candidate pool.

Lower depth error from multiple stages relative to S0 does not imply recovery of fine boundaries. The F/P/G comparisons show that overall depth error and boundary F1 can move in different directions. Gating or more stages should not automatically be described as better. See the visual review below for specific examples.

| Selected Residual comparison | AbsRel change [interval] | Boundary F1 change [interval] |
| --- | --- | --- |
| S0 → F3 | -0.005484 [-0.009550, -0.002251] | -0.010006 [-0.013515, -0.006721] |

### 5. Same-seed screening of eight LoRA configurations

Fixed reference for unadapted UniDepth (B0) on the same 218 validation images:

| Reference | AbsRel | RMSE (m) | delta1 | Boundary F1 | Boundary-band AbsRel |
| --- | --- | --- | --- | --- | --- |
| B0 (unadapted) | 0.120846 | 0.475687 | 0.864816 | 0.451155 | 0.183047 |

D denotes decoder attention; E denotes attention in the last four encoder layers. All configurations use seed320112 and the same 2,000 attempted updates.

| Configuration | AbsRel | RMSE (m) | delta1 | Boundary F1 | Boundary-band AbsRel | Parameter count | Best update | Final-update AbsRel | AMP skipped steps |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| L_D_r4_lr1e4 | 0.096501 | 0.428847 | 0.923964 | 0.446017 | 0.155141 | 43008 | 800 | 0.144393 | 4 |
| L_D_r4_lr3e4 | 0.094233 | 0.427147 | 0.919075 | 0.429562 | 0.153386 | 43008 | 400 | 0.731920 | 5 |
| L_D_r8_lr1e4 | 0.096729 | 0.431560 | 0.916259 | 0.436933 | 0.154557 | 86016 | 600 | 0.156861 | 5 |
| L_D_r8_lr3e4 | 0.097174 | 0.428821 | 0.920841 | 0.450363 | 0.156670 | 86016 | 200 | 0.689000 | 7 |
| L_E_r4_lr1e4 | 0.092269 | 0.416617 | 0.920752 | 0.470823 | 0.155345 | 36864 | 1600 | 0.092424 | 2 |
| L_E_r4_lr3e4 | 0.092401 | 0.413545 | 0.922653 | 0.458174 | 0.153300 | 36864 | 1400 | 0.092611 | 3 |
| L_E_r8_lr1e4 | 0.092104 | 0.414617 | 0.924366 | 0.457046 | 0.153110 | 73728 | 1200 | 0.092548 | 3 |
| L_E_r8_lr3e4 | 0.089235 | 0.400031 | 0.932573 | 0.461567 | 0.149590 | 73728 | 1200 | 0.089482 | 1 |

### 6. Three-seed confirmation of the top two LoRA configurations

| Configuration | AbsRel | Across-seed SD | RMSE (m) | delta1 | Boundary F1 | Boundary-band AbsRel | Best update per run |
| --- | --- | --- | --- | --- | --- | --- | --- |
| L_E_r8_lr1e4 | 0.090574 | 0.001391 | 0.410683 | 0.928177 | 0.464539 | 0.153318 | 1000, 1000, 1200 |
| L_E_r8_lr3e4 | 0.088633 | 0.000522 | 0.403121 | 0.932284 | 0.465418 | 0.150591 | 1200, 200, 1200 |

The independent LoRA selection is **L_E_r8_lr3e4**: `encoder_last4_attention`, rank=8, learning rate=0.0003. Its three-seed mean AbsRel=0.088633; the recorded duration for the later run is **1200 updates**. See `lora_frozen.json`.

| Confirmed configuration vs unadapted UniDepth | AbsRel change [interval] | Boundary F1 change [interval] |
| --- | --- | --- |
| L_E_r8_lr1e4 | -0.030271 [-0.042449, -0.018198] | +0.013384 [+0.006058, +0.022377] |
| L_E_r8_lr3e4 | -0.032213 [-0.044880, -0.019316] | +0.014263 [+0.007351, +0.022752] |

Checkpoints and final-update results from the three-seed confirmation:

| Configuration | Seed | Best update | Best AbsRel | Final-update AbsRel | AMP skipped steps |
| --- | --- | --- | --- | --- | --- |
| L_E_r8_lr3e4 | 320113 | 1200 | 0.088362 | 0.089669 | 2 |
| L_E_r8_lr3e4 | 320114 | 200 | 0.088303 | 0.089456 | 2 |
| L_E_r8_lr3e4 | 320112 | 1200 | 0.089235 | 0.089482 | 1 |
| L_E_r8_lr1e4 | 320113 | 1000 | 0.090233 | 0.090926 | 2 |
| L_E_r8_lr1e4 | 320114 | 1000 | 0.089386 | 0.090035 | 1 |
| L_E_r8_lr1e4 | 320112 | 1200 | 0.092104 | 0.092548 | 3 |

All checkpoints were selected by the established validation AbsRel rule. The deterioration at the final update is retained in the record. A validation curve alone does not establish overfitting; when training error also rises, the result should be described as optimization deterioration.

Paired-scene interval for the two finalists (selected configuration minus the other):

| Comparison | AbsRel change [interval] | Boundary F1 change [interval] |
| --- | --- | --- |
| L_E_r8_lr1e4 → L_E_r8_lr3e4 | -0.001942 [-0.003908, +0.000185] | +0.000879 [-0.001970, +0.003560] |

The interval does not correct for repeated model selection or capture all uncertainty from training randomness. It does not change the prespecified frozen choice.

The higher-learning-rate configuration has a lower three-seed mean, but the scene-level interval for the AbsRel difference crosses zero. Therefore, the claim is limited to selection under the prespecified rule; stable superiority has not been established.

Output diagnostics for the final-update weights (these are not the selected best weights):

| Configuration | Final-update AbsRel | Mean predicted depth (m) | Mean GT depth (m) | Mean per-image median ratio | Lower clipping fraction | Upper clipping fraction |
| --- | --- | --- | --- | --- | --- | --- |
| L_D_r4_lr1e4 | 0.144393 | 2.6356 | 3.0181 | 0.8833 | 0.000000 | 0.001370 |
| L_D_r4_lr3e4 | 0.731920 | 0.7746 | 3.0181 | 0.2647 | 0.000000 | 0.000000 |
| L_D_r8_lr1e4 | 0.156861 | 2.5878 | 3.0181 | 0.8917 | 0.000000 | 0.000261 |
| L_D_r8_lr3e4 | 0.689000 | 0.9114 | 3.0181 | 0.3075 | 0.000000 | 0.000000 |
| L_E_r4_lr1e4 | 0.092424 | 2.9450 | 3.0181 | 0.9848 | 0.000000 | 0.001288 |
| L_E_r4_lr3e4 | 0.092611 | 2.9458 | 3.0181 | 0.9857 | 0.000000 | 0.001528 |
| L_E_r8_lr1e4 | 0.092548 | 2.9442 | 3.0181 | 0.9853 | 0.000000 | 0.001342 |
| L_E_r8_lr3e4 | 0.089482 | 2.9728 | 3.0181 | 0.9928 | 0.000000 | 0.001324 |

Final-update scores were recomputed from the saved `final.pt` on all 218 validation images and checked against the learning curves. Clipping and scale-drift statistics diagnose the deterioration but cannot independently establish its cause.

For the two high-learning-rate decoder configurations, final-update mean predicted depth is about 0.77 / 0.91 m, compared with 3.02 m for GT on the same images; both lower and upper clipping fractions are zero. Their deterioration is accompanied by substantial depth underestimation and cannot be attributed to evaluation clipping. This does not identify a specific layer or prove a causal role for the camera module. The encoder configurations have final-update means of about 2.94–2.97 m and do not show a scale shift of the same magnitude.

### 7. Resource and runtime records

The table records resources for each method separately. Training time is affected by system memory pressure. Residual uses cached features, whereas LoRA runs the full network, so this resource table does not provide a performance comparison under equal compute budgets.

residual

| Configuration | Run count | Recorded training time range (min) | Peak allocated memory range (MiB) | AMP skipped-step range |
| --- | --- | --- | --- | --- |
| C2 | 1 | 26.3–26.3 | 788.0–788.0 | 2–2 |
| C3 | 1 | 34.8–34.8 | 945.1–945.1 | 2–2 |
| F2 | 3 | 17.7–33.3 | 674.2–674.2 | 2–3 |
| F3 | 3 | 46.8–69.8 | 793.7–793.7 | 2–3 |
| F3_zero_mid | 3 | 40.6–42.5 | 795.0–795.0 | 2–3 |
| G2 | 3 | 21.7–32.9 | 766.2–766.2 | 1–2 |
| G3 | 3 | 29.1–51.5 | 894.7–894.7 | 1–2 |
| P2 | 3 | 19.0–32.5 | 734.1–736.3 | 2–2 |
| P3 | 3 | 36.9–53.3 | 861.1–861.1 | 2–2 |

lora

| Configuration | Run count | Recorded training time range (min) | Peak allocated memory range (MiB) | AMP skipped-step range |
| --- | --- | --- | --- | --- |
| L_D_r4_lr1e4 | 1 | 11.6–11.6 | 3673.8–3673.8 | 4–4 |
| L_D_r4_lr3e4 | 1 | 11.6–11.6 | 3673.9–3673.9 | 5–5 |
| L_D_r8_lr1e4 | 1 | 11.6–11.6 | 3675.4–3675.4 | 5–5 |
| L_D_r8_lr3e4 | 1 | 11.6–11.6 | 3675.4–3675.4 | 7–7 |
| L_E_r4_lr1e4 | 1 | 12.5–12.5 | 4057.8–4057.8 | 2–2 |
| L_E_r4_lr3e4 | 1 | 12.5–12.5 | 4057.8–4057.8 | 3–3 |
| L_E_r8_lr1e4 | 3 | 12.5–12.5 | 4059.0–4060.8 | 1–3 |
| L_E_r8_lr3e4 | 3 | 12.5–12.5 | 4059.0–4060.8 | 1–2 |

### 8. Visual review of saved images

The listed quantitative plots, learning curves, and matched GT/error/boundary images for Residual and LoRA were examined. The image-by-image list and SHA256 hashes are in `analysis/visual_review.json`. All matched images use seed320112; three-seed means are used only for tables and paired statistics. The images are not an ensemble. Not every generated case was manually reviewed image by image.

- **Residual versus the original single-stage S0 reference:** Large-region error falls for fixed example 0598 (AbsRel 0.05844→0.04018), but desk and chair boundaries do not become uniformly sharper. Background depth for 0226 is substantially closer to GT (0.46021→0.21835), while fine structures such as branches remain mismatched. Example 0246 is a counterexample: F3 predicts the background too close, raising error from 0.08444 to 0.14330. Overall error falls for 0080, but some shelf edges are lost under the fixed edge criterion, with F1 dropping from 0.33651 to 0.09360.
- **Fusion and gating:** On shared example 0598, the overall depth maps from F/P/G are very similar, while local error and edge matches differ. Visual inspection alone cannot establish that one fusion method is generally better. For 0249, G3 predicts the distant background farther away, raising AbsRel from 0.18285 with P3 to 0.22596. Similar contours can therefore accompany a substantial loss in regional depth accuracy.
- **Control experiments:** Equal-parameter C2/P2 shows a small gain on 0050 and a clear regression on 0249 (0.15628→0.22191). The fixed C3/P3 examples show gains, but this does not overcome the evidence limit of a single-seed control. Retaining middle features improves depth for the person, pillar, and furniture in 0226 (0.28689→0.21835), but worsens 0246 (0.10053→0.14330). An average gain does not guarantee improvement on every image.
- **LoRA versus unadapted UniDepth B0:** Large-area depth overestimation in 0226 is substantially reduced (0.58410→0.17996), but branch mismatches remain. Fixed example 0598 changes little (0.04813→0.04789), and thin chair legs in 1440 remain difficult. Example 0022 is a counterexample: the background, ladder, and part of the foreground are predicted too close, raising AbsRel from 0.07161 to 0.15242. Overall error falls sharply for 0588 (0.07537→0.01653), but boundary F1 falls, showing that the two metrics measure different properties.
- **Learning curves:** In the high-learning-rate decoder example, training and validation errors rise together, indicating late optimization deterioration rather than evidence of validation-only overfitting. For the selected encoder configuration, training error keeps falling while validation error plateaus. The best checkpoint for seed320114 occurs as early as 200 updates, versus 1200 for each of the other two runs; the full curves and final-update results are retained.

These observations of saved outputs are paired with per-image scores. A smoother color image, more visible edges, or a more appealing appearance is not treated as evidence of greater accuracy, and the frozen choices are unchanged.

Per-image observations, selection methods, and image hashes are saved in `analysis/visual_review.json`. All images come from validation. Ranked examples deliberately show gains and regressions and must not be interpreted as a random representative sample.

### 9. Record index

- `analysis/factorial/review.json`: All main experiments, controls, interactions, paired intervals, and distributions of gains.
- `analysis/lora/review.json`: Independent LoRA summary and paired analysis against unadapted UniDepth.
- `followups/`: Per-run configurations, learning curves, per-image evaluations, and weight hashes; large weights remain local.
- `reference_record_audit.json`: Verification of reused B0/S0 references against records from the earlier repository.
- `source_snapshots.zip` and `index.json`: Exact source snapshots and file-checksum index generated for release.
- `engineering_failures.jsonl`, `recovery_events.jsonl`, and `runs.jsonl`: History of failed numerical prechecks and recoveries.

This phase ends here. It does not establish a Residual-versus-LoRA winner and includes no new equal-sample-size comparison, full-development-set retraining, or test result.
