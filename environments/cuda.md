# Verified CUDA environment

On 2026-10-28, the recorded Windows environment used Python 3.13.5, an RTX 4060 Laptop GPU with 8,188 MiB of physical memory, and driver 580.88. A separate `.venv-cuda` completed 654-image NYUv2 evaluations for each of three single-image models and 24-frame offline VDA inference. Package versions are in the [environment snapshot](cuda_environment.json). The historical CPU environment remained separate.

## Installation

At the repository root, use Python 3.13. Install a compatible GPU PyTorch build first, then the pinned dependencies and project package:

```powershell
python -m venv .venv-cuda
$py = '.\.venv-cuda\Scripts\python.exe'
& $py -m pip install torch==2.10.0 torchvision==0.25.0 --index-url https://download.pytorch.org/whl/cu128
& $py -m pip install -r environments/cuda-dependencies.txt --index-url https://pypi.org/simple
& $py -m pip install -e .
& $py -c "import torch; print(torch.__version__, torch.cuda.is_available(), torch.cuda.get_device_name())"
```

The final command should display `2.10.0+cu128`, `True`, and the local GPU name. If a global pip configuration selects an unavailable mirror, set `$env:PIP_CONFIG_FILE='nul'` in the current PowerShell session and retry; there is no need to edit global settings. If the Windows default temporary directory causes a permission error, point `TEMP` and `TMP` to an existing `outputs/test-temp` directory for the current process.

Prepare model source and weights using the [model setup guide](depth_models.md). Inference uses `--device cuda --precision fp16` while preserving each model's preprocessing and full-resolution output. xFormers and upstream training-only operators were not installed; the documented inference path was verified without them.

## GPU-memory preflight

The following is a resource preflight on the same 24-frame example with VDA Small **metric**, FP16, and the official 32-frame offline window:

| Short side / actual H × W | PyTorch peak allocated | PyTorch peak reserved | Whole-clip throughput |
| --- | --- | --- | --- |
| 280 / 280 × 504 | 1.09 GiB | 1.30 GiB | 20.22 fps |
| 364 / 364 × 644 | 2.31 GiB | 3.09 GiB | 9.06 fps |
| 518 / 518 × 924 | 7.81 GiB | 11.58 GiB | 0.92 fps |

This preflight is not a final performance table for a self-recorded video. Allocated memory is the peak held by tensors; reserved memory is held by the allocator. Neither is total GPU use including the desktop, driver, and other processes. At short side 518, reserved memory exceeded physical VRAM and throughput dropped sharply. The video entry point therefore defaults to short side 364. This was an engineering choice based on memory and input size, not formal test accuracy; the original preflight did not establish performance on the final clip.

The actual NYUv2 encoder input was 434 × 574. Peak allocated memory for the three single-image models was approximately 0.27–0.39 GiB. Full timing and memory results are in the [standard test record](../results/nyuv2_standard_test.md). These measurements do not determine memory requirements at arbitrary resolutions or batch sizes.
