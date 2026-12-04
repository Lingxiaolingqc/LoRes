# Part 3 — UniDepth adaptation

## Main experiment

[Complete final analysis](../sample_efficiency_records_20261127/test_analysis/final_report.md) · [Machine-readable review](../sample_efficiency_records_20261127/test_analysis/final_review.json).

R: F3 Residual; L: last-four encoder attention rank-8 LoRA; J: joint R+L; S: frozen L followed by R. Six nested counts, three seeds, 72 stages. B0 is shared. All 145 test identities (B0 plus best/final for 72 stages) were frozen before this test run. The test set had been viewed earlier in the project, so it is not a previously unseen blind test.

J577 has the lowest mean test best AbsRel in this experiment, but validation J577 versus L577 has overlapping paired intervals. Small-data LoRA is already effective. Staged dense-error gains can accompany worse boundary F1. Keep the full negative and unstable endpoints in the analysis.

## Design evidence

[Residual correction diagnostics](../residual_diagnostics_20261204/README.md) add a post-hoc explanation of the n=577 results: raw correction maps, boundary/interior benefits and harms, overlap with LoRA, and the residual branch within jointly trained weights. [Protocol](../../docs/residual_correction_diagnostics.md).

| Step | Records |
|---|---|
| Inputs / architecture / output / loss controls | [Initial Residual](../residual_records_20261118/) |
| Additional inputs and combinations | [Input study](../residual_input_records_20261119/) |
| F2/F3/P2/P3/G2/G3 and LoRA search | [Feature fusion / LoRA](../fusion_lora_records_20261119/) |
| Official-inspired SS1 | [StyleSketch](../stylesketch_records_20261120/) |
| ES0/EF2/EF3/ESS1/EP2/EP3 | [Encoder study](../encoder_residual_records_20261125/README.md) |
| Nested data, stopping and test | [Sample efficiency](../sample_efficiency_records_20261127/) |

These earlier design controls use their own declared budgets. F3 was selected by validation AbsRel with the fixed tie rule. A better boundary score alone does not reverse that selection. Original plans and frozen records remain intact.
