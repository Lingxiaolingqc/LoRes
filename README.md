# LoRes: Low-Rank and Residual Adaptation for Sample-Efficient Monocular Metric Depth

AIAA3201 Project 3 · Qinchuan XIAO / Jun Yu Eugene YIP · Spring 2027 task specification, revised 2026-10-31.

We reproduce classical stereo and pretrained single-image/video depth baselines, then investigate feature-based residual correction and low-rank adaptation (LoRA) for improving UniDepthV2 with limited labeled data. We evaluate their individual effects and whether combining them through joint or staged training provides additional benefits.

## Start here

[Parts and code ownership](PARTS.md) · [Reproduction](docs/reproduction.md) · [Results](results/README.md) · [Report](report/README.md) · [Submission](docs/submission.md)

| Part | Experiments | Evidence |
|---|---|---|
| Part 1 | StereoSGBM, custom left-right check; DA V2 Small frame-wise relative depth | [Part 1](results/part1/README.md) |
| Part 2 | UniDepthV2 Small metric depth; VDA Small offline and streaming | [Part 2](results/part2/README.md) |
| Part 3 | UniDepth Residual R, LoRA L, joint J, staged S; design controls and sample efficiency | [Part 3](results/part3/README.md) |
| Application | Metric-depth-aware background blur | [Application](scripts/application/README.md) |

## Main results

NYUv2 course test protocol: 654 images, fixed crop/range, no GT scale fitting. Original UniDepth: AbsRel 0.110776, RMSE 0.392817 m, delta1 0.894781. At 577 fitting images, validation-selected J checkpoints give test AbsRel 0.083948 +/- 0.000751 across three seeds (24.22% relative reduction in this study). This is not a new state-of-the-art claim. Boundary quality and training stability do not improve uniformly.

All 72 stages at 100/200/300/400/500/577 images completed. Zero-data B0 is one shared baseline. All stopped by patience; 31/72 meet the predefined final stability criterion. Best and final checkpoints are reported separately. [Full analysis](results/sample_efficiency_records_20261127/test_analysis/final_report.md).

[Residual correction diagnostics](results/residual_diagnostics_20261204/README.md) inspect the frozen n=577 models: signed correction maps, matched error gains, boundary/interior statistics, overlap with LoRA and the joint model's residual branch. This is post-hoc analysis of existing checkpoints.

The pinned VDA example has 70 real frames at 24 fps, while the task asks for 100. We use all 70 without duplicating exported frames and disclose this discrepancy. This video has no depth GT.

## Layout

```text
scripts/        runnable data, inference, training, evaluation and analysis commands
src/p3_depth/   actual shared algorithms, model wrappers, losses and metrics
configs/        settings, fixed splits and experiment specifications
manifests/      dataset and sample identities
environments/   pinned official source/checkpoint versions and installation
results/        compact records and navigation by course part
report/final/   current CVPR report source and evidence figures
tests/          numerical and protocol checks
data/           local datasets (not in Git)
checkpoints/    local weights (not in Git)
third_party/    pinned official implementations (not in Git)
outputs/        generated arrays, weights, media and submission ZIPs (not in Git)
```

`src` is required experiment code imported by scripts. Historical record folders retain original names and hashes. In `fusion_lora_records_20261119`, fusion means UniDepth feature fusion. Archived source snapshots describe the runs that produced those records.

## Checks

```powershell
$py = ".\.venv-cuda\Scripts\python.exe"
& $py -X utf8 scripts/check_setup.py
& $py -X utf8 -m unittest discover -s tests -v
```

Configure [the environment](environments/cuda.md) first. Completed source-frozen runs reject resumption with changed code; use their saved source revision or a separate fresh checkout for new training.
