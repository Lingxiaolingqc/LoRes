# Middlebury Quarter Resolution data preparation and checks

Date: 2026-10-20. A01 data task by A / Qinchuan XIAO.

## Recorded outcome

Left/right images, calibration, left GT disparity, and masks loaded successfully for all 15 `trainingQ` scenes. Their dimensions agreed, and finite PFM locations matched the masks. The [sample manifest](../manifests/middlebury.csv) and [GT check table](../results/tables/middlebury_data_check.csv) were generated. Ten regression tests passed, as did saving and reloading the derived arrays for one sample.

This records the initial data-reading validation, not model results. The split was later fixed as two dev scenes, Adirondack and Pipes, and the other 13 evaluation scenes. Related variants (Motorcycle/MotorcycleE, Piano/PianoL, and Playtable/PlaytableP) remain on the same side; see the [stereo suite](stereo_suite.md). NYUv2 preparation was subsequently completed; see the [NYUv2 data guide](nyuv2_data.md).

## Extraction layout

Get `MiddEval3-data-Q.zip` and `MiddEval3-GT0-Q.zip` from the [official download page](https://vision.middlebury.edu/stereo/submit3/). The recorded layout retained two extracted directories:

```text
data/middlebury/
  MiddEval3-data-Q/MiddEval3/trainingQ/<scene>/
    im0.png
    im1.png
    calib.txt
  MiddEval3-GT0-Q/MiddEval3/trainingQ/<scene>/
    disp0GT.pfm
    mask0nocc.png
```

The two archives may also be combined into one `MiddEval3/trainingQ/<scene>/` tree as described by Middlebury. The reader pairs files by scene name under `data_roots.middlebury` without requiring the existing data to be moved. Duplicate scene copies or missing files cause an error. Select only `trainingQ`; do not mix `testQ`, `trainingF`, or `trainingH` into the manifest.

Set `data_roots.middlebury: data/middlebury` in `configs/paths.local.yaml`. Relative paths are relative to the repository root, and manifest paths are relative to this data root. A teammate with a different extraction layout can rebuild a local manifest, but the shared repository should use one directory structure before committing to avoid meaningless path differences.

## Reproduction commands

```sh
python -m pip install -e ".[data]"
python scripts/inspect_middlebury.py --sample Adirondack --save-arrays
python scripts/inspect_middlebury.py --all --write-manifest
python -m unittest discover -s tests -v
```

`--data-root` overrides the configured path; `--no-preview` skips plotting. By default, a new output directory with a UTC timestamp is created. An explicit `--output-dir` must name a directory that does not yet exist to prevent overwriting results. `--write-manifest` must be paired with `--all`; the manifest is written only after every sample passes, retaining existing split and notes fields.

## Key data conventions

- RGB is read as `uint8 H×W×3` in RGB channel order.
- `disp0GT.pfm` is read as `float32 H×W` pixel disparity. A negative header field means little-endian data, and row order must be flipped vertically. Keep the original floating-point values as in the official SDK; do not multiply by the absolute header value. The field was `-0.003922` in all 15 files in this batch.
- In `mask0nocc.png`, `0` means unknown, `128` occluded, and `255` nonoccluded. `nonoccluded = (mask == 255)`; `mask > 0` must not stand in for the nonoccluded region.
- Save and summarize the GT-valid region, including occluded pixels with known GT, separately from the nonoccluded region. The reader checks whether finite disparity locations agree with nonzero mask locations.
- `baseline` is in millimeters. Use calibration for the Q resolution to calculate `Z_m = f_px * baseline_mm / (1000 * (d_px + doffs_px))`. Do not additionally scale the Q calibration.
- Nonfinite disparity or a nonpositive denominator gives invalid depth, stored as NaN. A valid zero disparity can still give finite depth when `doffs > 0`.

PFM handling was checked against `ReadFilePFM` in [SDK 1.6](https://vision.middlebury.edu/stereo/submit3/zip/MiddEval3-SDK-1.6.zip) at `code/imageLib/ImageIO.cpp`. Mask encoding was checked against `code/computemask.cpp` and `code/evaldisp.cpp`. See the [official calibration notes](https://vision.middlebury.edu/stereo/data/scenes2014/) for units and formulas. The SDK was used only as a reading reference; it was neither run nor copied into this project's source.

Reference SDK ZIP SHA256: `f9ee9eec52826d00c55ff2805e8751efcb25efc22cbf9c76d79c941f7f370095`.

## 2026-10-20 check record

The local environment used Python 3.13.5, NumPy 2.1.3, Pillow 11.0.0, PyYAML 6.0.2, and Matplotlib 3.9.2. This verified data processing only; it does not imply that official models support that Python version.

Command: `python scripts/inspect_middlebury.py --all --write-manifest --output-dir outputs/middlebury_check_20261020`.

- All 15 scenes passed. The GT-valid fraction ranged from 89.69% to 99.82% and was recorded separately from the nonoccluded fraction.
- Adirondack: 718×496, GT-valid 99.66%, nonoccluded 91.29%, derived GT Z depth approximately 1.573-2.916 m.
- Outputs included `summary.csv`, `metadata.json`, a preview per scene, and `contact_sheet.png`. The Adirondack preview and all-scene contact sheet were inspected; RGB and GT orientations agreed.
- Metadata stored input-file SHA256, code-file SHA256, environment, and check scope. The working tree contained uncommitted changes during this run, so the parent commit alone cannot reproduce it; use the final merged reader revision.
- A separate single-sample run used `--sample Adirondack --save-arrays --no-preview --output-dir outputs/middlebury_sample_20261020`. Depth was float32, mask bool, and shape 496×718; the nonoccluded mask was a subset of valid GT.

The previews are static GT-data diagnostics with scene-dependent color scales and units; they are not the fixed-scale video comparison used later. Raw data, derived arrays, and previews remain in an ignored local directory; Git stores only code, manifests, and compact statistics.

Later use: this reader supported the full 15-pair StereoSGBM baseline. Raw predictions and metrics were recalculated; see the [result record](../results/stereo_week1.md).
