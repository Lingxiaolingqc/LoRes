# Data preparation and sample identities

All paths below are relative to the repository root. Use this default layout for the complete reproduction sequence; Part 3 also has paths in its experiment configurations. Datasets, pretrained weights and extracted arrays stay local.

## Middlebury

Download `MiddEval3-data-Q.zip` and `MiddEval3-GT0-Q.zip` from the [official page](https://vision.middlebury.edu/stereo/submit3/). Extract quarter-resolution input and left-view GT archives as follows:

```text
data/middlebury/
  MiddEval3-data-Q/MiddEval3/trainingQ/<scene>/im0.png, im1.png, calib.txt
  MiddEval3-GT0-Q/MiddEval3/trainingQ/<scene>/disp0GT.pfm, mask0nocc.png
```

[middlebury.csv](../manifests/middlebury.csv) identifies all 15 scenes. Adirondack and Pipes are the two parameter-development scenes; the remaining 13 are held out from parameter choice. This is a split within the public training set, not the hidden official benchmark test. Related lighting variants stay on the same side.

`scripts/inspect_middlebury.py` reads calibration and verifies sample contents. Use quarter-resolution calibration. OpenCV's fixed-point disparity is divided by 16; baseline in millimeters is divided by 1000 when converting to meters.

## NYUv2

Place [nyu_depth_v2_labeled.mat](https://horatio.cs.nyu.edu/mit/silberman/nyu_depth_v2/nyu_depth_v2_labeled.mat) and [splits.mat](https://github.com/ankurhanda/nyuv2-meta-data/raw/master/splits.mat) in `data/nyuv2/`.

| File | Recorded identity |
|---|---|
| Labeled MAT | 2,972,037,809 bytes; MD5 `520609c519fba3ba5ac58c8fefcc3530` |
| Split MAT | SHA256 `6e081404491a8bfba2f066beaa9713ef6046f9007aa5f799f2a350506a580cee` |

Run `scripts/prepare_nyuv2.py --output-dir outputs/nyuv2_preparation` in the configured environment. Use a new inspection directory. It extracts 1,449 RGB/depth pairs into `processed/rgb` and `processed/depth`, preserving all values and the official 795/654 split. Existing extracted files are checked against the source rather than overwritten on mismatch.

The HDF5 reader uses `images[i].transpose(2,1,0)` and `depths[i].T`. RGB is 480x640x3 uint8; filled GT depth is 480x640 float32 in meters. There is no millimeter conversion for these GT values. MATLAB indices are 1-based; configuration split indices are explicitly 0-based.

[nyuv2.csv](../manifests/nyuv2.csv) retains the official split. [nyuv2_dev.csv](../manifests/nyuv2_dev.csv) contains three train-side smoke samples (0003, 0005, 0010). These are not the 218-image validation set. [edge_association_split.json](../configs/edge_association_split.json) fixes the 577 fitting / 218 scene-disjoint validation split used for adaptation. Test was inspected earlier in the project; it is not a previously unseen blind test.

## Course video

Copy `assets/example_videos/davis_rollercoaster.mp4` from the pinned VDA checkout to `data/videos/raw/course_rollercoaster_70.mp4`. [videos.csv](../manifests/videos.csv) is the single current video registry. The source is 70 frames at 24 fps; cache preparation preserves their original timestamps and resizes the long edge to 640.

Run the preparation command in [reproduction](reproduction.md#part-1). DA and VDA consume the same cached frames. The complete source clip is used without inventing missing frames. No self-recorded video is needed.

## Saved outputs

Preserve floating-point depth/disparity arrays separately from display PNGs or videos. Each run records input identities, source/weight versions, units, masks, timestamps, preprocessing, runtime and output paths. Frame indices, timestamps and prediction counts must correspond. Relative values are not meters. [Evaluation](evaluation_protocol.md) defines scoring and display rules.
