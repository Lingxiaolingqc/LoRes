# Numerical and protocol checks

Run `python -m unittest discover -s tests -v` from the repository root with experiment dependencies installed.

Checks cover calibration, stereo, masks/units, course clipping, depth boundaries, video exports, Residual/LoRA shapes and gradients, splits, schedules and the depth-aware application. They do not replace real-model experiments or verify report layout.
