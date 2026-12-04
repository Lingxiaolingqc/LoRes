# Official results entry point

The main course NYU table uses `course.py`: the original 480x640 image, the half-open crop `y=[45,471), x=[41,601)`, GT range 0.001-10 m, prediction clipping to the same range, and no fitted scale. AbsRel, RMSE, and delta1 are averaged with equal weight per image. Part 3 F1 is an image-level macro average and must not be mixed with the Part 2 pooled F1. The seven metrics and alignments below belong to a general diagnostic interface.

# Historical record: single-image and boundary evaluation protocol v2

> 2026-11-02: This document retains the earlier plan/protocol and completed runs. For the current required scope, relative video, NYUv2 clipping, and frozen results, use the [updated reproduction protocol](reproduction.md). Self-recorded video and old pending statuses in this document do not indicate current blockers.

Primary maintainer: A / Qinchuan XIAO. On 2026-10-28, the assistant ran and recalculated the standard UniDepth and DA metric/relative tests; independent verification by a team member was still outstanding. Version 2 preserves version 1's data, units, and seven metric definitions, and adds batch statistics for relative-alignment failures and a boundary definition. Video rules are in the [temporal protocol](relative_video.md).

## Data, range, and dimensions

- **Middlebury trainingQ:** 15 original Quarter Resolution pairs; Adirondack and Pipes are dev, and the other 13 are evaluation. Configuration selection uses dev only. Calibration is `Z = f_px × baseline_mm / 1000 / (d_px + doffs_px)`, in meters. The all-GT and nonoccluded-GT regions are fixed by the GT and official mask; see the [stereo baseline](stereo_baseline.md) and [suite](stereo_suite.md).
- **NYUv2 labeled:** retain `depths` from the official MAT (filled depth), in meters. The standard split is 795 train / 654 test. Original 1-based MATLAB indices map to IDs such as `nyuv2_0001`. Three dev samples were chosen by index from distinct scenes on the train side, without changing the standard split; see `manifests/nyuv2_dev.csv`.
- HDF5 `images` has shape `(N,C,W,H)` and is transposed to `(H,W,C)`; `depths` has shape `(N,W,H)` and is transposed to `(H,W)`. Original images are 480×640. Do not rotate, mirror, divide by 1000, or quantize GT into PNG.
- The fixed NYUv2 evaluation region is Python's half-open `y=45:471, x=41:601`, intersected with finite GT in **[0.001,10] m (inclusive)**. A model may see the full RGB image; the crop is applied only for evaluation.
- The evaluation entry point requires predictions to have the same dimensions as the original GT. It does not automatically resize, fill holes, or crop predicted depth. Record any resize/postprocessing performed by the model. UniDepthV2's official `infer` returns Z depth at the original dimensions.

