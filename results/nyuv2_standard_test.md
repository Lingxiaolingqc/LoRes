# NYUv2 standard test results: 2026-10-28

All three fixed Small models ran on the standard 654 test IDs, and every metric was recalculated from saved raw predictions. UniDepthV2 and DA V2 Hypersim metric directly output metric Z depth; DA V2 relative was analyzed separately with GT alignment. Data preparation, crop, units, and the seven metrics follow the [evaluation protocol](../docs/evaluation_protocol.md).

All three used FP16 on the same RTX 4060 Laptop GPU, with an actual 434×574 encoder input and 480×640 output. UniDepth used `resolution_level=0`; DA used a 434-pixel short side. These are the settings recorded for this project, not claims of equivalence to other model sizes or default resolutions in the papers.

## Depth and boundaries

| Model / evaluation mode | AbsRel | RMSE (m) | full-GT δ1 | Coverage | Boundary F1 |
| --- | --- | --- | --- | --- | --- |
| UniDepthV2 ViT-S / direct metric | 0.112243 | 0.416660 | 0.893111 | 100% | 0.522902 |
| DA V2 Small Hypersim / direct metric | 0.280108 | 0.815147 | 0.519935 | 100% | 0.505657 |
| DA V2 Small relative / GT aligned | 0.062102 | 0.311352 | 0.953786 | 99.8471% | 0.575487 |

The [result directory](nyuv2_test_20261028/) contains all seven metrics, full-GT δ1/2/3, per-image depth and boundary records, and resource statistics. [summary.csv](nyuv2_test_20261028/summary.csv) is the summary table; [provenance.json](nyuv2_test_20261028/provenance.json) records the fixed models, run settings, source code, and dataset-manifest hashes.

In the direct metric comparison, UniDepth outperforms DA Hypersim on AbsRel, RMSE, and δ1 under these settings. The relative model uses a GT-fitted scale and shift for each image, so it cannot share an accuracy ranking with the two direct metric rows.

For `nyuv2_0650`, the relative model's fitted inverse-depth scale was negative, so it could not yield an aligned depth map with the declared direction. The image remains as a failure: coverage=0, full-GT δ=0, and conditional errors are undefined. Conditional-error means for this model use 653 images; full-GT metrics and coverage still include all 654. Raw predictions were not altered, reversed, or removed.

Boundaries use this project's explicit depth-discontinuity definition: the maximum absolute four-neighbor log-depth difference exceeds ln(1.1), with matching inside the fixed GT region and a 2 px distance tolerance. Table precision, recall, and F1 are pooled over edge pixels; missing predictions still reduce GT recall. This is not a direct reproduction of a particular paper's boundary-metric value.

## Resources and visualization

| Model | Mean inference time | Throughput | Peak allocated / reserved |
| --- | --- | --- | --- |
| UniDepthV2 ViT-S | 43.68 ms | 22.89 fps | 0.393 / 0.445 GiB |
| DA V2 Small metric | 56.83 ms | 17.60 fps | 0.270 / 0.311 GiB |
| DA V2 Small relative | 58.53 ms | 17.08 fps | 0.270 / 0.311 GiB |

After warming up on one train image, inference was timed synchronously, one image at a time, across all 654 images. Timing includes official preprocessing, transfer, model execution, and restoration to the original size, but excludes file reading, saving, and evaluation. This is one complete run on the recorded machine. GPU memory is reported by the PyTorch allocator and excludes other processes on the computer.

The [comparison figure](nyuv2_test_20261028/comparison.png) uses a reproducible selection rule: median UniDepth RMSE sample `0285`, maximum-error sample `0090`, and relative-alignment failure `0650`. Display is fixed to 0–10 m; visual clipping does not change raw values or metrics. UniDepth RMSE for `0090` is 3.9283 m, showing that good average performance can coexist with a large scale error. Sample `0650` contains a mirror; reflections may complicate correspondence between predictions and GT, but the image alone cannot establish the failure cause.

## Reproduction

After preparing the [CUDA environment](../environments/cuda.md) and fixed model assets, run each of `unidepth`, `dav2_metric`, and `dav2_relative` in a new output directory:

```sh
python scripts/part2_models/run_nyuv2.py --model unidepth --subset test --device cuda --precision fp16 --output-dir outputs/reproduce/unidepth
python scripts/part2_models/verify_nyuv2_run.py --run outputs/reproduce/unidepth
python scripts/part2_models/evaluate_nyuv2_boundaries.py --run outputs/reproduce/unidepth --output-dir outputs/reproduce/unidepth_boundaries
```

Success criteria are 654 unique standard test IDs, passing prediction/GT hash checks, and exact recalculation of all saved metrics. Relative alignment may fail, but failures must be counted explicitly and denominators retained. The depth-inference source revisions were `e3ed7d8` for the two direct metric models and `1429c30` for the relative model; full SHA-256 hashes of relevant implementation files are saved with the results.
