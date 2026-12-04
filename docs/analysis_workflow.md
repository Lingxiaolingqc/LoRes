# Analysis outputs

Metrics and provenance stay beside experiment outputs; interpretation is separate from measured values. [Current results index](../results/README.md).

- Part 1: analyze_stereo, analyze_stereo_lr, plot_stereo_distributions; saved disparity, coverage, GT errors and LR rejection panels.
- Part 1 video: analyze_framewise; fixed frames and recorded runtime.
- Part 2: analyze_nyuv2, evaluate_nyuv2_boundaries, plot_nyuv2_cases; fixed-crop depth and edge errors.
- Part 2 video: analyze_video_comparison, analyze_vda_modes; matching-frame fixed-scale panels and measured resources. No video depth GT.
- Part 3: analyze_sample_efficiency; curves, per-image metrics, paired scene intervals, best/final endpoints and data increments.
- Part 3 explanation: analyze_residual_corrections; frozen n=577 raw corrections, boundary/interior gains and harms, overlap with LoRA, and the joint model's residual branch. [Existing analysis](../results/residual_diagnostics_20261204/README.md) and [recalculation requirements](residual_correction_diagnostics.md#recalculate-from-a-completed-study).

After code reorganization, `--saved-study` verifies archived numerical sources rather than current-code identity. Training still verifies the live freeze. Do not overwrite development summaries referenced by an existing test freeze; use a copied study for exploratory analysis.

Part directories provide reviewer navigation; historical record folders keep their original names and hashes. Current report: [report/final](../report/README.md).
