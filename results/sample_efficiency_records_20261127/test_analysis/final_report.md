# Data quantity and convergence study: completed record

All 72 of 72 training stages and 145 of 145 test states were completed; each state was evaluated on all 654 official test images. The best checkpoint was selected on validation; the final checkpoint is the actual stopped state. All evaluation identities were frozen before test inference. The three seeds were 320112/320113/320114.

R = frozen UniDepth plus decoder F3; L = rank-8 encoder LoRA; J = jointly trained LoRA and F3; S = F3 trained after freezing the L-best checkpoint for the same data quantity and seed. B0 is the shared original UniDepth baseline.

## Test performance of validation-selected best checkpoints

Lower AbsRel, RMSE, and boundary-band AbsRel are better; higher delta1 and boundary F1 are better. F1 is an image-macro average, not a pooled-pixel F1. The ± values are sample standard deviations across the three seeds.

| Images | Method | AbsRel | RMSE m | delta1 | Boundary F1 | Boundary-band AbsRel |
|---:|:---:|---:|---:|---:|---:|---:|
| 0 | B0 | 0.110776 | 0.392817 | 0.894781 | 0.456852 | 0.180059 |
| 100 | R | 0.095082 ± 0.000404 | 0.384535 ± 0.003641 | 0.921504 ± 0.000941 | 0.465110 ± 0.001539 | 0.159079 ± 0.001515 |
| 100 | L | 0.089223 ± 0.002578 | 0.357130 ± 0.007686 | 0.926570 ± 0.007258 | 0.474150 ± 0.001410 | 0.149958 ± 0.001480 |
| 100 | J | 0.091789 ± 0.002626 | 0.364480 ± 0.008745 | 0.920589 ± 0.003183 | 0.469983 ± 0.004180 | 0.151034 ± 0.002188 |
| 100 | S | 0.089224 ± 0.002588 | 0.356808 ± 0.007511 | 0.926764 ± 0.007144 | 0.470643 ± 0.004953 | 0.149397 ± 0.001730 |
| 200 | R | 0.091712 ± 0.000744 | 0.365655 ± 0.002715 | 0.929036 ± 0.001486 | 0.467152 ± 0.002351 | 0.157370 ± 0.001329 |
| 200 | L | 0.087077 ± 0.001124 | 0.348951 ± 0.002152 | 0.933414 ± 0.002152 | 0.480916 ± 0.003897 | 0.153141 ± 0.002489 |
| 200 | J | 0.087484 ± 0.001852 | 0.348759 ± 0.004622 | 0.932781 ± 0.003364 | 0.459553 ± 0.012226 | 0.147759 ± 0.002123 |
| 200 | S | 0.086558 ± 0.000869 | 0.347745 ± 0.002125 | 0.933081 ± 0.002381 | 0.470594 ± 0.009603 | 0.147853 ± 0.002030 |
| 300 | R | 0.090551 ± 0.000158 | 0.365474 ± 0.000587 | 0.928954 ± 0.000344 | 0.460732 ± 0.004646 | 0.154707 ± 0.000922 |
| 300 | L | 0.086501 ± 0.001616 | 0.347986 ± 0.003595 | 0.933783 ± 0.001950 | 0.444398 ± 0.034465 | 0.149324 ± 0.000726 |
| 300 | J | 0.088907 ± 0.000987 | 0.352049 ± 0.002630 | 0.931640 ± 0.003646 | 0.475237 ± 0.009732 | 0.150500 ± 0.004056 |
| 300 | S | 0.086569 ± 0.001560 | 0.345522 ± 0.005660 | 0.935045 ± 0.003177 | 0.437135 ± 0.027004 | 0.146430 ± 0.002090 |
| 400 | R | 0.090052 ± 0.000210 | 0.363557 ± 0.003994 | 0.930657 ± 0.000988 | 0.459894 ± 0.000486 | 0.155015 ± 0.000429 |
| 400 | L | 0.085629 ± 0.000382 | 0.345881 ± 0.000540 | 0.937295 ± 0.001098 | 0.476782 ± 0.005792 | 0.155713 ± 0.001450 |
| 400 | J | 0.087153 ± 0.001336 | 0.347714 ± 0.002740 | 0.933340 ± 0.003159 | 0.466926 ± 0.004220 | 0.148687 ± 0.002231 |
| 400 | S | 0.084382 ± 0.000690 | 0.344824 ± 0.001321 | 0.937431 ± 0.000937 | 0.460289 ± 0.004722 | 0.146083 ± 0.001499 |
| 500 | R | 0.088832 ± 0.000564 | 0.359146 ± 0.001562 | 0.933303 ± 0.000478 | 0.458645 ± 0.007427 | 0.154754 ± 0.001668 |
| 500 | L | 0.085417 ± 0.000795 | 0.343852 ± 0.002484 | 0.934232 ± 0.003589 | 0.467077 ± 0.005317 | 0.152294 ± 0.003868 |
| 500 | J | 0.084859 ± 0.001080 | 0.341297 ± 0.002398 | 0.934534 ± 0.001609 | 0.454458 ± 0.024347 | 0.145189 ± 0.000643 |
| 500 | S | 0.084248 ± 0.001016 | 0.342443 ± 0.002358 | 0.934498 ± 0.003874 | 0.460972 ± 0.004326 | 0.146194 ± 0.001502 |
| 577 | R | 0.089205 ± 0.000563 | 0.360692 ± 0.003202 | 0.932661 ± 0.000654 | 0.462111 ± 0.004960 | 0.154791 ± 0.001431 |
| 577 | L | 0.085892 ± 0.001981 | 0.343105 ± 0.005289 | 0.932976 ± 0.000728 | 0.459861 ± 0.001372 | 0.151713 ± 0.005265 |
| 577 | J | 0.083948 ± 0.000751 | 0.340826 ± 0.001082 | 0.935434 ± 0.002152 | 0.462641 ± 0.018770 | 0.147475 ± 0.004844 |
| 577 | S | 0.085603 ± 0.002276 | 0.342149 ± 0.005838 | 0.933640 ± 0.001272 | 0.454137 ± 0.003884 | 0.149333 ± 0.007345 |

