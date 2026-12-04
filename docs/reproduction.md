# Reproduction, in course order

Use a fresh checkout for a new full run. The existing local outputs are completed, source-frozen evidence; do not delete their freeze files or change hashes to resume after a code change.

## Environment and data

Follow [CUDA setup](../environments/cuda.md) and [model sources](../environments/model_sources.yaml). Install the repository (`pip install -e ".[data,stereo,nyu,video]"`) in the same model environment. Copy `configs/paths.example.yaml` to `configs/paths.local.yaml`. Prepare Middlebury trainingQ, the official NYUv2 labeled MAT and splits.mat, and the pinned VDA example video. See [Middlebury](middlebury_data.md), [NYU](nyuv2_data.md) and [video](relative_video.md). The task reminder and datasets are not redistributed in Git.

```powershell
$py = ".\.venv-cuda\Scripts\python.exe"
& $py -X utf8 scripts/check_setup.py
```

## Part 1

```powershell
& $py -X utf8 scripts/part1_baseline/run_stereo_baseline.py --sample Adirondack
& $py -X utf8 scripts/part1_baseline/run_stereo_suite.py --phase all
& $py -X utf8 scripts/part1_baseline/evaluate_course_stereo.py
& $py -X utf8 scripts/part1_baseline/analyze_stereo_lr.py
$cache = "outputs/shared/video_cache/course_rollercoaster_70"
& $py -X utf8 scripts/prepare_video.py --video data/videos/raw/course_rollercoaster_70.mp4 --clip-id course_rollercoaster_70 --scene-group davis_rollercoaster --split test --scene-type camera_motion --original-fps --source-kind course_example --source-url "https://github.com/DepthAnything/Video-Depth-Anything/blob/4f5ae23172ba60fd7bc11ef671cca678842c7072/assets/example_videos/davis_rollercoaster.mp4" --expected-frames 70 --max-frames 100 --max-long-edge 640 --registered
& $py -X utf8 scripts/part1_baseline/run_framewise.py --model dav2_relative --cache $cache --input-size 364 --device cuda --precision fp16
```

## Part 2

```powershell
& $py -X utf8 scripts/part2_models/run_nyuv2.py --model unidepth --subset test --device cuda --precision fp16
& $py -X utf8 scripts/part2_models/evaluate_course_nyu.py
& $py -X utf8 scripts/part2_models/evaluate_nyuv2_boundaries.py --protocol course_clipped
& $py -X utf8 scripts/part2_models/run_video.py --model vda_relative --cache $cache --input-size 364 --device cuda --precision fp16
& $py -X utf8 scripts/part2_models/analyze_video_comparison.py
& $py -X utf8 scripts/part2_models/run_vda_mode.py --cache $cache --mode offline
& $py -X utf8 scripts/part2_models/run_vda_mode.py --cache $cache --mode streaming
& $py -X utf8 scripts/part2_models/analyze_vda_modes.py --clip course_rollercoaster_70
```

## Part 3 — final study from a fresh checkout

The original configuration points to shared cache locations whose names reflect their first experiment. The dedicated preparation command builds only the F3 branches required by the final study; no earlier architecture search is required. Data arrays may occupy tens of GB. A full queue is a long experiment; the recorded 72 stages used roughly 30 hours in total on this laptop, not a runtime guarantee.

```powershell
& $py -X utf8 scripts/part3_improvement/prepare_sample_cache.py
& $py -X utf8 scripts/part3_improvement/run_sample_efficiency.py prepare
& $py -X utf8 scripts/part3_improvement/run_sample_efficiency.py preflight
& $py -X utf8 scripts/part3_improvement/run_sample_efficiency.py baseline
& $py -X utf8 scripts/part3_improvement/run_sample_efficiency.py queue
& $py -X utf8 scripts/part3_improvement/analyze_sample_efficiency.py --render
& $py -X utf8 scripts/part3_improvement/evaluate_sample_efficiency.py bridge
& $py -X utf8 scripts/part3_improvement/evaluate_sample_efficiency.py freeze
& $py -X utf8 scripts/part3_improvement/evaluate_sample_efficiency.py queue
& $py -X utf8 scripts/part3_improvement/analyze_sample_efficiency.py --test --render
```

A new run freezes the current source and is a reproduction attempt, not the original experiment identity. Shapes, gradients, frozen parameters and cached/live prediction agreement are checked before training. The 577/218/654 split and fixed sample IDs remain unchanged. No new all-795 refit is part of this sequence.

## Saved historical evidence

Compact JSON/CSV and source snapshots are under [results](../results/README.md). Full saved arrays/checkpoints are local. `analyze_sample_efficiency.py --saved-study --test` verifies the historical archived source and reconstructs analysis from saved outputs without training. To rerun exact historical training, use its recorded source revision; live source checks intentionally reject a mismatch.

Earlier design controls have separate configurations and schedules. Follow their linked plans in [experiment_index.md](experiment_index.md), and keep new runs in an independent checkout/output location. Do not run GPU training and timing benchmarks together.

## Explanation of the completed adaptation study

After the final test run, [Residual correction diagnostics](residual_correction_diagnostics.md) inspect the existing n=577 best checkpoints without retraining. Run `analyze_residual_corrections.py infer`, then `summarize`, then `clean`. These commands add raw correction maps and matched error/overlap statistics in a separate output folder. They do not overwrite the source-frozen study.

## Application

```powershell
& $py -X utf8 scripts/application/render_metric_blur.py
```

This consumes the final study's saved fixed predictions. It generates paired PNGs and provenance. Report compilation and submission assembly are documented separately in [submission.md](submission.md).
