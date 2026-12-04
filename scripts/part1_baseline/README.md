# Part 1: Geometry and Frame-Wise Depth

[Project map](../../PARTS.md) · [Results tables](../../results/part1/README.md)

## StereoSGBM: classical dense matching

The inputs are rectified left and right RGB images. Corresponding points lie on the same row in principle. StereoSGBM searches over horizontal displacements, compares local image content, aggregates matching costs in multiple directions, and penalizes implausible disparity jumps using P1 and P2. The result is a dense disparity map. OpenCV uses a Birchfield–Tomasi-like matching cost with block support. This project uses grayscale images, block size 3, and `MODE_SGBM_3WAY`.

This pipeline uses neither SIFT feature extraction nor neural-network weights. SIFT detects and compares a sparse set of keypoints; SGBM estimates dense disparity across the image. Weak texture, repetitive patterns, and occlusion make correspondence ambiguous.

- [`predict_stereo`](../../src/p3_depth/models/stereo_sgbm.py) handles the OpenCV call and prediction filtering. The matching kernel is `cv2.StereoSGBM_create(...).compute(...)`.
- [Calibration and loading](../../src/p3_depth/data/middlebury.py) divide OpenCV disparity by 16 before converting to meters with `Z = f × B / [1000 × (d + doffs)]`.
- [Batch runner](../../scripts/part1_baseline/run_stereo_suite.py), [single-pair runner](../../scripts/part1_baseline/run_stereo_baseline.py), and [course audit](../../scripts/part1_baseline/audit_course_stereo.py).
- [Selected configuration](../../configs/stereo_sgbm_selected.yaml).
- [OpenCV algorithm documentation](https://docs.opencv.org/4.13.0/d2/d85/classcv_1_1StereoSGBM.html).

## Depth Anything V2 Small: frame-wise neural depth

The path is RGB → DINOv2 ViT-S/14 encoder → features from blocks 3, 6, 9, and 12 → DPT depth decoder with fusion and upsampling → one floating-point prediction per pixel. ViT-S means Small Vision Transformer; /14 denotes a 14 × 14 patch. The relative, inverse-depth-like output usually increases for nearer surfaces. It is not measured in meters, and taking its reciprocal does not make it metric depth. The runner saves raw arrays, colorizes predictions, and exports a video. It applies the image model independently to each frame.

- Official network: `third_party/Depth-Anything-V2/depth_anything_v2/dpt.py` (DepthAnythingV2 and DPTHead), prepared according to the environment guide.
- [Pinned official source](https://github.com/DepthAnything/Depth-Anything-V2/blob/a561b849ebae10a6f5ef49e26c83cbbcd36c71bf/depth_anything_v2/dpt.py).
- [Project adapter](../../src/p3_depth/models/runtime.py): `ImageModel` loads the official class and weights, converts RGB/BGR at the interface, applies official normalization and resizing, and restores the output size.
- [Frame-wise runner and saved outputs](../../scripts/part1_baseline/run_framewise.py).
- [Model paper](https://arxiv.org/html/2406.09414v1): relative output and metric models are different settings.

## Commands

```powershell
python scripts/part1_baseline/run_stereo_suite.py --help
python scripts/part1_baseline/run_stereo_baseline.py --help
python scripts/part1_baseline/audit_course_stereo.py --help
python scripts/part1_baseline/run_framewise.py --help
```

`run_framewise.py` defaults to `dav2_relative` and accepts only DA models. [Shared inference code](../_video_inference.py) handles prediction, timing, and saving. New runs follow the [part-by-part guide](../../docs/rerun_by_part.md) and save by default under `outputs/part1_baseline/`, including a standalone DA video independent of Parts 2 and 3.

The historical 15-scene stereo result has retained-prediction MAE 1.3113 px and pooled GT-pixel coverage 62.65%. These use different aggregation rules; the low conditional error does not imply that the full image is accurate. The standalone DA video belongs to Part 1; Part 3 generates the multi-method comparison video.

## Selected error-distribution figures

[`plot_stereo_distributions.py`](plot_stereo_distributions.py) generates disparity/depth box plots and coverage labels for selected scenes from saved stereo analysis CSV files. Use `--samples` to choose scenes. By default, figures go to the corresponding analysis directory under `selected_figures/`. The script does not depend on the report build tools. See the [analysis workflow](../../docs/analysis_workflow.md) for full recalculation and usage.
