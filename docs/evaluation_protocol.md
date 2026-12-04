# Evaluation and display protocol

## NYUv2 metric depth

Use all 654 official test images, RGB-only inference, 480x640 predictions and crop `[45:471, 41:601]`. Evaluate pixels with GT in [0.001, 10] meters and clip predictions to that range. Average per-image AbsRel, RMSE and delta1 equally. Do not fit scale or shift using test GT. `scripts/part2_models/evaluate_course_nyu.py` computes this course score from saved predictions.

AbsRel is mean `abs(prediction-GT)/GT`; RMSE is the square root of mean squared metric error; delta1 is the fraction with `max(prediction/GT, GT/prediction) < 1.25`. Report units and invalid predictions. Earlier generic seven-metric/aligned diagnostics are preserved in the historical archive; they are not the course score.

## Boundaries

The project boundary diagnostic erodes the valid GT region by one pixel, marks four-neighbour log-depth jumps strictly above ln(1.1), and uses a 2-pixel Euclidean matching tolerance. Predicted edges require a complete valid 3x3 neighbourhood. Pooled precision/recall/F1 and image-macro F1 are different aggregations and are labeled separately. GT-to-prediction distances are capped at 10 pixels; absent predicted edges retain the full penalty.

Boundary-band AbsRel measures depth error within 2 pixels of GT edges. It does not measure the same property as boundary F1: improving values near an edge does not prove recovery of a discontinuity. Parameters were fixed during development.

## Stereo

Use quarter-resolution `calib.txt`: `Z_m = focal_px * baseline_mm / (disparity_px + doffs) / 1000`. Left-right checking rejects inconsistent matches. Report disparity MAE on valid predictions and valid fraction against the fixed finite-positive GT domain. Conditional depth errors must be accompanied by coverage.

Block sizes 5, 3 and 7 were compared only on Adirondack/Pipes. The choice minimized mean all-GT Bad>1 px counting invalid predictions as bad; ties favor proximity to 5, then the smaller value. [stereo_sgbm_selected.yaml](../configs/stereo_sgbm_selected.yaml) stores the selected size 3 and a 1-pixel LR threshold. `run_stereo_suite.py --phase tune` reproduces this search; `--phase all` uses the fixed configuration. `audit_course_stereo.py` exports course MAE/valid-fraction tables. `analyze_stereo_lr.py` compares saved pre/post-check disparities without rerunning the matcher.

All-GT and nonoccluded-GT regions are separately labeled. The descriptive 15-scene result includes the two development scenes; 13-scene evaluation means held out from tuning within trainingQ.

## Video and efficiency

Compare DA/VDA on exactly the same 70 frames. Use the same palette and one fixed normalization per method over the full clip; never normalize each frame independently. Relative colors do not share a metric scale. Discuss flicker, edges and motion artifacts; no video GT is available to establish depth accuracy.

Report model variant, input grid, output size, device, precision, inference time and peak GPU memory. Offline/streaming comparison includes first-return latency and subsequent processing; whole-clip FPS alone is insufficient. Decoding, rendering and I/O are excluded only when explicitly labeled. Short-clip measurements do not establish long-video quality.

## Adaptation

Use the common fitting/validation split, nested IDs and three seeds. Select checkpoints by validation, then compare unchanged and adapted models under the same test masks and metrics. Keep best and stopping endpoints separate. [Final training protocol](sample_efficiency_plan_20261127.md) defines patience, stability and paired statistics; [correction diagnostics](residual_correction_diagnostics.md) explain post-hoc residual effects.
