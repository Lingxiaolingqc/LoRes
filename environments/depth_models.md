# Official model entrypoints

Configure [CUDA](cuda.md), [pinned sources](model_sources.yaml) and [checkpoint assets](model_assets.json), then follow [course-order reproduction](../docs/reproduction.md).

| Course use | Model | Output |
|---|---|---|
| Part 1 frame-wise | Depth Anything V2 Small relative | arbitrary inverse-depth-like structure |
| Part 2 single image | UniDepthV2 ViT-S | camera-axis Z in meters |
| Part 2 video | Video Depth Anything Small relative | temporally processed relative structure |
| Part 2 optional control | same VDA, streaming API | online relative output |

The shared ImageModel and VideoDepthModel wrappers live in src/p3_depth/models. Official networks/weights are obtained locally, never reimplemented under an original-method claim. UniDepth infers camera information from RGB; evaluation GT is not an inference input.

The runtime retains optional metric DA/VDA interfaces for research compatibility. They are not part of the current reported video route. Arbitrary relative values must not be relabeled as meters. The generic diagnostic evaluator can explicitly fit relative scale with GT, but such aligned scores are not the course metric baseline.

Use the same timestamped video cache for DA/VDA. Current video input is the pinned official rollercoaster clip, all 70 real frames at 24 fps. Input-size 364 yields the recorded 364x644 grid; output is 360x640. Full-clip fixed color spans preserve changes over time. [Video protocol](../docs/relative_video.md).

DA/VDA/NYU entrypoints save raw arrays and generate media directly. The NYU course scorer uses fixed crop/range and prediction clipping. Source revisions, precision, dimensions, timing scope and hashes are stored with each run. GPU throughput excludes decoding and rendering unless explicitly stated.
