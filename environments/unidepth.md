# UniDepthV2 ViT-S: single-sample reproduction

The recorded run was verified on Windows 11 with Python 3.13.5, CPU float32, eight threads, and batch size 1. It used the official code and full ViT-S weights; strict loading succeeded for 34,184,323 parameters. There was no training, ground-truth scale alignment, or substitute model. CPU PyTorch was `2.13.0+cpu` and torchvision was `0.28.0+cpu`. This page preserves the CPU single-sample record. The later 654-image CUDA evaluation on an RTX 4060 Laptop GPU is documented in the [CUDA environment](cuda.md) and [standard test results](../results/nyuv2_standard_test.md).

Full source and weight hashes are in [model_sources.yaml](model_sources.yaml). Actual package versions and input dimensions are in the [run metadata](../results/unidepth_week1_provenance.json). The local `.venv` had `include-system-site-packages=true`, reused existing NumPy and PyTorch packages, and added timm, einops, wandb, and safetensors in the project environment. A new fully isolated environment was not independently verified.

## Preparation

At the repository root, install project data dependencies and the packages needed for official inference in the model environment. Install matching PyTorch and torchvision builds first for the chosen CPU or CUDA setup. The recorded CPU installation used the official PyTorch CPU index; the remaining packages came from PyPI:

```sh
python -m pip install --index-url https://download.pytorch.org/whl/cpu torch==2.13.0 torchvision==0.28.0
python -m pip install -e ".[data,stereo,nyu]"
python -m pip install timm==1.0.22 einops==0.8.1 wandb==0.22.3 safetensors==0.6.2 huggingface-hub==1.29.0
git clone https://github.com/lpiccinelli-eth/UniDepth.git third_party/UniDepth
git -C third_party/UniDepth checkout 8d8cfe4c7ee15297099983607febf0d4f32eb3d6
```

Download these two public files at the pinned revision into `checkpoints/unidepth-v2-vits14/` if they are not already present:

- [config.json](https://huggingface.co/lpiccinelli/unidepth-v2-vits14/resolve/038c238f06c87b6c2f5b3749fd51fbf442b1f218/config.json)
- [model.safetensors](https://huggingface.co/lpiccinelli/unidepth-v2-vits14/resolve/038c238f06c87b6c2f5b3749fd51fbf442b1f218/model.safetensors), 136,777,580 bytes.

On Windows, a browser or `curl.exe -L --retry 5 -C - -o <destination> <pinned URL>` can avoid long-path issues in the Hugging Face cache. The entry point checks the weight SHA-256 and official-source SHA/clean status, and stops on a mismatch.

Prepare NYUv2 labeled data and its split according to the [data guide](../docs/nyuv2_data.md), then create the local data paths and manifest. The full MAT file is not passed to the model: it receives only the selected RGB image. Ground truth goes only to the separate evaluation function.

## Run and reevaluate

```sh
python scripts/part2_models/run_unidepth_sample.py --sample nyuv2_0003 --device cpu --resolution-level 0 --threads 8 --output-dir outputs/unidepth_week1
python scripts/evaluate_depth.py --dataset nyuv2 --sample nyuv2_0003 --prediction outputs/unidepth_week1/predictions/nyuv2_0003.npy --mask outputs/unidepth_week1/masks/nyuv2_0003.npy --prediction-type metric_depth --unit m --alignment none --output-dir outputs/unidepth_eval_again
```

Use a new output directory for each run. The script accepts only training-side samples from `manifests/nyuv2_dev.csv`. CPU inference stays in float32. `--device cuda` is available only when `torch.cuda.is_available()` is true in the current environment. The official CUDA path uses float16 autocast; its numerical behavior and memory must be checked separately rather than inferred from the CPU record.

At resolution level 0, the actual encoder input for this image is **434 × 574** after the official resize to multiples of 14; output is restored to **480 × 640**. The input is the complete RGB image with official ImageNet normalization. No ground-truth camera intrinsics are supplied; the model predicts them. The saved depth is the camera Z component of the official `depth` output, not `radius`. Ground truth and prediction are displayed on a fixed 0–10 m range and errors on a fixed 0–1 m range. Metrics are not clipped to those display maxima.

Outputs include `predictions/<sample>.npy`, `masks/<sample>.npy`, `predictions.csv`, `metadata.json`, resolved configuration, visualizations, and `evaluation/`. Inference timing includes official `infer` preprocessing, internal resize, device transfer, and forward computation. It excludes weight loading, disk I/O, and evaluation, and was measured once after one warmup.

Upstream code may warn that CUDA, xFormers, KNN, NystromAttention, or training patch operators are unavailable. This ViT-S CPU inference succeeded despite those warnings. Project single-image metrics use NumPy and do not invoke upstream point-cloud KNN evaluation or training losses. A traceback or nonzero exit code indicates a real failure; warnings alone do not. The entry point disables wandb logging and Hugging Face network downloads.

If Windows sandbox cleanup fails because of default TEMP permissions, point `TEMP` and `TMP` to an existing `outputs/test-temp` directory for the current PowerShell process before rerunning. System environment variables need not be changed.
