# First Adirondack StereoSGBM baseline · 2026-10-20

The single-pair pipeline ran from left/right RGB through grayscale StereoSGBM, an explicit left-right consistency check, metric Z depth, raw arrays and validity mask, then metrics and visualization. It ran on CPU without a GPU.

This is an **initial fixed-parameter result on the Adirondack development sample** and does not represent performance on the other scenes. There was no parameter search or GT scale alignment. Independent reproduction by B / Jun Yu Eugene YIP was not recorded as complete.

## Traceable run

- Run ID: `stereo_Adirondack_20261020_baseline`.
- Source commit: `9b274e66c1117979c65d6dc056fef333c7b3f6e4`; the worktree was clean during the run. Later result-record commits do not change this implementation.
- Input: Middlebury v3 trainingQ, Adirondack, 718 × 496; manifest split=`dev`.
- Configuration: [input configuration](../configs/stereo_sgbm.yaml) and local resolved configuration `outputs/stereo_Adirondack_20261020_baseline/config_resolved.yaml`. Integer disparity candidates were 0–79 px, block size=5, P1=200, P2=800, and LR threshold=1 px.
- Detailed record: local `outputs/stereo_Adirondack_20261020_baseline/metadata.json`, including SHA-256 hashes of original inputs, implementation, and outputs. Artifact paths in that record are relative to the original run directory.
- Complete local artifacts: `outputs/stereo_Adirondack_20261020_baseline/`. Raw floating-point predictions were not uploaded to Git; independent reproduction requires the same data or an agreed shared location.
- Environment: Windows 11, Python 3.13.5, opencv-python 4.13.0.92 (cv2 4.13.0), NumPy 2.1.3, Pillow 11.0.0, PyYAML 6.0.2, and Matplotlib 3.9.2. OpenCV used one thread with OpenCL disabled.

## Results

| Metric | All valid GT | Nonoccluded GT |
| --- | ---: | ---: |
| GT-region pixels | 354,918 | 325,114 |
| Pixels with valid predictions | 260,077 | 254,709 |
| Prediction coverage | 73.2781% | 78.3445% |
| Invalid-prediction fraction | 26.7219% | 21.6555% |
| Disparity Bad >1 px, invalid penalized | 32.8532% | 26.9419% |
| Disparity Bad >2 px, invalid penalized | 29.9503% | 23.8892% |
| Disparity MAE, valid predictions | 0.89418 px | 0.66204 px |
| Depth AbsRel, valid predictions | 0.009963 | 0.007412 |
| Depth RMSE, valid predictions | 0.101455 m | 0.077884 m |
| Depth RMSE-log, valid predictions | 0.044547 | 0.034379 |
| Depth δ1, valid predictions | 98.6093% | 99.1202% |

**RMSE, AbsRel, and δ describe only pixels with predictions and must be read alongside coverage.** Bad1/Bad2 always use the fixed GT region as the denominator and count invalid predictions as errors. Image edges were not removed, and the prediction mask did not shrink the GT region. Full-precision fields are in the [CSV](tables/stereo_Adirondack_20261020_baseline.csv) and local `outputs/stereo_Adirondack_20261020_baseline/metrics.json`; formulas are in the [evaluation protocol](../docs/stereo_baseline.md).

One measured CPU prediction took **0.094628 s**, with 1 warmup and 1 measured call. It includes bidirectional matching, LR checking, and depth conversion, but excludes I/O, evaluation, and plotting; it is not a stable performance benchmark.

![Adirondack baseline](figures/stereo_Adirondack_20261020_baseline.png)

The left and right borders contain invalid bands caused by the search range. Chair backs, armrests, and occlusion boundaries also have holes and mismatches. Explicit LR checking cannot remove every error that is consistent in both directions. The depth map and GT share a fixed metric color scale; holes remain NaN rather than being filled for appearance. The error image shows only evaluable predictions, so gray regions must be interpreted with the mask and coverage.

## Verification and reproduction

Recorded checks passed: 22 unit/synthetic-matching tests, repository-structure checks, post-save shape/dtype/NaN/mask checks, and independent verification of dividing fixed-point disparity by 16 and applying the metric-depth formula. Independently parsing the original PFM yielded coverage, RMSE, and Bad1 values matching the saved table. Hashes of 5 input files matched the earlier data check. The pilot and clean-commit runs produced identical arrays, metrics, and preview images; an existing output directory was protected against overwrite.

This section retains the initial single-pair result from 2026-10-20. For a new run, use the [current reproduction commands](../docs/reproduction.md) and [Middlebury data instructions](../docs/middlebury_data.md); the formal 15-scene results are under [Part 1](part1/README.md). Comparisons across methods must use a common GT region and report invalid predictions, rather than ranking methods solely by RMSE on each method's retained pixels.
