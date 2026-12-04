# Part 3 — UniDepth adaptation

[Reproduction](../../docs/reproduction.md) · [Final training protocol](../../docs/sample_efficiency_plan_20261127.md) · [Design controls](../../docs/design_experiments.md) · [Results](../../results/part3/README.md).

| Entry | Purpose |
|---|---|
| prepare_sample_cache.py | Prepare the final F3 branches and training inputs |
| run_sample_efficiency.py | Nested IDs, numerical preflight, B0 and R/L/J/S training queue |
| evaluate_sample_efficiency.py | Inference bridge, identity freeze and test endpoints |
| analyze_sample_efficiency.py | Curves, paired statistics, stability and best/final analysis |
| analyze_residual_corrections.py | Frozen n=577 corrections, local gains, overlap and joint-branch intervention |
| run_residual_study.py / run_residual_jobs.py | Initial factors and retained combination controls |
| run_input_study.py | Additional input designs |
| run_adaptation_selection.py | Decoder fusion selection and independent LoRA search |
| run_stylesketch_residual.py | SS1 preparation, preflight and training |
| run_encoder_residual.py | ES0, EF2, EF3, ESS1, EP2 and EP3 |

The shared feature/model implementations live in `src/p3_depth/`. Numerical preflights remain necessary for the training queues. The SS1 low-memory recovery entrypoint is retained for its recorded storage backend. Reports use distinct historical epoch budgets and final step budgets.

All new output and optional record exports stay under the configured local study. Published results are not overwritten automatically. `analyze_sample_efficiency.py --saved-study --test` verifies archived source identities before reading historical saved outputs. Exact old training uses its recorded source rather than bypassing a freeze.
