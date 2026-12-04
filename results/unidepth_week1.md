# UniDepthV2 ViT-S: NYUv2 development-sample smoke test

On 2026-10-21, we ran the official ViT-S model on `nyuv2_0003` (standard train split, `office_0003`) using CPU float32, 8 threads, and resolution level 0. The source commit was `7b2150b4c61be2faaedd1fa820b03de2a0a4ab01`, with a clean worktree during the run. See the [provenance](unidepth_week1_provenance.json) for source and environment details and the [reproduction guide](../environments/unidepth.md) for commands.

| Coverage | AbsRel | SqRel | RMSE | RMSE-log (ln) | δ1 | δ2 | δ3 |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 100% | 0.163188 | 0.055342 m | 0.298850 m | 0.168232 | 0.865216 | 0.995884 | 0.999962 |

Evaluation uses the fixed NYUv2 crop and the 0.001–10 m GT range. The output is metric camera-axis Z depth, without GT scale or shift alignment. The raw float32 prediction and boolean mask are local under `outputs/unidepth_nyuv2_0003_week1_20261021/`; the full-precision metrics are in the [CSV](tables/unidepth_week1_nyuv2_0003.csv).

After one warmup, one official `infer` call took **1.1207 s on CPU**. The encoder input was 434×574, and the returned prediction was 480×640. This was a pipeline smoke test, not a 654-image test result, stable throughput measurement, or GPU-memory measurement.

![UniDepthV2 raw metric result](figures/unidepth_week1_nyuv2_0003.png)

Errors are larger near the doorway and desk edge, while broad planar regions remain mostly continuous. The figure uses a fixed color scale rather than per-image normalization. This observation does not replace multi-image evaluation.

Verified checks: the official weight SHA-256 matched, strict state loading succeeded, and every metric matched exactly after the saved prediction was reloaded through the shared CLI. Using real NYUv2 GT as the prediction produced 0 errors, δ metrics of 1, and 100% coverage. This smoke-test record does not include B's independent reproduction; later DA V2 results are in [Part 1](part1/README.md).
