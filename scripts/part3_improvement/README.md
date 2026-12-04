# Part 3 — UniDepth adaptation

The final experiment is R/L/J/S sample efficiency. Read [the frozen plan](../../docs/sample_efficiency_plan_20261127.md), [results](../../results/part3/README.md) and [reproduction](../../docs/reproduction.md).

| Entry | Purpose |
|---|---|
| prepare_sample_cache.py | Prepare only final-study features and training inputs |
| run_sample_efficiency.py | Nested subsets, preflight, baseline, training or serial queue |
| evaluate_sample_efficiency.py | Inference bridge, identity freeze and test endpoints |
| analyze_sample_efficiency.py | Per-image comparisons, scene intervals, curves and panels |
| analyze_residual_corrections.py | Frozen n=577 residual maps, boundary/interior gains, R/L overlap and J branch intervention |
| run_residual_study.py / run_input_study.py | Initial factors and input combinations |
| run_fusion_ablations.py / run_lora_study.py | Feature fusion controls and LoRA parameter search |
| run_stylesketch_residual.py | Official-inspired SS1 candidate |
| run_encoder_residual.py | ES0, EF2, EF3, ESS1, EP2 and EP3 |

Other files analyze, render, benchmark or support these experiments. Historical epoch-budget controls are not directly interchangeable with the final 6000-step schedule.

Chosen R: F3 decoder init/mid/late concatenation. Chosen L: last-four encoder attention rank 8, lr=3e-4. The final study uses 577 fitting / 218 scene-disjoint validation and 654 test after freezing identities.

After source reorganization, `analyze_sample_efficiency.py --saved-study --test` verifies archived training sources before reading saved outputs. This does not authorize training with mismatched sources. Exact historical runs require their recorded source revision/snapshot.
