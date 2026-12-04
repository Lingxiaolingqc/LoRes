# Residual and LoRA design experiments

These experiments support the design-selection section of the report. They use 577 fitting images and 218 scene-disjoint validation images from the fixed [split](../configs/edge_association_split.json). The bounded candidates and numerical settings are in [configs/design](../configs/design). Design choices use validation AbsRel and the declared tie rule; boundary scores, cost and failures are reported alongside it.

## Experiment families

| Study | Question and retained settings | Evidence |
|---|---|---|
| Initial Residual | R0 RGB/depth additive CNN; separate input, architecture, output and loss controls, plus selected combinations | [Initial controls](../results/part3/design/initial/README.md) |
| Additional inputs | Observed depth cues and real internal features; conditional combinations and controls | [Input study](../results/part3/design/inputs/README.md) |
| Decoder feature fusion | S0, F2/F3 concatenation, P2/P3 progressive, G2/G3 gated and zero-middle controls | [Fusion and LoRA](../results/part3/design/fusion_lora/README.md) |
| LoRA search | Encoder/decoder targets, ranks 4/8, learning rates 1e-4/3e-4; leading candidates confirmed over three seeds | [LoRA summary](../results/part3/design/fusion_lora/analysis/lora/summary.csv) |
| StyleSketch SS1 | One official-inspired candidate: paired true features, conditioned attention, learned upsampling, double convolution, BatchNorm, LeakyReLU and final CBAM | [SS1](../results/part3/design/stylesketch/README.md) |
| Encoder controls | ES0, EF2, EF3, ESS1, EP2, EP3, three seeds each | [Encoder study](../results/part3/design/encoder/README.md) |

The historical selection schedule is batch 8, AdamW, lr=3e-4, 80-epoch cosine horizon and the configured early-stop/evaluation rules. Loss controls and LoRA learning-rate variants use their explicit candidate settings. These epoch-budget results are not equal-compute comparisons with the later 6000-step sample-efficiency experiment.

RGB/depth Sobel and Canny association diagnostics motivate input controls, not a claim that every RGB edge is a depth boundary. GT provides supervision and evaluation, never an inference feature.

SS1 borrows from [StyleSketch](https://github.com/kwanyun/StyleSketch/tree/0214b46d51a7cd6e50674b4e4461adb3f720aedc). The sketch output/loss is replaced with the shared depth residual predictor; added features and fusion are evaluated as a complete candidate. This is neither an original module nor a full reproduction of the sketch task.

The selected Residual is F3: decoder init/mid/late features projected to 6/5/5 channels, resized to 240x320 and concatenated with RGB/log-depth before the additive CNN. The selected LoRA targets qkv/proj in the last four encoder blocks with rank=alpha=8. Encoder S0/ES0 comparisons also change feature-layer depth and cannot isolate decoder conditioning alone.

## Reproduction order

The final study can be reproduced directly using [reproduction](reproduction.md#part-3--final-study-from-a-fresh-checkout); it does not require rerunning every selection experiment. For historical scores, complete logs and recorded source snapshots use the [archive](history.md). A fresh rerun creates a new source identity; never reuse an old freeze after changing code.

To rerun the design sequence in a fresh checkout after environment/data preparation:

```powershell
$py = ".\.venv-cuda\Scripts\python.exe"
& $py -X utf8 scripts/part3_improvement/prepare_residual_cache.py
& $py -X utf8 scripts/part3_improvement/run_residual_study.py --action bases
& $py -X utf8 scripts/part3_improvement/run_residual_study.py --action edges
& $py -X utf8 scripts/part3_improvement/run_residual_study.py --action screen --resume
& $py -X utf8 scripts/part3_improvement/run_residual_study.py --action confirm --resume
& $py -X utf8 scripts/part3_improvement/analyze_residual_study.py
& $py -X utf8 scripts/part3_improvement/prepare_input_study.py
& $py -X utf8 scripts/part3_improvement/run_input_study.py --resume
& $py -X utf8 scripts/part3_improvement/analyze_input_study.py
& $py -X utf8 scripts/part3_improvement/run_adaptation_selection.py
& $py -X utf8 scripts/part3_improvement/run_stylesketch_residual.py prepare
& $py -X utf8 scripts/part3_improvement/run_stylesketch_residual.py preflight
& $py -X utf8 scripts/part3_improvement/run_stylesketch_residual.py train --resume
& $py -X utf8 scripts/part3_improvement/analyze_stylesketch_residual.py
& $py -X utf8 scripts/part3_improvement/run_encoder_residual.py prepare
& $py -X utf8 scripts/part3_improvement/run_encoder_residual.py preflight
& $py -X utf8 scripts/part3_improvement/run_encoder_residual.py queue --resume
& $py -X utf8 scripts/part3_improvement/analyze_encoder_residual.py
```

Run commands sequentially and stop on failure. Initial combination jobs remain in `configs/design/jobs/`; pass their paths to `run_residual_jobs.py --jobs ... --resume`. Input-study confirmation/conditional jobs follow the stored candidate and selection records. The complete historical command sequence is retained in the archive rather than replacing decisions with a newly chosen search.

`run_stylesketch_low_memory.py` is retained for the actual SS1 disk-backed recovery path. It requires an existing design freeze and saved training state; it is not a generic fresh-run command. Its parity checks and source identity remain enforced. Analysis/rendering scripts write to local experiment outputs; optional record exports also stay under `outputs/`.
