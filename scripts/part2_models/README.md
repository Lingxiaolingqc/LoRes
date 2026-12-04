# Part 2 — metric and video depth

Use [reproduction](../../docs/reproduction.md#part-2) and the [evaluation protocol](../../docs/evaluation_protocol.md). [Results](../../results/part2/README.md).

`run_nyuv2.py --model unidepth` runs RGB-only official UniDepthV2 and saves raw predictions plus PNGs. `evaluate_course_nyu.py` computes the formal clipped NYU score; `evaluate_nyuv2_boundaries.py` adds boundary diagnostics. `analyze_nyuv2.py` and `plot_nyuv2_cases.py` generate tables/cases from saved outputs.

`run_video.py --model vda_relative` runs official offline VDA. `analyze_video_comparison.py` compares DA/VDA on identical frames. `run_vda_mode.py` runs matched offline/streaming measurements; `analyze_vda_modes.py` summarizes their latency, memory and visual evidence. Relative video has no depth GT.
