# Sample-Size and Training-Convergence Study (2026-11-27)

This document records the research design frozen on 2026-11-27: compare fixed Residual, LoRA, and combined training routes across labeled-data amounts, including best performance, training stability and speed, stopping-point performance, and incremental gain. Development experiments preceded a frozen NYUv2 evaluation on all 654 official test images. Original experiment and freeze records remain unchanged. The [final analysis](../results/sample_efficiency_records_20261127/test_analysis/final_report.md) records the completed outcomes.

## Methods and data

- R: freeze original UniDepthV2 Small and train the selected decoder F3. It uses real initial, middle, and late decoder features projected to 6/5/5 channels, concatenated once with RGB and `log(depth)/2`, then passed through the existing CNN to produce an additive residual.
- L: LoRA `L_E_r8_lr3e4` on attention `qkv/proj` in encoder blocks 9–12, with rank=alpha=8 and dropout=0.
- J: jointly train that LoRA and F3 from official base weights and a zero-initialized correction. Update only LoRA and F3 while retaining gradients through live depth and all three feature stages.
- S: an additional staged control. Load and freeze the best L weights for the same data size and seed, then train a new F3. Its total cost includes L's actual full training and selection process.
- B0: original UniDepth with zero training images, evaluated once as a shared baseline. It is not presented as three independent seeds.

The 577 fitting and 218 validation images reuse `configs/edge_association_split.json` and come from 187 and 62 disjoint scenes. Test data do not enter training, early stopping, or parameter selection. Seeds are 320112, 320113, and 320114.

Training subset sizes are 100/200/300/400/500/577 images. All membership lists were frozen before formal experiments and are strictly nested. The 100-image subset draws from 100 specific scenes, covers all 22 categories, and considers category proportions. The 200-image subset covers all 187 fitting scenes. Subsequent additions draw from scenes with images still available. Scenes and within-scene images were ordered with fixed seed 320118, without selecting by model error or ground truth. Training seeds do not change subset membership. The 100→200 step changes scene coverage as well as sample count; interpretations must state this.

## Execution order

1. Freeze the image lists and independent entry points. Complete unit checks, gradient/zero-correction/frozen-parameter checks, checks that validation does not update state, and checkpoint-resume checks.
2. Run the B0 development baseline.
3. At 100 images: three seeds each of R → L → J.
4. At 200 images: the same.
5. At 400 images: the same. These first three sizes total 27 primary training stages.
6. At 300 images: the same.
7. At 500 images: the same. These five sizes total 45 primary training stages.
8. Add S controls at 100 and 400 images, three seeds each. Reuse completed L stages and train six new F3 stages.
9. Add 577-image R/L/J, nine stages. Record disk space, memory, and expected additional storage first.
10. Fill in S at 200 → 300 → 500 → 577 images, three seeds per size, adding 12 F3 stages.
11. Summarize development evidence; freeze every best/final checkpoint identity and the test-evaluation list; then evaluate all 654 test images together. Do not change the design after viewing test results. No full-795 refit is part of this study.

The frozen scope included all 72 nonzero-data training stages (six sizes × R/L/J/S × three seeds); shared B0 is not a training stage. Later stages had lower scheduling priority but were not omitted simply because they took longer. Resource failures were investigated and recorded rather than silently bypassed.

## Training rules

Each stage allows at most 6,000 attempted updates with effective batch 8. Evaluate all 218 validation images every 100 attempts, including step 0. Use AdamW, learning rate 3e-4, weight decay .001, a 6,000-step cosine schedule down to 1e-5, gradient clipping at 1, AbsRel loss, and no augmentation. Reuse the `finite_rays_v2` finite-ray gradients for training; official forward inference remains unchanged. R/L/J/S use AMP initial scale 128, fixed by shared engineering checks. Record successful updates and AMP-skipped updates separately. Verify the complete effective batch before formal training; if gradient accumulation is needed, fix and record it during engineering checks rather than changing it silently during training.

