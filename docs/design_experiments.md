# Residual and LoRA design experiments

For the reported comparisons and selection rationale, read the [design-selection appendix](../report/final/appendix.pdf). The tables distinguish initial one-seed screens from three-seed confirmation and keep validation design scores separate from the final test study.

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

The final study can be reproduced directly using [reproduction](reproduction.md#part-3--final-study-from-a-fresh-checkout); it does not require rerunning every selection experiment. The linked result directories contain the published tables and compressed numerical records. Use a second fresh checkout for the sequence below, separate from the final sample-efficiency workflow. New runs retain their own source identities.

To rerun the design sequence in a fresh checkout after environment/data preparation:

```powershell
$py = ".\.venv-cuda\Scripts\python.exe"
& $py -X utf8 scripts/part3_improvement/prepare_residual_cache.py
& $py -X utf8 scripts/part3_improvement/run_residual_study.py --action bases
& $py -X utf8 scripts/part3_improvement/run_residual_study.py --action edges
& $py -X utf8 scripts/part3_improvement/run_residual_study.py --action screen --resume
& $py -X utf8 scripts/part3_improvement/run_residual_study.py --action confirm --resume
& $py -X utf8 scripts/part3_improvement/analyze_residual_study.py
$jobs = @(Get-ChildItem -LiteralPath configs/design/jobs -Filter *.json | ForEach-Object { $_.FullName })
& $py -X utf8 scripts/part3_improvement/run_residual_jobs.py --jobs @jobs --resume
& $py -X utf8 scripts/part3_improvement/analyze_residual_followups.py --section combination
& $py -X utf8 scripts/part3_improvement/prepare_input_study.py
& $py -X utf8 scripts/part3_improvement/run_input_study.py --resume
& $py -X utf8 scripts/part3_improvement/analyze_input_study.py --section screen
& $py -X utf8 scripts/part3_improvement/run_input_study.py --names I2_depth_edge I3_joint_edges --seeds 320113 320114 --phase confirm --resume
& $py -X utf8 scripts/part3_improvement/analyze_input_study.py --section development
& $py -X utf8 scripts/part3_improvement/run_adaptation_selection.py
& $py -X utf8 scripts/part3_improvement/run_stylesketch_residual.py prepare
& $py -X utf8 scripts/part3_improvement/run_stylesketch_residual.py preflight
& $py -X utf8 scripts/part3_improvement/run_stylesketch_residual.py disk-inputs
& $py -X utf8 scripts/part3_improvement/run_stylesketch_residual.py train --resume
& $py -X utf8 scripts/part3_improvement/analyze_stylesketch_residual.py
& $py -X utf8 scripts/part3_improvement/run_encoder_residual.py prepare
& $py -X utf8 scripts/part3_improvement/run_encoder_residual.py preflight
& $py -X utf8 scripts/part3_improvement/run_encoder_residual.py queue --resume
& $py -X utf8 scripts/part3_improvement/analyze_encoder_residual.py
```

Run commands sequentially and stop on failure. The five combination jobs and the two input-confirmation candidates above reproduce the published candidate set; they do not initiate a new search if rerun scores differ. Decoder/LoRA selection uses its declared validation rule. Negative and inconclusive results remain part of the comparison.

SS1 `prepare` downloads `conv.py` and `stylesketch.py` from the pinned official commit, verifies their Git blob hashes, and writes the provenance consumed by its parity check. `source` runs just that download step. `disk-inputs` generates the read-only arrays required by the later encoder controls; it does not train or require a failed run. SS1 compares shared features against the decoder-feature cache generated earlier in this same checkout.

`run_stylesketch_low_memory.py` is retained for the actual SS1 disk-backed recovery path. It requires an existing design freeze and saved training state; it is not a generic fresh-run command. Its parity checks and source identity remain enforced. Analysis/rendering scripts write to local experiment outputs; optional record exports also stay under `outputs/`.