## Best points, stopping, and stability

Step counts are mean attempted updates across three seeds. For S, best and stop steps refer only to its added Residual stage. Total time includes its complete LoRA parent process and recorded failed attempts. Stable-final scores summarize only qualifying seeds; an empty set is marked "not reached." Its potentially better score must not be compared directly with the three-seed mean.

| Images | Method | Best steps | Stop steps | Stable seeds | Stable onset (qualifying seeds only) | Final AbsRel | Stable-final AbsRel | Full-route minutes |
|---:|:---:|---:|---:|:---:|---:|---:|---:|---:|
| 100 | R | 1633 | 2467 | 0/3 | not reached | 0.096889 | — | 10.46 |
| 100 | L | 2133 | 2967 | 1/3 | 1700 | 0.089721 | 0.086754 | 24.84 |
| 100 | J | 1667 | 2433 | 1/3 | 2100 | 0.090973 | 0.089114 | 21.94 |
| 100 | S | 200 | 1000 | 3/3 | 0 | 0.089138 | 0.089138 | 33.09 |
| 200 | R | 3133 | 4100 | 0/3 | not reached | 0.092472 | — | 17.70 |
| 200 | L | 933 | 1933 | 0/3 | not reached | 0.087941 | — | 16.33 |
| 200 | J | 1167 | 2167 | 0/3 | not reached | 0.087985 | — | 19.84 |
| 200 | S | 1033 | 1300 | 3/3 | 0 | 0.086451 | 0.086451 | 25.20 |
| 300 | R | 4733 | 5133 | 3/3 | 4433 | 0.090603 | 0.090603 | 51.22 |
| 300 | L | 1300 | 2267 | 0/3 | not reached | 0.087099 | — | 33.40 |
| 300 | J | 1100 | 1967 | 0/3 | not reached | 0.089463 | — | 20.28 |
| 300 | S | 867 | 1500 | 3/3 | 33 | 0.086186 | 0.086186 | 43.24 |
| 400 | R | 4767 | 5267 | 2/3 | 4550 | 0.089987 | 0.090078 | 59.53 |
| 400 | L | 333 | 1333 | 0/3 | not reached | 0.086907 | — | 14.52 |
| 400 | J | 1367 | 2367 | 0/3 | not reached | 0.114774 | — | 26.61 |
| 400 | S | 2100 | 2800 | 3/3 | 233 | 0.084309 | 0.084309 | 34.91 |
| 500 | R | 5000 | 5433 | 3/3 | 4733 | 0.088774 | 0.088774 | 63.45 |
| 500 | L | 1033 | 2033 | 0/3 | not reached | 0.086375 | — | 19.15 |
| 500 | J | 2100 | 2967 | 1/3 | 900 | 0.085589 | 0.084741 | 29.67 |
| 500 | S | 1500 | 2100 | 3/3 | 0 | 0.084115 | 0.084115 | 32.28 |
| 577 | R | 4567 | 5067 | 1/3 | 4400 | 0.088998 | 0.089012 | 54.73 |
| 577 | L | 1600 | 2600 | 0/3 | not reached | 0.086353 | — | 22.41 |
| 577 | J | 1533 | 2533 | 1/3 | 2500 | 0.085500 | 0.086386 | 26.32 |
| 577 | S | 600 | 1033 | 3/3 | 0 | 0.085432 | 0.085432 | 29.36 |