Early stopping requires at least 1,000 attempts and monitors validation AbsRel. Reset patience only after the reference value decreases by at least 0.2% relative to the last meaningful improvement. Stop after 10 consecutive evaluations (1,000 iterations) without a meaningful improvement. Save raw best whenever validation AbsRel strictly decreases, regardless of the 0.2% patience threshold. Save final weights separately as `final.pt`; do not overwrite them with best. Early stopping does not change the 6,000-step cosine horizon.

Different sizes and seeds initialize independently from the official model; small-data runs do not start from trained 577-image weights. Joint J and standalone R use the same F3 initialization at a matched seed. S starts from its corresponding L prediction rather than B0.

Engineering checks found that PyTorch's `upsample_bilinear2d_aa_backward_out_cuda` has no deterministic implementation, so strict deterministic checking fails. Keep the official antialiased forward/backward algorithm. Resume parameters must match bit-for-bit; after one subsequent update, weights may differ within the prespecified atol=1e-7 and rtol=1e-4, with the measured maximum recorded. This tolerance was set before formal training, not chosen on validation. Do not describe a resumed full run as bit-for-bit reproducible.

## Convergence, performance, and cost

- **best:** lowest observed validation AbsRel; record its step.
- **final:** the model at actual stopping; record why it stopped (`patience`, `max_steps`, or `failure`).
- **stable:** every validation point in at least the last 500 iterations stays within 1.01× the run's best AbsRel. Otherwise, do not claim stable convergence. The stability step is the earliest evaluation point from which this condition remains true through the endpoint.
- **target:** first occurrence of three consecutive evaluation points with AbsRel≤0.10 or ≤0.09; record "not reached" otherwise.
- Retain full training and validation curves, best→final change, effective epochs, image visits, successful/attempted updates, AMP skips, pure training/validation/cache/total time, parameter count, and peak GPU memory.
- Save per-image AbsRel, RMSE, δ1, boundary F1, and boundary-band AbsRel for every best/final model on full validation. Report three-seed means/standard deviations, count of stable seeds, paired differences, and scene-bootstrap intervals; distinguish seed variability from scene uncertainty.
- Fixed visual cases use NYUv2 IDs 5/598/1440/226/246/80 under the same color scale. Qualitative claims require actual image inspection; difficult-case selection rules are published.
- S cost includes the full L stage, S stage, and additional feature extraction, not merely updates before the best checkpoint. Equal iteration counts do not imply equal FLOPs or runtime.

## Implementation, recovery, and deliverables

New code is under `src/p3_depth/sample_efficiency/`, entry points under `scripts/part3_improvement/`, configuration in `configs/sample_efficiency_20261127.json`, and outputs under `outputs/part3_improvement/sample_efficiency_20261127`. Freeze numerical training code, membership lists, and model/data hashes before formal training. Record later engineering fixes without overwriting prior failures.

Each training item runs in its own process and all items run serially. At every evaluation point, save complete optimizer/scheduler/scaler/RNG/sampling-position state. Check configuration and source identity when resuming. Before launch, inspect available committed system memory and actual training child processes to avoid duplicate workers. Preserve state when resources are insufficient or a run fails; do not silently reduce batch size or skip a failed item. Do not close unrelated user programs or change the system page file.

Retain full configurations, source snapshots, best/final weights, histories, per-image metrics, failures, and recovery records. Before cleaning any data cache, check dependencies and recorded hashes. Never delete original data, official weights, or old experiments. Model weights and large caches remain local; experiment code and compact records are in the repository.

The final records show that all 72 training stages and shared B0, development analysis, image review, and full frozen test evaluation were completed. Data-size performance, convergence and stopping speeds, combination gains, and limitations are in the [final analysis](../results/sample_efficiency_records_20261127/test_analysis/final_report.md). Starting a background queue, passing a smoke check, or generating images alone was not treated as completion.