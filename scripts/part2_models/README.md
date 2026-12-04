# Part 2: Metric and Temporally Consistent Depth

[Project map](../../PARTS.md) · [Results tables](../../results/part2/README.md)

## UniDepthV2 ViT-S: why one image can produce meters

UniDepthV2 also uses a ViT: RGB → DINOv2 ViT-S/14 features → CameraHead estimates intrinsics → rays are generated for the pixels → DepthHead predicts 3D distances from the image and rays. The official code forms a point as `P = radius × ray` and returns its Z component in `result['depth']`. This project uses that camera-axis depth in meters.

Metric scale comes from the official model's metric supervision and learned object, scene, and camera priors. Part 2 loads the official weights only; Part 3 trains an adaptation. Predicted camera parameters help interpret image geometry, but cannot by themselves resolve scale ambiguity: in the projection `u = fX/Z + cx`, multiplying both X and Z by the same factor leaves the image coordinate unchanged. A meter-valued output therefore does not guarantee an accurate measurement for each image; NYUv2 ground truth is still needed for evaluation.

Both DA V2 and UniDepthV2 have ViT encoders. Their output meanings depend on the complete architecture, training objective, data, and checkpoint, not on whether one model uses a ViT. The video comparison uses the DA relative checkpoint. DA also provides a separate metric checkpoint, which is outside this video setting.

- Official UniDepthV2 source: `third_party/UniDepth/unidepth/models/unidepthv2/unidepthv2.py`, including inference, rays, and Z-depth.
- Official decoder: `third_party/UniDepth/unidepth/models/unidepthv2/decoder.py`, including CameraHead and DepthHead.
- [Project adapter](../../src/p3_depth/models/runtime.py): `ImageModel` passes RGB only, never test ground truth.
- [NYUv2 runner](../../scripts/part2_models/run_nyuv2.py), [course metrics](../../src/p3_depth/evaluation/course.py), and [course reevaluation](../../scripts/part2_models/evaluate_course_nyu.py).
- [Official paper](https://arxiv.org/html/2502.20110v1) and [pinned source](https://github.com/lpiccinelli-eth/UniDepth/blob/8d8cfe4c7ee15297099983607febf0d4f32eb3d6/unidepth/models/unidepthv2/unidepthv2.py).

## VDA Small: multi-frame relative depth and windows

The project passes a cached clip to the official `infer_video_depth` function. Each official forward pass takes `[1,32,3,H,W]` and returns `[1,32,H,W]`. DINOv2 extracts frame features first; temporal attention lets the spatiotemporal prediction head exchange information among 32 frame slots. The 32 slots form a temporal window, not 32 unrelated training examples.

The run uses the relative checkpoint. Window construction, keyframes, padding, inter-window scale-and-shift alignment, and stitching all come from the official implementation. The UniDepth adaptation in this project does not alter VDA.

The pinned implementation uses `INFER_LEN=32`, `OVERLAP=10`, `KEYFRAMES=[0,12,24,25,26,27,28,29,30,31]`, and `INTERP_LEN=8`. It advances 22 slots at a time. The first 10 slots of each later window reuse selected actual inputs from the previous window: two scale anchors and eight consecutive overlapping frames. They are not simply the last 10 frames of the previous window.

The following 70-frame schedule was derived from the pinned source and checked with a pure index simulation. Frame indices start at 0 and end at 69:

| Window | Two anchors | Eight overlap slots | New-frame slots |
| --- | --- | --- | --- |
| W1 | — | — | First complete input: 0–31 |
| W2 | 0, 12 | 24–31 | 32–53 |
| W3 | 0, 34 | 46–53 | 54–69, then 6 copies of the last frame |
| W4 | 0, 56 | 68, 69, then 6 copies of the last frame | 22 copies of the last frame |

The loop starts at `range(0,70,22)`, so there are four windows. The fourth still contributes to the fusion of shared final frames even though the third has already seen the last real frame.

For each later window:

1. The two anchor predictions estimate an inter-window scale and shift. This aligns predictions with predictions, without ground truth.
2. Predictions for the eight shared time points are cross-faded with later-window weights 0, 1/7, …, 1.
3. Twenty-two new output slots are appended. Sequence lengths grow 32 → 54 → 76 → 98, then are trimmed to the 70 real frames.

Internal copies of the last frame fill model windows; they do not turn the course video into 100 genuine frames. The course input, evaluation, and exported video use only 70 real time points. A separate single-frame warmup is internally padded to 32 slots and is not in the table.

- Official window implementation: `third_party/Video-Depth-Anything/video_depth_anything/video_depth.py` (`infer_video_depth`).
- Official spatiotemporal head: `third_party/Video-Depth-Anything/video_depth_anything/dpt_temporal.py`.
- [Project adapter](../../src/p3_depth/models/video.py): `VideoDepthModel` pins the official version, loads weights, calls offline inference, and checks output length.
- [Video runner and resource record](../../scripts/part2_models/run_video.py) and [common video input](../../scripts/prepare_video.py).
- [Pinned window source](https://github.com/DepthAnything/Video-Depth-Anything/blob/4f5ae23172ba60fd7bc11ef671cca678842c7072/video_depth_anything/video_depth.py#L91-L162).
- [Official stitching function](https://github.com/DepthAnything/Video-Depth-Anything/blob/4f5ae23172ba60fd7bc11ef671cca678842c7072/utils/util.py#L16-L74) and [paper architecture](https://arxiv.org/html/2501.12375v4#S3.SS1).

## Commands

```powershell
python scripts/part2_models/run_nyuv2.py --model unidepth --help
python scripts/part2_models/evaluate_course_nyu.py --help
python scripts/part2_models/run_video.py --help
python scripts/prepare_video.py --help
python scripts/render_depth_video.py --help
```

`run_nyuv2.py` defaults to `unidepth` and automatically produces per-image PNGs and a gallery. `run_video.py` defaults to `vda_relative`, accepts only VDA models, uses the [shared inference code](../_video_inference.py), and exports a standalone VDA video. Default output is under `outputs/part2_models/`. The [part-by-part rerun guide](../../docs/rerun_by_part.md) gives argument details and order. For both video models, the actual encoder input is 364 × 644, output is 360 × 640, and precision is FP16; the input is not reduced to 364 × 364.

## Selected NYUv2 error figures

[`plot_nyuv2_cases.py`](plot_nyuv2_cases.py) builds RGB/GT/prediction/absolute-error figures from saved metric predictions. It checks sample provenance and records the course crop, clipping, and display range for each row. By default, figures go under `selected_figures/` in the NYU analysis directory. The script does not depend on report-building tools. See the [analysis workflow](../../docs/analysis_workflow.md) for full statistics and commands.
