# LoRes: Low-Rank and Residual Adaptation for Sample-Efficient Monocular Metric Depth

AIAA3201 Project 3 · Qinchuan XIAO / Jun Yu Eugene YIP · Spring 2027 task specification, revised 2026-10-31.

We reproduce classical stereo and pretrained single-image/video depth baselines, then investigate feature-based residual correction and low-rank adaptation (LoRA) of UniDepthV2 with limited labeled data. We compare independent, joint and staged training, including accuracy, boundaries, training stability and cost.

[Report](report/final/main.pdf) · [Run the experiments](docs/reproduction.md) · [Results](results/README.md) · [Historical archive](docs/history.md)

## Experiments and implementation

| Part | Official component | Our implementation and evidence |
|---|---|---|
| 1 | OpenCV StereoSGBM; Depth Anything V2 Small | Calibration, explicit left-right diagnostic, disparity/depth scoring and frame-wise rendering. [Results](results/part1/README.md) |
| 2 | UniDepthV2 ViT-S; Video Depth Anything Small | Fixed NYU metric evaluation, boundary analysis, same-frame video comparison and offline/streaming timing. [Results](results/part2/README.md) |
| 3 | Frozen/adapted UniDepthV2; established LoRA technique | Feature-based Residual R, LoRA L, joint J and staged S; design comparisons, nested sample counts and correction diagnostics. [Results](results/part3/README.md) |
| Application | Original/adapted metric predictions | Paired depth-aware background blur. [Commands](scripts/application/README.md) |

Borrowed models, datasets and StyleSketch-inspired components are attributed in the report and [design protocol](docs/design_experiments.md). Official source and weight versions are pinned in [environments](environments/README.md). Code and analyses were prepared with Codex assistance; course members are responsible for verifying and presenting the work.

## Main findings

On the fixed 654-image NYUv2 course protocol, original UniDepth gives AbsRel 0.110776, RMSE 0.392817 m and delta1 0.894781. At 577 fitting images, validation-selected J checkpoints give test AbsRel 0.083948 +/- 0.000751 across three seeds, a 24.22% relative reduction in this study. This is not a new state-of-the-art claim; boundary quality and training stability do not improve uniformly.

All 72 stages at 100/200/300/400/500/577 images completed. B0 is one shared zero-data baseline. All stopped by patience; 31/72 meet the predefined final stability criterion. Best and final endpoints remain separate. [Full analysis](results/part3/sample_efficiency/test_analysis/final_report.md).

![Sample efficiency](report/final/figures/sample_efficiency.png)

[Residual correction diagnostics](results/part3/residual_diagnostics/README.md) explain the frozen n=577 results using signed corrections, local benefits/harms, overlap with LoRA and a joint-model branch intervention. The analysis does not retrain or reselect models.

![Residual correction maps](report/final/figures/residual_corrections.png)

The specified VDA video contains 70 real frames at 24 fps in the pinned repository, although the task asks for 100. We use all 70 and disclose the discrepancy. This clip has no depth GT.

## Repository layout

| Directory | Contents |
|---|---|
| `scripts/` | Data preparation, inference, training, evaluation and figure-generation commands |
| `src/p3_depth/` | Shared models, algorithms, data readers and metrics imported by those commands |
| `configs/` | Final experiment settings, fixed split, local path example; design controls under `design/` |
| `manifests/` | Middlebury, NYUv2 and course-video sample identities |
| `environments/` | Installation, pinned dependencies, official source and weight identities |
| `docs/` | Reproduction, data, evaluation and experiment protocols |
| `results/` | Browsable summaries and compressed per-run numerical evidence |
| `report/final/` | Report PDF, LaTeX source, references and figures |

Preparation creates ignored local `data/`, `checkpoints/` and `third_party/` directories. Experiments create `outputs/`. Follow [reproduction](docs/reproduction.md) for their contents and locations; set machine paths in `configs/paths.local.yaml`.

The complete pre-cleanup source, development tests and process records remain accessible through the [archive](docs/history.md). Historical numerical identities are preserved; completed runs reject incompatible source changes.
