# Residual Study: Reading, Reproduction, and Records

This study trained a small depth-correction network on outputs from frozen official UniDepthV2 Small. The base model was not updated; LoRA is outside this study. See the [study design](residual_research_plan.md) and [recorded status](../results/residual_study_status.md).

## Reading order

The [stage summary](../results/residual_stage_summary_20261118.md) and [repository-accessible run records](../results/residual_records_20261118/README.md) are preserved. The latter includes training curves, per-image metrics, and source identities. Large weights and prediction arrays remain local.

1. [Report section](../results/residual_report_section.md) and [final test analysis](../results/residual_final_test.md): research question, model, design, three-seed results, and successful and failed cases. Formal training and testing were completed.
2. [Single-factor screening](../results/residual_study_screening.md): input, architecture, output, loss, and historical combinations, including failed and unchanged results.
3. [Three-seed confirmation](../results/residual_seed_confirmation.md) and [combination/ablation controls](../results/residual_combinations.md): whether gains are stable and whether combining components helps.
4. [Data-size and learning-curve study](../results/residual_data_size.md), [resolution study](../results/residual_resolution.md), and [runtime](../results/residual_runtime.md): gains, overfitting, and cost.
5. [Boundary-metric interpretation](../results/residual_boundary_interpretation.md): lower boundary-band error does not mean that contours were reconstructed.

## Split and final protocol

The official NYUv2 training set of 795 images was divided into 577 fitting and 218 validation images from disjoint scenes. Development optimized on the 577 fitting images and selected designs on the 218 validation images. The official 654-image test set was not used for design selection in this study, but it had been viewed earlier in the project and therefore cannot be called a previously untouched blind test.

R0 and the internal-feature CNN were fixed as the final methods, each with seeds 320112, 320113, and 320114 at a 240×320 correction resolution. Full-795 refits used fixed lengths of 2 epochs for R0 and 76 epochs for the internal-feature CNN, derived from the median best development epoch over the three seeds. The learning rate retained an 80-epoch cosine schedule. Final evaluations use the last iterate only; test results did not select an epoch or seed. Representative images use seed 320112. The three-seed mean is a mean over separately trained models, not a prediction ensemble.

## Code entry points

- Official base model and wrapper: `third_party/UniDepth/` and `src/p3_depth/models/runtime.py`.
- Project Residual model, data, training, and evaluation: `src/p3_depth/residual/`.
- Run and analysis entry points: `scripts/part3_improvement/*residual*.py`.
- Frozen designs: `configs/residual_study.json`, `residual_confirmation.json`, `residual_combinations.json`, `residual_followup_selection.json`, and `residual_final_proposal.json`.
- Combination, data-size, and resolution jobs: `configs/residual_jobs/`. Each job records its split, seed, budget, and checkpoint-selection rule.

Use the repository's configured CUDA Python. The commands below show the original development → freeze → refit → test order. The training entry point can validate and reuse complete runs with `--resume`. Skip `bases` when it is already complete; it intentionally refuses to overwrite results. Do not delete records to bypass configuration or source-identity checks. The recorded results are complete, so reading or reanalyzing them does not require retraining.

```powershell
$py = ".\.venv-cuda\Scripts\python.exe"
$study = "outputs/part3_improvement/residual_study_20261118"
& $py -X utf8 scripts/part3_improvement/prepare_residual_cache.py
& $py -X utf8 scripts/part3_improvement/run_residual_study.py --action bases
& $py -X utf8 scripts/part3_improvement/run_residual_study.py --action edges
& $py -X utf8 scripts/part3_improvement/run_residual_study.py --action screen --resume
& $py -X utf8 scripts/part3_improvement/run_residual_study.py --action confirm --resume
```

Run the recorded combination, data-size, and resolution jobs with `run_residual_jobs.py --jobs <corresponding JSON paths...> --resume`. Analyze the respective stages with `analyze_residual_followups.py --section combination`, `data_size`, or `resolution`. Results from unequal training budgets are not controlled comparisons.

For a first freeze after completing the development evidence, use:

```powershell
& $py -X utf8 scripts/part3_improvement/run_residual_final.py --action freeze --proposal configs/residual_final_proposal.json
```

Skip that command if the freeze already exists; overwriting it is intentionally rejected. Read the six actual jobs in the frozen selection file for refitting:

```powershell
$freeze = Get-Content -LiteralPath "$study/frozen_selection.json" -Raw | ConvertFrom-Json
$jobs = @($freeze.refits | ForEach-Object { "$study/jobs/$($_.run_id).json" })
& $py -X utf8 scripts/part3_improvement/run_residual_jobs.py --jobs $jobs --resume
if ($LASTEXITCODE -ne 0) { throw "Final refit failed" }
& $py -X utf8 scripts/part3_improvement/prepare_residual_cache.py --split test
if ($LASTEXITCODE -ne 0) { throw "Test cache failed" }
& $py -X utf8 scripts/part3_improvement/run_residual_final.py --action evaluate
if ($LASTEXITCODE -ne 0) { throw "Test evaluation failed" }
& $py -X utf8 scripts/part3_improvement/analyze_residual_followups.py --section test
& $py -X utf8 scripts/part3_improvement/render_refiner_cases.py
```

The freeze checks the numerical source in the current worktree, development evidence, split, and actual jobs. Use a separate study directory and explicit new configuration for a different version or experiment; do not overwrite original evidence. Code, fixed configurations, and compact analyses are in Git. Data, official weights, trained weights, and full generated outputs remain local. Sharing a reproduction also requires the corresponding data/weights or a rerun from the documented process.

## Records retained for each training run

The output root is `outputs/part3_improvement/residual_study_20261118/`.

| Location | Contents |
|---|---|
| `runs/<run_name>/` | Single-factor and seed-confirmation results |
| `followups/<run_name>/` | Combinations, data sizes, resolutions, and full-development refits |
| `config.json`, `provenance.json`, `source_at_run/` | Actual settings, source snapshot, version, and data identity |
| `history.json`, `logs/` | Complete training curves and console records |
| `best.pt`, `final.pt` | Selected and last-iterate weights; early screening retained selected weights |
| `validation/`, `visualizations/` | Per-image development tables, aggregate metrics, and fixed cases |
| `final_test/<method>/` | Final per-image prediction arrays, metrics, and fixed previews |
| `analysis/<stage>/` | Comparison tables, scene-bootstrap intervals, figures, and interpretation |
| `runs.jsonl`, `cleanup.jsonl` | Successful/failed runs and cleanup records before and after deletion |

For acceptance, first verify the directory and data split, then inspect numbers, images, and recorded limitations. Passing small engineering smoke and correctness checks does not prove a formal accuracy gain. Redundant resume checkpoints and rebuildable input caches can be removed after dependent work completes; retain original data, official weights, necessary trained weights, and the sole evidence for each result.