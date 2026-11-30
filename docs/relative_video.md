# Relative video protocol

DA V2 Small processes frames independently. VDA Small uses pinned official offline temporal inference; streaming is a separate optional control. Both use identical timestamped RGB, input size 364 (actual 364x644 grid), FP16 and original 360x640 outputs.

The DAVIS rollercoaster example shipped by VDA has 70 real frames at 24 fps. It is not an NYUv2 clip. We disclose the difference from the task's requested 100; exported frames are not duplicated.

Each model uses a fixed full-clip color range. Relative values are not meters and cannot be compared as if they shared metric scale. Figures use matching indices. Observations concern structure, boundaries and visible consistency, not depth accuracy.

`run_vda_mode.py` records three synchronized repeats with resident RGB; excludes loading, decoding and rendering. Offline first API return exposes a full clip, streaming exposes a first frame. This measures API response time, not intrinsic lookahead.
