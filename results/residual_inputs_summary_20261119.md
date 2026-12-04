# Residual Input Combination Follow-up Study: 2026-11-19

We completed single-seed screening for six new candidates and four additional seed runs: ten formal training runs in total, plus two engineering smoke tests. No candidate met every promotion criterion. Consequently, we did not add a full 795-image refit or a 654-image test and retained the earlier S0 as the confirmed method. Multistage fusion improved overall accuracy for one seed but impaired boundaries; the edge combinations yielded small average gains with insufficient evidence across scenes.

## Fixed protocol and implementation checks

UniDepthV2 was frozen. We kept 577 fitting / 218 scene-disjoint validation images (62 validation scenes), a CNN with additive residuals, AbsRel loss, 240×320 inputs, batch size 8, AdamW at 3e-4, at most 80 epochs, and the original early-stopping rule. Seed 320112 was used for screening, followed by 320113 and 320114 for confirmation. The foundation model was not updated; training changed the 1×1 feature projection and correction CNN.

S0 already receives RGB, predicted depth, and the initial latent. This study tests combinations against that relatively strong reference. Removing RGB means only that the correction network no longer receives raw RGB channels; the frozen foundation model still extracts features from RGB. Three-seed means are averages of metrics, not prediction ensembles.

The native initial, middle, and late feature shapes were 256×31×41, 128×124×164, and 64×248×328. Features were first projected with 1×1 convolutions and then aligned bilinearly: 16 channels for one branch or 8+8 for two branches. Across all 795 development images, the maximum difference in raw depth was 0 and the initial latent matched element by element. All five metrics recomputed for the earlier S0 on all 218 validation images also matched exactly. The same recomputation passed again after unused memory arrays were released. Three checks for inputs, gradients, and reference compatibility passed.

## Stage 1: Six candidates, one seed

Every row below uses seed 320112 and the same 218 validation images. Lower AbsRel and boundary-band AbsRel are better; higher boundary F1 is better. Boundary F1 is the per-image macro mean.

| Method | AbsRel ↓ | Change vs S0 | RMSE m ↓ | Boundary F1 ↑ | Boundary-band AbsRel ↓ | Assessment |
|---|---:|---:|---:|---:|---:|---|
| Earlier S0: RGB + depth + initial latent | 0.100650 | +0.00% | 0.441432 | 0.462552 | 0.165215 | Reference |
| I1: initial latent + depth, without raw RGB channels | 0.099626 | -1.02% | 0.438080 | 0.461631 | 0.163957 | Small improvement; cleared the screening threshold but did not rank in the top two. No multiseed conclusion. |
| I2: S0 + predicted-depth Sobel | 0.098688 | -1.95% | 0.430293 | 0.461728 | 0.157050 | Advanced to three-seed confirmation. |
| I3: S0 + joint RGB/depth Sobel | 0.098615 | -2.02% | 0.430151 | 0.462332 | 0.157526 | Advanced to three-seed confirmation. |
| I4: S0 + model confidence | 0.098694 | -1.94% | 0.433348 | 0.463671 | 0.161296 | Nearly tied with the edge group; additional seeds were not run because the confirmation set was limited. |
| M1: late features replacing the initial latent | 0.110308 | +9.60% | 0.456913 | 0.428173 | 0.163587 | Overall error and boundaries both worsened. |
| M2: fused initial + late features | 0.094854 | -5.76% | 0.408886 | 0.445300 | 0.154673 | Lower overall error, but markedly worse boundary F1; failed the boundary-preservation threshold. |

For M2 relative to S0, the AbsRel difference interval was [-0.010716,-0.001411] and the F1 difference interval was [-0.023750,-0.010814]. This single-seed result supports a clear accuracy/boundary tradeoff. Mean precision was almost unchanged (0.696925→0.696953), while recall fell (0.375682→0.356220). M2 should therefore be described neither as wholly ineffective nor as better at boundaries.

These scene-paired resampling intervals are exploratory and unadjusted for multiple comparisons. A single seed does not establish training stability.

## Stage 2: Conditional combinations and removal controls

