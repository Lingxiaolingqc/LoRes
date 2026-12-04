# Single-pair StereoSGBM baseline

Primary maintainer: A / Qinchuan XIAO. This document records the first single-pair check on Middlebury v3 `trainingQ/Adirondack`, at the original width 718 × height 496 and labeled `dev`. The later fixed-configuration run covers two dev and 13 evaluation pairs; see the [stereo suite](stereo_suite.md). This document preserves the initial end-to-end calculation and output interface rather than replacing the full results.

The first run was completed. Its measurements, preview, code SHA, and environment are in the [2026-10-20 result record](../results/stereo_adirondack_20261020.md).

## Run

Run from the repository root (no GPU, PyTorch, model weights, or opencv-contrib required):

```sh
python -m pip install -e ".[data,stereo]"
python -m unittest discover -s tests -v
python scripts/part1_baseline/run_stereo_baseline.py --sample Adirondack
```

Data paths use `configs/paths.local.yaml`; `--data-root "your Middlebury directory"` can override them. By default, a unique `outputs/stereo_Adirondack_<UTC timestamp>/` directory is created. `--output-dir` must name a new directory; an existing one is rejected to avoid overwriting historical runs. The entry point reads `manifests/middlebury.csv` and processes only the selected pair. Set its `dev/evaluation` split before changing scenes.

## Matching and units

1. Input is rectified left/right RGB. Convert to grayscale in RGB channel order without resizing or cropping.
2. `configs/stereo_sgbm.yaml` sets block size 5, uniqueness 10, speckle window 100, speckle range 2, and pre-filter cap 31. It uses `SGBM_3WAY` with grayscale `P1=200` and `P2=800`. These were initial fixed parameters, not values optimized against Adirondack GT.
3. Left disparity is `dL=xL-xR`, with search lower bound 0. A conservative calibration-based `ndisp=73` is rounded upward to the next multiple of 16, giving 80 integer candidates, 0-79 px. **GT minimum/maximum disparity and `vmin/vmax` are not used to tune the search.**
4. Divide OpenCV's int16 output by 16 to obtain pixel disparity. Convert the invalid sentinel `(minDisparity-1)*16` to NaN. Zero disparity is not automatically invalid.
5. Match again with left and right inputs swapped. Right disparity is `dR=xR-xL`, with lower bound `-79` and 80 candidates. Both matchers use the same uniqueness/speckle settings and built-in `disp12MaxDiff=1`.
6. Explicit left-right check: sample right disparity on the same row at `xR=xL-dL`, using nearest-neighbor `floor(xR+0.5)`. The coordinate must be inside the image, both disparities must be valid, and `abs(dL+dR)<=1 px`. Left disparities failing these checks remain NaN; there is no WLS or hole filling.
7. Convert to camera-axis Z depth in meters:

   `Z = f_px × (baseline_mm / 1000) / (dL + doffs_px)`

   Adirondack uses `f=1038.018 px`, `baseline=176.252 mm`, and `doffs=53.271 px`. Retain only finite, positive Z. Do not align scale to GT or clip depth.

These conventions refer to [OpenCV StereoSGBM parameters](https://docs.opencv.org/4.x/d2/d85/classcv_1_1StereoSGBM.html), the [fixed-point conversion in OpenCV's Python example](https://github.com/opencv/opencv/blob/4.x/samples/python/stereo_match.py), the [right-matcher sign and range](https://github.com/opencv/opencv_contrib/blob/4.x/modules/ximgproc/src/disparity_filters.cpp), and [Middlebury calibration](https://vision.middlebury.edu/stereo/data/scenes2014/). Our right matcher retains uniqueness/speckle filtering and is not identical to the ximgproc auxiliary right-matcher settings.

## Single-pair evaluation protocol

Fix two **GT-defined regions** separately: `all_gt` contains all known GT (mask 128 or 255), and `nonoccluded_gt` contains only mask 255. There is no extra crop or depth-range filter. Prediction failures do not change the GT region.

- `coverage = valid predicted pixels / pixels in the GT region`; report the invalid fraction and absolute count too.
- `bad1/bad2 = (valid predictions whose absolute disparity error is strictly greater than 1/2 px + invalid predictions) / pixels in the GT region`. Pixel units are Quarter Resolution. These are project diagnostic metrics, not a claim of matching the official leaderboard's resolution/tolerance protocol.
- Compute depth metrics only where the fixed GT region has valid predictions. Fields are explicitly marked `on_valid`; do not compare methods without coverage. If no prediction is valid, errors are JSON `null` and the bad fraction is 1. An empty GT region raises an error.

For valid prediction `p`, GT `g`, and intersection size `N`:

| Metric | Definition |
| --- | --- |
| AbsRel | `mean(abs(p-g)/g)`, dimensionless |
| SqRel | `mean((p-g)^2/g)`, in m |
| RMSE | `sqrt(mean((p-g)^2))`, in m |
| RMSE-log | `sqrt(mean((ln(p)-ln(g))^2))`, natural logarithm |
| δ1/2/3 | `mean(max(p/g,g/p) < 1.25^k)`, strict inequality, k=1/2/3 |

At the time of this first single-pair record, the multi-method summary, NYUv2 crop, relative alignment, boundary evaluation, and temporal evaluation had not yet been implemented and frozen. The later [evaluation protocol](evaluation_protocol.md) and [results index](../results/README.md) document subsequent work.

## Outputs and handoff

```text
outputs/<run_id>/
  predictions/Adirondack.npy     # float32 H×W, Z depth in m, invalid as NaN
  masks/Adirondack.npy           # bool H×W, valid predictions
  disparities/Adirondack.npy     # float32 H×W, left disparity in px after LR check
  diagnostics/                   # original left/right int16, pre-LR disparity, residuals, fixed GT regions
  predictions.csv                # relative-path index matching the A/B handoff protocol
  config_resolved.yaml            # actual search range, P1/P2, and LR rule
  metrics.json / metrics.csv     # one row each for all_gt / nonoccluded_gt
  metadata.json                  # code SHA, data/code/artifact hashes, environment, calibration, command, timing
  visualizations/Adirondack.png  # RGB, disparity, depth, mask, error, and LR residual
  run.log
```

Disparity panels share a `[0,80] px` color scale, depth panels `[0,4] m`, absolute depth error `[0,0.2] m`, and LR residual `[0,2] px`. Values beyond the displayed scale are saturated only in the visualization, not modified in the raw arrays. Gray indicates invalid/unavailable values. The recorded formal run used a clean working tree; selected results and the experiment index were committed separately to retain a reproducible code SHA.

Timing used CPU, one OpenCV thread, and disabled OpenCL, with one warm-up pair followed by one measured pair. It includes grayscale conversion, creation and execution of both matchers, explicit LR checking, and depth conversion. It excludes file I/O, GT evaluation, and plotting. This one-run measurement is not an efficiency benchmark.

This first-run record did not include B's independent reproduction. The intended cross-check covered the same data version and command, shape/dtype/NaN/mask/calibration, and recalculation of each metric; no completed B verification is claimed here.