**Reference implementation boundary:** The course asks us to refer to [DA V2 metric-depth](https://github.com/DepthAnything/Depth-Anything-V2/tree/a561b849ebae10a6f5ef49e26c83cbbcd36c71bf/metric_depth). That revision provides metric formulas but no NYUv2-specific loader, split, or crop. We use its metric formulas; the crop comes separately from the [UniDepth NYUv2 eval_mask](https://github.com/lpiccinelli-eth/UniDepth/blob/8d8cfe4c7ee15297099983607febf0d4f32eb3d6/unidepth/datasets/nyuv2.py). The 0.001 m lower bound is an explicit project setting, and the upper bound is NYUv2's 10 m. This is not a "DA V2 official NYUv2 crop." The standard split uses the public [splits.mat](https://github.com/ankurhanda/nyuv2-meta-data/blob/master/splits.mat); its source and SHA256 are in the data-check metadata. If the instructor specifies a different crop/range, the protocol and scores must be changed together.

## Invalid predictions and metrics

`G` is the fixed GT region; `P` is the prediction-valid mask (finite, positive metric depth satisfying the model's own validity conditions); `V=G∩P`. Report coverage=`|V|/|G|` and the invalid-pixel count. The model mask must not change the GT denominator.

Calculate these conditional errors on V, where `p` is prediction and `g` is GT:

| Metric | Definition | Unit |
| --- | --- | --- |
| AbsRel | mean(abs(p−g)/g) | dimensionless |
| SqRel | mean((p−g)²/g) | m |
| RMSE | sqrt(mean((p−g)²)) | m |
| RMSE-log | sqrt(mean((ln(p)−ln(g))²)) | natural logarithm |
| δk, k=1,2,3 | mean(max(p/g,g/p) < 1.25^k) | fraction; strict inequality |

Also report `delta*_full_gt`, using all of G as the denominator and counting invalid predictions as failures. If V is empty, conditional errors are null, coverage is 0, and full-GT δ is 0; an empty G is an error. Stereo also reports Bad>1/2 px over all G, counting invalid predictions as errors. Depth RMSE cannot be compared on its own without coverage.

Batch Stereo depth metrics are macro-averaged by scene. Pixel-weighted coverage and Bad aggregates are explicitly named `pooled_`. Report dev, the 13-scene evaluation, and the descriptive 15-scene total that includes dev separately. NYUv2 uses image-macro metric averages and reports the number of contributing images; coverage is aggregated over fixed GT pixels. The standard 654-image result is in the [official record](../results/nyuv2_standard_test.md).

## Direct metric versus relative with alignment

| Input declaration | Unit / alignment | Treatment and label |
| --- | --- | --- |
| `metric_depth` | `m` or `mm` / `none` | Only convert mm→m when needed; no GT correction; `direct_metric` |
| `relative_depth` | `arbitrary` / `median` | Fit s=median(g)/median(raw) on G∩valid positive predictions, then p=s×raw; `relative_aligned` |
| `inverse_depth_like` | `arbitrary` / `inverse_scale_shift` | Least-squares fit a×raw+b≈1/g on G∩valid predictions, then take the reciprocal; a must be positive; nonpositive inverse-depth output is invalid; `relative_aligned` |

Alignment is only for per-image benchmark analysis with GT and uses that image's GT. It cannot establish direct metric capability or be applied directly to a video without GT. Fit once and reuse the same transform rather than fitting separate occlusion regions. Degenerate, constant, or directionally incorrect inverse-depth fits raise errors. The model's actual output direction must be confirmed, and unnormalized float `.npy` predictions and model configuration retained.

The batch entry point records an explicit `RelativeAlignmentError` as an alignment failure, retaining the image, raw prediction, and fixed GT denominator while setting the number of valid aligned predictions to zero. Conditional errors are null and full-GT δ is zero; the summary also reports `alignment_failures` and `contributing_images`. Other errors, such as shape and unit mismatches, still stop the run; exceptions are not swallowed wholesale. The negative fitted ratio for `nyuv2_0650` was handled under this rule in the recorded test.

## Evaluation entry points used for handoff

Run these from the repository root in an environment with `.[data,stereo,nyu]` installed. The output directory must be new:

```sh
# Direct metric, for example UniDepthV2's original camera-axis Z depth
python scripts/evaluate_depth.py --dataset nyuv2 --sample nyuv2_0003 --prediction outputs/unidepth_week1/predictions/nyuv2_0003.npy --prediction-type metric_depth --unit m --alignment none --output-dir outputs/eval_metric

# Original inverse-depth-like output; confirm representation and original image dimensions first
python scripts/evaluate_depth.py --dataset nyuv2 --sample nyuv2_0003 --prediction outputs/dav2/nyuv2_0003.npy --prediction-type inverse_depth_like --unit arbitrary --alignment inverse_scale_shift --output-dir outputs/eval_dav2
```

An optional `--mask path.npy` must be a same-sized bool array; NaN/Inf/nonpositive metric depth in the prediction remains invalid. Inputs must be 2-D H×W float32/float64 arrays, not integer or pseudocolor images. The entry point saves a transformed copy, valid mask, metrics, and transform parameters without changing the original input.

Recorded checks include GT=prediction, mm→m, natural logarithms and strict δ, empty predictions, NaN/Inf, unit/shape/direction errors, and both explicit alignments. The seven metrics matched the DA V2 implementation above on random positive inputs. Saved Stereo, UniDepth, and DA predictions were recalculated. Independent reproduction by a team member was still outstanding in this historical record.

## Depth-discontinuity boundary metric

Erode the fixed GT crop/range inward by one pixel so data outside the region cannot create false boundaries. For GT and prediction separately, calculate the largest absolute four-neighbor log-depth difference. Pixels whose difference is strictly greater than ln(1.1) are edges, retaining both sides. Predicted edges also require a complete valid-prediction 3×3 neighborhood.

With a Euclidean matching tolerance of 2 px, report prediction→GT precision and GT→prediction recall separately, then compute F1. Aggregate by pooling edge pixels, while retaining per-image metrics. GT→prediction distance is capped at 10 px; when there are no predicted edges, every GT edge contributes 10 px without shrinking the GT-edge denominator. Images without GT edges do not contribute to an undefined recall/F1 macro average and are counted explicitly.

This project-defined boundary-quality metric compares methods under one protocol; it does not claim exact reproduction of another paper's edge benchmark. Parameters were fixed during development checks and not tuned on the official test results. The entry point is `scripts/part2_models/evaluate_nyuv2_boundaries.py`.

## Interpretation limit for video

A video without GT supports only same-frame structural, boundary, and temporal-continuity inspection plus resource measurement. Matching colors do not imply matching numerical scales. See the [video protocol](relative_video.md).
