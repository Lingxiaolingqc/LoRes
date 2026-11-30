# Code and evidence by course part

## Part 1

`run_stereo_baseline.py` and `run_stereo_suite.py` call OpenCV StereoSGBM. Our code reads calibration, performs the explicit LR check, converts disparity to Z, computes errors/coverage and renders figures. SGBM itself is OpenCV's implementation. `run_framewise.py` calls official DA V2 Small independently per frame. [Results](results/part1/README.md).

## Part 2

`run_nyuv2.py` calls official UniDepthV2 Small. Our code handles inputs, saved predictions and fixed course evaluation. `run_video.py` calls official VDA offline inference; `run_vda_mode.py` compares official offline and streaming using identical frames and repeat timing. [Results](results/part2/README.md).

Official wrappers: `src/p3_depth/models/`. Source/checkpoint identities: [model_sources.yaml](environments/model_sources.yaml), [model_assets.json](environments/model_assets.json).

## Part 3

`src/p3_depth/sample_efficiency/` implements the final study:

- R: frozen UniDepth; real decoder init/mid/late features, concatenation and a small Residual CNN.
- L: rank-8 LoRA on attention qkv/proj in the last four encoder blocks; original weights frozen.
- J: jointly optimize the selected Residual and LoRA, retaining feature/depth gradients.
- S: freeze the corresponding L best checkpoint, then train a new Residual.

Supporting design controls remain in `residual/`, `residual_inputs/`, `adaptation_study/`, `stylesketch_residual/` and `encoder_residual/`. These select R and L; they are not extra final routes. Feature-fusion filenames refer to intermediate UniDepth features.

[Evidence](results/part3/README.md) · [Final study specification](docs/sample_efficiency_plan_20261127.md).

## Application and source structure

[Metric-depth-aware background blur](scripts/application/README.md) uses original/adapted depth on three predeclared NYU samples.

`scripts/` provides commands; `src/p3_depth/` performs the actual computation. For example, `run_nyuv2.py` imports `models/runtime.py` and `evaluation/course.py`. Removing src would break reproduction. [Source map](src/README.md).

SGBM, DINOv2, DA, VDA, UniDepth, LoRA and StyleSketch-inspired modules are attributed to their original authors. Code and analyses were prepared with Codex assistance; course members remain responsible for checking and presenting the work.
