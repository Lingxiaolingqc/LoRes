# NYUv2 labeled data

Use the labeled subset specified for Spring 2027; there is no need to download the 428 GB raw video collection. The original data are described on the [official NYU page](https://cs.nyu.edu/~fergus/datasets/nyu_depth_v2.html). Data and processed arrays remain local; Git stores only manifests, code, and necessary check records.

## Files and standard split

Place these two files under `data_roots.nyuv2` in `configs/paths.local.yaml` (default `data/nyuv2`):

- [nyu_depth_v2_labeled.mat](https://horatio.cs.nyu.edu/mit/silberman/nyu_depth_v2/nyu_depth_v2_labeled.mat): 2,972,037,809 bytes. The published copy's MD5 is `520609c519fba3ba5ac58c8fefcc3530`; verify after the download completes, and do not claim that a partial file is complete.
- [splits.mat](https://github.com/ankurhanda/nyuv2-meta-data/raw/master/splits.mat): SHA256 for the file used here is `6e081404491a8bfba2f066beaa9713ef6046f9007aa5f799f2a350506a580cee`. Reading it verified 795 train and 654 test indices. They are 1-based, nonoverlapping, and cover all 1449 IDs.

`manifests/nyuv2.csv` retains all 1449 original IDs and the standard split. `manifests/nyuv2_dev.csv` selects the first three distinct scenes by index on the train side: 0003 / office_0003, 0005 / office_0004, and 0010 / office_0006. These were not attractive images selected from test, and train was not relabeled as test.

## Reading and extraction

```sh
python -m pip install -e ".[data,stereo,nyu]"
python scripts/prepare_nyuv2.py --output-dir outputs/nyuv2_check_NEW
```

The command reads the full MAT, extracts every RGB image and unquantized float32 GT, and saves check figures for the three dev samples, masks, all-sample statistics, and source hashes. Existing processed files are accepted only when every value matches the decoded MAT data; a mismatch raises an error instead of overwriting them. The check output directory must be new.

In HDF5, `images=(1449,3,640,480)` is transposed to HWC after indexing one image; `depths=(1449,640,480)` is transposed to HW after indexing. The output is RGB 480×640×3 uint8 and GT 480×640 float32. Use the filled `depths` field, originally in meters. There is no rotation, mirroring, division by 1000, or PNG depth quantization.

The fixed mask intersects `[45:471,41:601]` with finite GT satisfying **0.001≤GT≤10 m**. Each of the three dev samples has 238,560 valid evaluation pixels. See the [evaluation protocol](evaluation_protocol.md) for metrics, crop provenance, and the boundary of the course reference implementation.

## Scope of recorded verification

Actual HTTP ranges from the official MAT were used to read and verify the three dev samples, original data structure, and all scene names. The three RGB/GT pairs were saved under `processed/`; dimensions, orientation, units, and train membership passed checks, and sample 0003 was connected to UniDepthV2. The range read reused `NYUv2Labeled.load`; these were not generated or substitute data.

The full MAT was later downloaded and verified by size and MD5. Its SHA256 was `2d724b0c0ab358aa1ce5df855e5bd14a2279ab7202efe22f32a30d612dcb86aa`. All 1449 pairs were read, checked, and extracted from the complete source file, and every path in the manifest existed. The three previously cached samples matched the full-file decoded arrays value for value; their RGB/GT hashes did not change. Model trial inputs were thereby traced to the complete source file.

Full statistics are local at `outputs/nyuv2_check_week1_20261021/summary.csv`; code and data provenance are in the [verification metadata](../results/nyuv2_week1_provenance.json). The image orientation, RGB/GT correspondence, and fixed mask for the three samples were inspected. At the time of this Week 1 record, full model testing had not yet started.

![NYUv2 development data check](../results/figures/nyuv2_week1_samples.png)