Per-seed first and three-consecutive-confirmation steps for fixed targets, plus S step counts including its parent process, are in `final_review.json` (`groups.targets`) and `analysis/per_seed.csv`. All 72 stages stopped by patience; only 31 met the stable criterion. A stopped checkpoint must not automatically be called converged.

## Incremental effect of the added Residual stage

All differences below are S-best minus the corresponding L-best, isolating the added stage. Negative AbsRel means improvement; negative F1 means deterioration. Intervals are paired-scene bootstrap 95% intervals conditional on the three seeds.

| Images | ΔAbsRel | 95% interval | ΔBoundary F1 | ΔBoundary-band AbsRel |
|---:|---:|:---|---:|---:|
| 100 | +0.000001 | [-0.000052, +0.000056] | -0.003508 | -0.000561 |
| 200 | -0.000519 | [-0.000723, -0.000321] | -0.010322 | -0.005288 |
| 300 | +0.000068 | [-0.000377, +0.000529] | -0.007263 | -0.002894 |
| 400 | -0.001247 | [-0.001731, -0.000746] | -0.016493 | -0.009630 |
| 500 | -0.001168 | [-0.001687, -0.000663] | -0.006105 | -0.006100 |
| 577 | -0.000289 | [-0.000392, -0.000190] | -0.005724 | -0.002380 |

## Incremental data quantity

All entries use validation-selected best checkpoints and subtract the smaller data quantity from the larger one. The zero-image row uses one shared B0 evaluation, not three independent training seeds.

| Method | Sample change | ΔAbsRel | 95% interval | ΔBoundary F1 |
|:---:|:---:|---:|:---|---:|
| R | 0→100 | -0.015693 | [-0.019803, -0.011719] | +0.008258 |
| L | 0→100 | -0.021553 | [-0.025965, -0.017305] | +0.017298 |
| J | 0→100 | -0.018987 | [-0.023417, -0.014779] | +0.013131 |
| S | 0→100 | -0.021552 | [-0.025945, -0.017306] | +0.013791 |
| R | 100→200 | -0.003371 | [-0.004639, -0.002234] | +0.002042 |
| L | 100→200 | -0.002146 | [-0.004034, -0.000294] | +0.006765 |
| J | 100→200 | -0.004305 | [-0.006717, -0.002256] | -0.010430 |
| S | 100→200 | -0.002666 | [-0.004502, -0.000874] | -0.000049 |
| R | 200→300 | -0.001161 | [-0.001674, -0.000667] | -0.006420 |
| L | 200→300 | -0.000576 | [-0.002023, +0.000875] | -0.036518 |
| J | 200→300 | +0.001423 | [-0.000031, +0.002982] | +0.015684 |
| S | 200→300 | +0.000010 | [-0.001462, +0.001549] | -0.033459 |
| R | 300→400 | -0.000499 | [-0.000961, -0.000010] | -0.000837 |
| L | 300→400 | -0.000872 | [-0.002373, +0.000569] | +0.032384 |
| J | 300→400 | -0.001753 | [-0.003230, -0.000248] | -0.008311 |
| S | 300→400 | -0.002187 | [-0.003678, -0.000759] | +0.023154 |
| R | 400→500 | -0.001219 | [-0.001661, -0.000783] | -0.001249 |
| L | 400→500 | -0.000212 | [-0.001422, +0.000990] | -0.009705 |
| J | 400→500 | -0.002294 | [-0.003718, -0.000916] | -0.012468 |
| S | 400→500 | -0.000134 | [-0.001346, +0.001094] | +0.000683 |
| R | 500→577 | +0.000372 | [-0.000045, +0.000863] | +0.003466 |
| L | 500→577 | +0.000476 | [-0.000490, +0.001369] | -0.007216 |
| J | 500→577 | -0.000911 | [-0.001980, +0.000147] | +0.008183 |
| S | 500→577 | +0.001355 | [+0.000339, +0.002311] | -0.006835 |

