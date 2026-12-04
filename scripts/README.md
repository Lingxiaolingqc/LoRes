# Experiment commands

Run from the repository root after configuring [the environment](../environments/cuda.md).

| Part | Main commands |
|---|---|
| [Part 1](part1_baseline/README.md) | run_stereo_baseline, run_stereo_suite, analyze_stereo_lr, run_framewise |
| [Part 2](part2_models/README.md) | run_nyuv2, evaluate_course_nyu, evaluate_nyuv2_boundaries, run_video, run_vda_mode |
| [Part 3](part3_improvement/README.md) | prepare_sample_cache, run_sample_efficiency, evaluate_sample_efficiency, analyze_sample_efficiency, analyze_residual_corrections |
| [Application](application/README.md) | render_metric_blur |

Root scripts prepare shared data/models. Files starting with `_` are imported helpers. Part 3 research scripts support retained adaptation experiments. Report-layout and packaging programs are not in this experiment code tree.

[Reproduction order](../docs/reproduction.md) · [Analysis outputs](../docs/analysis_workflow.md).
