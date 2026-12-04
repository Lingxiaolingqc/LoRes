# Part 1 — stereo and frame-wise depth

Use [reproduction](../../docs/reproduction.md#part-1), [data preparation](../../docs/data.md) and [evaluation](../../docs/evaluation_protocol.md). [Results](../../results/part1/README.md).

`run_stereo_baseline.py` handles a single pair; `run_stereo_suite.py` tunes on two fixed dev scenes or runs all 15 pairs. Both save arrays and visualizations. `audit_course_stereo.py` exports course disparity MAE and valid fraction from saved arrays. `analyze_stereo_lr.py` compares pre/post-check errors and coverage. `analyze_stereo.py` and `plot_stereo_distributions.py` produce the detailed analysis.

`run_framewise.py --model dav2_relative` runs official DA V2 Small on the shared course-video cache. `analyze_framewise.py` renders fixed-frame evidence. These are relative predictions, not metric NYU estimates.