| Planned item | Actual status | Reason |
|---|---|---|
| Three-stage fusion | Not run | M2 failed the preregistered condition limiting the F1 decrease to 0.002. |
| Edge + multistage combination | Not run | Both input families had to independently pass the main thresholds; M2 did not. |
| Multibranch zeroing control | Not run | No multibranch method advanced to confirmation. We therefore cannot attribute the F1 loss to a particular branch. |
| Remove-RGB control | I1 vs S0 completed | Same CNN family; parameter counts were 27825 vs 28689, as reported. |
| Separate/joint edge controls | S0/I2/I3 completed | Tested whether adding edges to internal features helped, and whether RGB edges added anything beyond depth edges. |

These stopping conditions belong to this study design; they are not course requirements. If selection used only AbsRel, M2 would be the strongest single-seed candidate in this round. It did not receive additional seeds or a final test and cannot replace the earlier frozen test conclusion.

## Stage 3: Three-seed confirmation

Screening selected at most two eligible methods with the lowest AbsRel, so I3 and I2 were chosen. The single-seed gap between I4 and I2 was only about 0.000006. Lack of confirmation does not rule out I4; I1 likewise remains an insufficiently confirmed candidate.

| Method | 320112 AbsRel | 320113 AbsRel | 320114 AbsRel | Mean ± SD | Mean boundary F1 | Mean boundary-band AbsRel |
|---|---:|---:|---:|---:|---:|---:|
| Earlier S0: RGB + depth + initial latent | 0.100650 | 0.099980 | 0.098915 | 0.099848 ± 0.000875 | 0.462688 | 0.163552 |
| I2: S0 + predicted-depth Sobel | 0.098688 | 0.098455 | 0.097726 | 0.098290 ± 0.000502 | 0.463052 | 0.157330 |
| I3: S0 + joint RGB/depth Sobel | 0.098615 | 0.098384 | 0.098392 | 0.098464 ± 0.000131 | 0.463089 | 0.157674 |

| Confirmed candidate | Mean AbsRel reduction | 95% scene interval for AbsRel difference | Boundary-band error reduction | Formal promotion |
|---|---:|---|---:|---|
| I3: S0 + joint RGB/depth Sobel | 1.39% | [-0.003025,+0.000129] | 3.59% | No; the overall-error interval still crosses zero. |
| I2: S0 + predicted-depth Sobel | 1.56% | [-0.003519,+0.000251] | 3.80% | No; the overall-error interval still crosses zero. |

Both edge groups had boundary-band AbsRel improvement intervals entirely below zero: I2 [-0.009827,-0.002672] and I3 [-0.009199,-0.002546]. Intervals for additional boundary F1 gains both crossed zero. The better-supported conclusion is improved depth values near boundaries, without evidence yet of better boundary detection. In the three-seed mean per-image AbsRel, I2 improved 117 images and worsened 101; I3 improved 125 and worsened 93.

## Stage 4: Inspected improvements and failures

Each of the three methods generated seven matched comparison figures, 21 in total: fixed first/middle/last images, images with the largest AbsRel improvement, median change, and largest worsening, plus the image with the largest F1 decrease. The manual inspection record identifies the eight detailed figures actually viewed and one fixed living-room preview for each of the six candidates; it does not claim that all figures were inspected. Every depth color scale spans 0–10 m, every error scale spans 0–0.5, and GT and predicted edges are overlaid in the same figure.

| Case | Numeric change (S0→candidate) | Observation |
|---|---|---|
| 0226 dining room, I2/I3/M2 | AbsRel 0.46021→0.38924/0.37135/0.30466 | A large error region on the distant wall shrank. Nearby furniture, tree branches, and the person’s outline still had clear errors; this does not establish general detail recovery. |
| 0080 shelving, M2 | AbsRel 0.09338→0.08910; F1 0.33651→0.06870 | Detected edge pixels fell from 304→50 and matches to GT edges from 330→58. Fewer vertical edges were detected; lower overall error hid a boundary regression. |
| 0748 dining table, I2 | AbsRel 0.07888→0.09507; F1 0.58276→0.59863 | Errors increased near chair backs, legs, and part of the floor. Slightly higher F1 does not guarantee more accurate regional depth. |
| 0503 bathroom, I3 | AbsRel 0.13068→0.14932 | Error increased on the nearby door panel at left and other regions. |
| 0349 equipment room, M2 | AbsRel 0.09434→0.11748 | Error increased on the back-left wall/equipment and some foreground regions. |
| 0921 bedroom, I3 | AbsRel 0.04438→0.03904; F1 0.90899→0.84954 | The bed edge looked broadly similar, with no clear detail recovery. Similar appearance does not imply identical boundary metrics. |