## Interpretation and scope

1. All 72 stages across six data quantities, R/L/J/S, and three seeds were completed; B0 was evaluated once. Best checkpoints were selected by validation AbsRel, while final checkpoints are the actual stopped states. They cannot be swapped according to test scores.
2. The mean AbsRel, delta1, and boundary-band AbsRel of all 24 best-checkpoint groups improve on B0. Boundary F1 does not improve in every group; lower boundary-band error does not imply sharper contours.
3. LoRA shows clear gains with little data. J100 is worse overall than L100; evidence for an overall error difference at J200 is insufficient; J300/J400 have higher AbsRel than L. J500 has a slightly lower mean AbsRel but its interval crosses zero. J577 has AbsRel 0.001944736 below L, with a paired-scene interval excluding zero.
4. J577 has the lowest mean test best-checkpoint AbsRel in this study. Yet all five paired validation intervals for J577 versus L577 cross zero; the test result alone cannot be used for selection or a claim of stable, general superiority.
5. The added Residual in S must be compared with its actual frozen L-best parent. S200/400/500/577 reduce AbsRel, while evidence for S100/300 is insufficient. Mean boundary F1 for S-best is lower than its parent at all six data quantities. S100114 and S577114 select step 0 and are identical to their parents.
6. More data does not guarantee monotonic test improvement. S100→200 and S300→400 reduce mean AbsRel; S200→300 is nearly flat, and evidence for a change from S400→500 is insufficient. Mean AbsRel and boundary F1 worsen from S500→577; the AbsRel reversal comes mainly from the third seed.
7. All 72 stages stopped by patience before the 6000-step cap, but only 31 met the predefined stable criterion. Early stopping, the minimum point, and stable convergence are different concepts. S at stable step 0 inherits its parent's full training cost.
8. Visible deterioration is retained: J400114 final has much worse AbsRel/F1, and endpoints including L300114 and J577112 lose boundaries. Some images still have low dense-depth error despite visibly degraded contours; these diagnostics alone do not establish the cause.
9. Review of the fixed sample images shows preserved overall layout and usually lower dense error in indoor and dining-table examples. All reviewed configurations are worse than B0 on kitchen image 0770, and thin chair legs remain missing. Fixed samples are not equivalent to manual review of all 654 images.
10. Data quantity, training route, endpoint, and evaluation objective involve tradeoffs. This study stopped after the predefined comparison; it did not add an architecture search, an all-795 refit, or new test-driven tuning.

## Records and limitations

Formal training attempts totaled 29.99 hours after removing duplicated parent-process time. Two training file-access failures and one test file-access failure were recovered; their incident records and added costs remain available.

- The 577 fitting and 218 validation images are scene-disjoint. The 100-image subset covers 100 scenes; by 200 images, all 187 fitting scenes are represented. Moving from 100 to 200 changes both scene coverage and image count.
- The same nested subsets are used for all three seeds. Seeds change training randomness, not sample identities. No validation gradients or statistical updates were used for training or early stopping.
- The scene bootstrap uses 215 test scenes and 2000 resamples, conditional on the three training seeds; seed SD is reported separately. No multiple-comparison correction was made, so a small interval excluding zero should not be presented as a universal conclusion.
- The official 654-image test set had been viewed earlier in the project and is not a newly unseen blind test. All 145 identities in this study were frozen before test inference; no parameters or weights were changed in response to test results.
- Training times are observed runs, not isolated benchmarks, and depend on system state. R excludes shared feature-cache precomputation. S includes the complete L process, but reused parent processes are not counted twice in the study total.
- The total peak GPU memory of a staged route inherits the LoRA stage peak; single-image inference peak does not represent training needs. Unrecorded peaks for two failed training attempts remain unknown.
- Per-image records for all 654 images and all 145 identities were checked against the frozen identities; 435 saved raw predictions were independently recomputed. Complete raw arrays for every test prediction were not retained, and no independent recomputation of all 94,830 raw predictions is claimed.
- Best/final boundary metrics were computed only at those two endpoints. No continuous boundary curve was recorded across training, so the precise iteration at which boundary quality began to worsen is unknown.

Entry points: `final_review.json`, `completion_audit.json`, `visual_review.json`, and `numeric_review_{count}_{rlj,stage}.json`. Large weights, fixed-sample images, and caches remain in local `outputs/part3_improvement/sample_efficiency_20261127`; compact JSON/CSV records are synchronized to GitHub.
