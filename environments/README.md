# Environment and official model sources

Use the [verified CUDA environment](cuda.md) and [course-order reproduction commands](../docs/reproduction.md) for the final study. The recorded Windows run used Python 3.13.5 and an RTX 4060 Laptop GPU; dependency versions are in [cuda_environment.json](cuda_environment.json). The package itself supports Python 3.10 or newer, and `scripts/check_setup.py` runs without optional model dependencies.

| Course use | Official implementation | Checkpoint record |
| --- | --- | --- |
| Part 1: frame-wise DA V2 Small, relative depth | [Depth Anything V2](https://github.com/DepthAnything/Depth-Anything-V2) | [model_sources.yaml](model_sources.yaml) |
| Part 2 and Part 3: UniDepthV2 Small, metric depth | [UniDepth](https://github.com/lpiccinelli-eth/UniDepth) | [model_sources.yaml](model_sources.yaml) |
| Part 2: VDA Small, relative video depth | [Video Depth Anything](https://github.com/DepthAnything/Video-Depth-Anything) | [model_sources.yaml](model_sources.yaml) |

The pinned source revisions, checkpoint hashes and download locations are recorded in [model_sources.yaml](model_sources.yaml) and [model_assets.json](model_assets.json). [depth_models.md](depth_models.md) and [unidepth.md](unidepth.md) retain earlier setup and model checks, including metric-checkpoint experiments outside the final video comparison. The formal relative-video run used 70 real frames from the pinned example video; its preparation and evaluation commands are in [reproduction.md](../docs/reproduction.md).

For Middlebury reading and diagnosis, `python -m pip install -e ".[data,stereo]"` supplies the optional data and OpenCV dependencies; no GPU or opencv-contrib package is required. The [Middlebury data record](../docs/middlebury_data.md) documents the original input checks. Model files, datasets and local paths are not stored in Git.

`configs/models.example.yaml` is an example of model choices, not a runnable inference configuration. Its `null` values are intentionally unfilled; the pinned sources and actual experiment configurations above define completed runs.