These are fixed examples or metric-selected extremes, not a substitute for distribution statistics over 218 images. Edge inputs come from the existing RGB and predicted depth; they add no true geometric observation. Improvements or regressions cannot be inferred from input names alone.

## Stage 5: Training and inference cost

| Screened method | Correction parameters | Best/actual epochs | Training time min | Peak allocated training VRAM MiB |
|---|---:|---:|---:|---:|
| I1_no_rgb | 27825 | 76/80 | 4.71 | 418.6 |
| I2_depth_edge | 28977 | 80/80 | 5.26 | 443.5 |
| I3_joint_edges | 29265 | 80/80 | 5.29 | 449.8 |
| I4_confidence | 28977 | 80/80 | 5.20 | 443.5 |
| M1_late | 25617 | 48/58 | 11.57 | 656.5 |
| M2_two_stage | 27153 | 60/70 | 17.15 | 674.2 |

Local RAM approached capacity during training with large features, so wall-clock training times are not a strictly isolated speed benchmark. The next table measures full inference after training stopped: RTX 4060 Laptop GPU, batch size 1, FP16, from RGB already decoded on the CPU through complete CPU depth output. Each method had five warmups per pass and 50 measurements in each of two opposing orders. Times include the foundation model, feature preparation/transfer, and correction, but exclude disk I/O, plotting, and weight loading.

| Method | Mean ms/image | P95 ms | FPS (reciprocal of mean) |
|---|---:|---:|---:|
| B0: raw UniDepthV2 | 24.83 | 26.16 | 40.28 |
| S0 | 30.60 | 32.71 | 32.68 |
| I2_depth_edge | 44.17 | 46.65 | 22.64 |
| I3_joint_edges | 43.59 | 45.67 | 22.94 |
| M1_late | 44.91 | 47.14 | 22.27 |
| M2_two_stage | 47.25 | 51.79 | 21.16 |

The maximum difference between online and cached input/output for all six pipelines was 0. The implementation includes CPU edge preparation and round trips of features between CPU and GPU. These are measurements of this implementation, not theoretical minimum costs. The small timing difference between the two edge methods does not establish a reliable speed ranking. Laptop temperature and background load may also affect timing.

## Final decision and scope of evidence

No new method met both the preset boundary-preservation condition and the three-seed/across-scene confirmation condition. No new full-795 refit or 654-image test was run. The earlier S0 frozen-test AbsRel remains 0.090448; it belongs to the previous study and must not be mixed with this round’s validation results in one ranking.

M2 offers evidence of an overall-accuracy/boundary tradeoff worth retaining. I2/I3 show a small trend toward overall improvement and clearer improvement in depth values near boundaries. The study does not establish that more stages are generally better or that RGB edges add a stable benefit beyond predicted-depth edges. Studying M2 under a relaxed boundary target would constitute a separate protocol with additional seeds and a newly frozen test rule; it would not retroactively change this round’s threshold.

Validation data had already been inspected repeatedly, and the old test set had also been inspected in historical experiments; this is follow-up exploration. Scene-bootstrap intervals and training-seed SD measure different uncertainties, and neither was adjusted for multiple comparisons. Code for the conditional full refit/test branches remains, but those branches did not run in this round and cannot be counted as a verified final test.

[Pre-recorded protocol and run order](../docs/residual_inputs_plan_20261119.md) · [Experiment records and figures](residual_input_records_20261119/README.md) · [Previous frozen conclusion](residual_stage_summary_20261118.md)
