# Part 3 — UniDepth adaptation

## Final study

[Full analysis](sample_efficiency/test_analysis/final_report.md) · [Summary](sample_efficiency/test_analysis/summary.json) · [Per-seed results](sample_efficiency/test_analysis/per_seed.csv) · [Per-run records](sample_efficiency/records.zip).

R is F3 Residual; L is last-four encoder attention rank-8 LoRA; J trains both jointly; S freezes the matching L-best parent before Residual training. Six nested counts, three seeds and 72 stages share a single B0. All 145 test identities (B0 plus best/final for 72 stages) were frozen before this test run. Earlier test exposure is disclosed.

J577 has the lowest mean test best AbsRel in this study, while validation J577-minus-L577 intervals overlap. Dense-error improvements do not uniformly improve boundary F1 or stopping-point stability. Best/final, failed endpoints and all seeds are retained.

## Design evidence

The [design-selection appendix](../../report/final/appendix.pdf) presents the step-by-step comparison tables and interpretation. The directories below retain the underlying configurations, curves and per-image numerical evidence.

| Experiment | Results |
|---|---|
| Initial input/architecture/output/loss controls | [Initial Residual](design/initial/README.md) |
| Additional inputs and combinations | [Input study](design/inputs/README.md) |
| F2/F3/P2/P3/G2/G3 and LoRA parameter search | [Fusion and LoRA](design/fusion_lora/README.md) |
| StyleSketch-inspired SS1 | [StyleSketch](design/stylesketch/README.md) |
| ES0/EF2/EF3/ESS1/EP2/EP3 | [Encoder controls](design/encoder/README.md) |

[Design protocol and commands](../../docs/design_experiments.md). Historical epoch budgets are not the same as the final step budget. Validation AbsRel and the predefined tie rule selected F3; a higher F1 alone does not reverse that choice.

## What the Residual changes

[Correction analysis](residual_diagnostics/README.md) · [Protocol](../../docs/residual_correction_diagnostics.md) · [Maps](../../report/final/figures/residual_corrections.png).

This post-hoc n=577 analysis shows correction magnitude, local benefits/harms, overlap with LoRA and removal of the joint residual branch at inference. It does not reselect models or identify the causal role of that branch during training.
