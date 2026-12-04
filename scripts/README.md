# Experiment commands

Run commands from the repository root in the configured [environment](../environments/README.md). Follow [reproduction](../docs/reproduction.md) for the full sequence.

| Part | Main entries |
|---|---|
| [Part 1](part1_baseline/README.md) | run_stereo_baseline, run_stereo_suite, audit_course_stereo, analyze_stereo_lr, run_framewise |
| [Part 2](part2_models/README.md) | run_nyuv2, evaluate_course_nyu, evaluate_nyuv2_boundaries, run_video, run_vda_mode |
| [Part 3](part3_improvement/README.md) | prepare_sample_cache, run_sample_efficiency, evaluate_sample_efficiency, analyze_sample_efficiency, analyze_residual_corrections |
| [Application](application/README.md) | render_metric_blur |

Root preparation scripts obtain model assets and prepare data. Underscore-prefixed files are imported helpers. Analysis/rendering scripts produce the reported statistics and figures from saved outputs. Design-selection experiments follow [their protocol](../docs/design_experiments.md). Development-only checks and old standalone entrypoints remain in the [archive](../docs/history.md).
