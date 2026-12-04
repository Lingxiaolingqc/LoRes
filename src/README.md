# Experiment implementation

CLI entrypoints live in scripts; this folder holds code they import.

| Package under p3_depth | Function |
|---|---|
| data | Middlebury calibration, NYUv2 labels/splits and timestamped video |
| models | Official model wrappers and StereoSGBM |
| evaluation | Course metrics, coverage and boundary diagnostics |
| visualization, application.py | Output media and depth-aware blur |
| residual, residual_inputs | Residual CNN, losses, input controls, cache and training |
| adaptation_study | Feature-fusion designs and LoRA selection |
| stylesketch_residual | Attributed StyleSketch-inspired candidate |
| encoder_residual | Encoder-feature alternatives |
| sample_efficiency | Final R/L/J/S study, stopping rules and checkpoints |

Source snapshots in the result archives preserve historical experiment implementations. This directory contains the active implementation used by the reproduction commands.
