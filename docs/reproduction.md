# Reproduction, in course order

Start from a fresh checkout on Windows with an NVIDIA CUDA GPU:

```powershell
git clone https://github.com/Lingxiaolingqc/LoRes.git
Set-Location LoRes
```

Run the sections in order. Data, pretrained weights and generated outputs are not included in Git. No private files or earlier experiment runs are required for the main sequence. Keep the source unchanged after training starts so that resume and evaluation identity checks agree.

## Environment and data

### 1. Environment and local directories

Run the commands below from the repository root in PowerShell. Install the environment using [environment setup](../environments/README.md), then install the project with its data dependencies:

```powershell
$py = ".\.venv-cuda\Scripts\python.exe"
& $py -m pip install -e ".[data,stereo,nyu,video]"
if (-not (Test-Path -LiteralPath "configs/paths.local.yaml")) {
    Copy-Item -LiteralPath "configs/paths.example.yaml" -Destination "configs/paths.local.yaml"
}
$localDirectories = @(
    "data/middlebury", "data/nyuv2", "data/videos/raw",
    "checkpoints/unidepth-v2-vits14", "third_party"
)
foreach ($directory in $localDirectories) {
    New-Item -ItemType Directory -Path $directory -Force | Out-Null
}
```

Use the default directory layout for this complete sequence. `paths.local.yaml` configures the Part 1/2 data locations and official model/checkpoint roots; it is not a global override for every experiment. Part 3 also reads data/cache/output paths from `configs/sample_efficiency_20261127.json`, and its split reader uses `data/nyuv2/splits.mat`. Keep those default paths (directory links to external storage are acceptable).

### 2. Official source code and pretrained weights

In a fresh checkout, obtain the three official repositories at the recorded revisions:

```powershell
git clone https://github.com/DepthAnything/Depth-Anything-V2.git third_party/Depth-Anything-V2
git -C third_party/Depth-Anything-V2 checkout a561b849ebae10a6f5ef49e26c83cbbcd36c71bf
git clone https://github.com/DepthAnything/Video-Depth-Anything.git third_party/Video-Depth-Anything
git -C third_party/Video-Depth-Anything checkout 4f5ae23172ba60fd7bc11ef671cca678842c7072
git clone https://github.com/lpiccinelli-eth/UniDepth.git third_party/UniDepth
git -C third_party/UniDepth checkout 8d8cfe4c7ee15297099983607febf0d4f32eb3d6
```

If a clone already exists, check its revision with `git -C <directory> rev-parse HEAD` instead of cloning over it. Source identities are recorded in [model_sources.yaml](../environments/model_sources.yaml). Preserve upstream licenses and attribution; any upstream changes need a recorded patch and base commit.

Download the two Small relative-depth checkpoints used in Parts 1 and 2:

```powershell
& $py -X utf8 scripts/prepare_model_assets.py --model dav2_relative
& $py -X utf8 scripts/prepare_model_assets.py --model vda_relative
```

This downloader creates its checkpoint subdirectories and verifies the pinned file sizes and SHA-256 hashes in [model_assets.json](../environments/model_assets.json). For a custom weight location, pass `--checkpoint-root` matching `checkpoint_root` in your local configuration.

UniDepth uses a separate configuration and weight file. Download both to the directory created above:

```powershell
curl.exe --fail -L --retry 5 -o checkpoints/unidepth-v2-vits14/config.json https://huggingface.co/lpiccinelli/unidepth-v2-vits14/resolve/038c238f06c87b6c2f5b3749fd51fbf442b1f218/config.json
curl.exe --fail -L --retry 5 -o checkpoints/unidepth-v2-vits14/model.safetensors https://huggingface.co/lpiccinelli/unidepth-v2-vits14/resolve/038c238f06c87b6c2f5b3749fd51fbf442b1f218/model.safetensors
```

For existing installations, reuse verified files. The model entrypoints check the official source revision and checkpoint hashes before inference. Keep downloaded weights local and follow their licenses.

### 3. Datasets and the supplied video

