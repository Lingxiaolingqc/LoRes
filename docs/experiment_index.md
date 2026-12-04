# Experiment index

| Order | Study | Plan / records |
|---|---|---|
| 1 | Stereo and LR control | [Stereo](stereo_suite.md), [Part 1](../results/part1/README.md) |
| 2 | Metric / video foundations | [Part 2](../results/part2/README.md) |
| 3 | Residual factors and inputs | [Initial plan](residual_research_plan.md), [input plan](residual_inputs_plan_20261119.md) |
| 4 | Feature fusion and LoRA search | [Plan](fusion_lora_study_plan.md) |
| 5 | StyleSketch-inspired candidate | [Plan](stylesketch_residual_plan.md) |
| 6 | Encoder-feature controls | [Plan](encoder_residual_plan.md) |
| 7 | R/L/J/S sample efficiency | [Frozen plan](sample_efficiency_plan_20261127.md), [results](../results/sample_efficiency_records_20261127/test_analysis/final_report.md) |
| 8 | Residual correction diagnostics after final evaluation | [Protocol and commands](residual_correction_diagnostics.md), [results](../results/residual_diagnostics_20261204/README.md) |

All design studies are supporting evidence; the final training comparison uses one selected Residual and one selected LoRA. Earlier freezes and reported negative results remain preserved. [Run order](reproduction.md).

Step 8 explains the frozen n=577 best checkpoints through correction maps, error gains, overlap with LoRA and removal of the joint model's residual branch at inference. It does not select or train another model.
