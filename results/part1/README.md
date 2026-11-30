# Part 1 — baseline behaviour

Stereo uses 15 Middlebury trainingQ scenes: Adirondack/Pipes for development, 13 for evaluation. SGBM is evaluated against disparity/depth GT; it is not directly ranked against NYUv2 single-image models.

On the 13 evaluation scenes, custom LR rejection changes all-GT macro disparity MAE on retained predictions from 1.8905 to 1.3369 px, while pooled coverage falls from 74.75% to 61.26%. This is a reliability/coverage tradeoff, not a uniform accuracy gain. The matcher and its internal settings are identical; the control toggles only our explicit post-check.

See `stereo_lr_summary.csv`, `stereo_lr_per_scene.csv`, `stereo_rejections.csv`, `stereo_course_per_scene.csv` and source hashes. Original media: outputs/part1_baseline/stereo/.

DA V2 Small on the 70-frame DAVIS rollercoaster recovers large track/support/sky structure. Thin members can be omitted. Matching-frame panels and full video are in outputs/part2_models/video_comparison/course_rollercoaster_70/submission_analysis/. Fixed frames alone cannot establish flicker magnitude; video is provided for temporal inspection. No video GT accuracy score is claimed.
