# Environment and pretrained models

The recorded Windows experiments used Python 3.13.5, PyTorch 2.10.0+cu128, torchvision 0.25.0+cu128 and an RTX 4060 Laptop GPU (8,188 MiB physical memory). [cuda_environment.json](cuda_environment.json) records the measured environment; it is not a guarantee for another device.

The supported reproduction commands target Windows and an NVIDIA CUDA GPU. The training queues use Windows memory APIs; Linux/macOS execution is not validated. Install Python 3.13 before following the recorded environment.

From the repository root in PowerShell:

```powershell
py -3.13 -m venv .venv-cuda
$py = ".\.venv-cuda\Scripts\python.exe"
& $py -m pip install torch==2.10.0 torchvision==0.25.0 --index-url https://download.pytorch.org/whl/cu128
& $py -m pip install -r environments/cuda-dependencies.txt --index-url https://pypi.org/simple
& $py -m pip install -e ".[data,stereo,nyu,video]"
& $py -c "import torch; print(torch.__version__, torch.cuda.is_available(), torch.cuda.get_device_name(0))"
```

The final command should report CUDA availability and the actual device. The package declares Python 3.10+, but the measured model environment above used 3.13. Model inference was run without xFormers or upstream training-only custom operators. Stereo uses CPU OpenCV.

| Use | Model | Output |
|---|---|---|
| Part 1 video | Depth Anything V2 Small | Relative, inverse-depth-like |
| Part 2 images and Part 3 | UniDepthV2 ViT-S | Camera-axis Z in meters |
| Part 2 video | Video Depth Anything Small, offline/streaming | Relative depth |

[model_sources.yaml](model_sources.yaml) records official revisions and checkpoint sources. [model_assets.json](model_assets.json) supplies the download and hash checks used by model commands. Historical optional metric DA/VDA entries remain identified separately; they are not the reported relative-video comparison.

Follow [reproduction](../docs/reproduction.md#environment-and-data) to clone the pinned source, download weights and prepare inputs. Preserve upstream licenses. The installation manifest and measured environment are distinct: `cuda-dependencies.txt` is used by pip, while `cuda_environment.json` records the original machine and installed versions.

For reported timing, keep the original model variant, FP16 setting and input size. NYUv2 output is 480x640; video input-size 364 produces a 364x644 model grid and the course cache is 360x640. Do not run training alongside timing measurements.
