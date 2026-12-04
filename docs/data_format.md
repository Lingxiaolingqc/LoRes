# Data and Prediction Format v0.1

This document retains the data and prediction format agreed during the first week. The current full run sequence is in the [reproduction guide](reproduction.md), and completed experiments are in the [results index](../results/README.md).

## Data manifests

CSV files in `manifests/` use UTF-8 and `/` path separators. Paths are relative to the corresponding `data_roots` entry in `paths.local.yaml`. Do not commit machine-specific absolute paths.

- `middlebury.csv`: each row identifies a left/right image pair, left ground-truth disparity, and calibration. During data preparation, `split` may be `unassigned`; set it to `dev` or `evaluation` before formal tuning. `mask0nocc.png` is assumed to be in the same directory as `disp0GT.pfm`; the two archives may be extracted separately. A summary over all 15 pairs is not entirely independent testing. See the [Middlebury data guide](middlebury_data.md).
- `nyuv2.csv`: RGB and ground truth correspond one-to-one. Record the source and version of the standard split file. Preserve the official split semantics and select development images only from the permitted training side.
- `videos.csv`: one clip per row. `split` is `dev` or `test`. Related clips from one scene share a `scene_group`, and the entire group belongs to only one split.
- `frames.example.csv`: header for the per-frame index produced after frame extraction. Store the actual index with the corresponding local data.

`sample_id` and `clip_id` are unique within their respective manifests. Video uses real decoded frame indices starting at 0; retained frames keep their original indices. `timestamp_s` is measured in seconds from the beginning of the clip. For variable-frame-rate video, use actual timestamps rather than substituting frame/fps. Dimension fields use `height,width` order.

## Raw predictions

- Save one two-dimensional `float32` `.npy` array of shape `H × W` for each image or frame.
- `prediction_type` is `metric_depth`, `relative_depth`, or `inverse_depth_like`. Convert `metric_depth` to camera-axis Z depth in meters (`m`).
- For relative representations, set `unit` to `arbitrary` and record numerical direction and transformations. Do not call them meters or mix them directly with metric depth.
- Store invalid pixels as `NaN` and save a same-size Boolean prediction-validity mask. Measure the invalid-prediction fraction. The evaluation protocol determines its penalty or reporting; do not shrink the evaluation region to the predicted-valid region.
- Save the adapter output and predictions without ground-truth alignment. If aligned predictions are generated, put them in a separate directory with their parameters and source; do not overwrite raw predictions.
- Save output dimensions and resize/crop transformations. Evaluation-time resampling follows the common protocol.
- Display images and videos do not replace raw arrays. Use and record a fixed display range for a clip and its comparison group, and label relative and metric display units separately.

## Directory for each run

```text
outputs/<run_id>/
  config_resolved.yaml
  metadata.json
  predictions.csv
  predictions/<sample_id>.npy
  masks/<sample_id>.npy
  metrics.json
  visualizations/
  run.log
```

Video predictions may be grouped as `predictions/<clip_id>/frame_000000.npy`. Each `predictions.csv` row represents one actual output and contains `sample_id,clip_id,frame_index,timestamp_s,prediction_path,mask_path`. File paths are relative to the run directory.

Each `run_id` is unique; a date, method, split, and sequence number are recommended. A rerun creates a new directory. Keep the worktree clean for a formal run. The [metadata example](../configs/metadata.example.json) uses `null` for fields to fill in; the example is not a valid experiment record.

For UniDepthV2 single-image runs, the resolved configuration is `config_resolved.json` and metrics are in `evaluation/metrics.json`. Other prediction paths follow the convention above. `scripts/evaluate_depth.py` independently recomputes metrics from saved arrays.

Record the code SHA, data-manifest version/hash, checkpoint source/hash, official-code SHA, Python/dependency environment, device, input/output dimensions, prediction representation/unit/direction, ground-truth alignment, valid-pixel rule, run mode, timing scope, and reproduction command. Video frame counts, timestamps, and indices must agree.

## Handoff

A first A/B handoff needs only the raw array, mask, metadata, index, and command for one image or short clip. The other member checks shapes, frame correspondence, units, and finite values before evaluating it.