| Input | Required location under the default paths | Preparation details |
|---|---|---|
| Middlebury trainingQ | The input and GT archives extracted under `data/middlebury/` | [Download links and directory layout](data.md#middlebury) |
| NYUv2 labeled data | `data/nyuv2/nyu_depth_v2_labeled.mat` and `data/nyuv2/splits.mat` | [Download links and official split](data.md#nyuv2) |
| Course video | `data/videos/raw/course_rollercoaster_70.mp4` | Copy the clip from the pinned VDA checkout using the command below |

After placing the two NYUv2 files, extract the RGB/depth pairs and copy the supplied video:

```powershell
& $py -X utf8 scripts/prepare_nyuv2.py --output-dir outputs/nyuv2_preparation
Copy-Item -LiteralPath "third_party/Video-Depth-Anything/assets/example_videos/davis_rollercoaster.mp4" -Destination "data/videos/raw/course_rollercoaster_70.mp4"
```

NYUv2 preparation creates `processed/rgb` and `processed/depth`, validates all 1,449 pairs and preserves the official 795/654 split. Use a new inspection output directory when rerunning. The pinned video contains 70 frames at 24 fps; Part 1 prepares its timestamped cache and verifies the registered source. Dataset/sample identities belong in `manifests/`, which stays in Git. See the [video protocol](evaluation_protocol.md#video-and-efficiency) for interpretation and display settings.

### 4. Generated outputs

Experiment commands create `outputs/` and their result subdirectories as needed. The defaults are `part1_baseline/`, `part2_models/`, `part3_improvement/` and `application/metric_blur/`; [output_layout.yaml](../configs/output_layout.yaml) defines shared output paths. Detailed arrays, training checkpoints and videos remain local. Compact experiment records are indexed in [results](../results/README.md). Existing outputs should be reused only through a command that explicitly supports reuse or resume.

## Part 1

```powershell
& $py -X utf8 scripts/part1_baseline/run_stereo_baseline.py --sample Adirondack
& $py -X utf8 scripts/part1_baseline/run_stereo_suite.py --phase all
& $py -X utf8 scripts/part1_baseline/audit_course_stereo.py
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

The freeze command requires all 72 stages, numerical summaries and the cached/live inference bridge. A manually authored visual review is optional; absence is recorded as null and does not block numerical evaluation. A new run freezes the current source and is a reproduction attempt, not the original experiment identity. Shapes, gradients, frozen parameters and cached/live prediction agreement are checked before training. The 577/218/654 split and fixed sample IDs remain unchanged. No new all-795 refit is part of this sequence.

## Published results and design controls

Open [results](../results/README.md) to read the reported tables without running models. Each `records.zip` contains original configurations, curves and per-image metrics; its manifest verifies those bytes. Extract it into a separate directory for inspection. It is not a pretrained-checkpoint download and should not be copied over a new run's outputs. The commands above train the selected methods and regenerate their predictions and figures.

The earlier design comparisons have separate configurations and schedules. To reproduce them, follow [design experiments](design_experiments.md) in a second fresh checkout: their seven-feature cache has a different schema from the three-feature cache above. Do not combine the two workflows in one output tree or run training alongside timing measurements.

## Explanation of the completed adaptation study

After the final test run, [Residual correction diagnostics](residual_correction_diagnostics.md) inspect the n=577 best checkpoints without retraining. For the completed analysis, open the [results and interpretations](../results/part3/residual_diagnostics/README.md); no local data or weights are needed to read those records.

Recalculation requires the completed study's data, pretrained weights, best checkpoints, frozen source records and saved test metrics/predictions. Follow the [diagnostic commands](residual_correction_diagnostics.md#recalculate-from-a-completed-study): `preflight`, `infer`, `summarize`, then optional `clean`. Pass a new `--output` directory to every phase, and `--study` when using a different completed study. The diagnostic checks both historical and current source layouts. Numerical source, checkpoint or analysis changes cannot reuse an existing diagnostic directory.

## Application

```powershell
& $py -X utf8 scripts/application/render_metric_blur.py
```

This consumes the final study's saved fixed predictions. It generates paired PNGs and provenance. Report compilation and submission requirements are in the [report guide](../report/README.md).
