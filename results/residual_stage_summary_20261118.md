# Residual stage findings: 2026-11-18

The study completed 51 formal training runs and a final evaluation on all 654 test images. This document records completed experiments; it does not introduce new combinations or experiments with features from multiple decoder stages.

The best-supported method is a **small CNN using RGB, predicted depth, and frozen UniDepth internal features**. In the current implementation, `depth_features` is the decoder's initial latent representation, projected from 256 to 16 channels before use. It is not a concatenation of all decoder stages. The foundation model remains frozen.

Lower AbsRel and higher boundary F1 are better. Development used a fixed split of 577 fitting images and 218 validation images from disjoint scenes. The final method was refitted on all 795 development images and evaluated on 654 test images. Prior exposure to the test set has been disclosed. Paired intervals from single-seed screening are exploratory and were not adjusted for multiple comparisons.

## Single-factor screening and historical baselines

Each factor group starts from the common R0 reference. All results below use seed 320112; the winning changes were not successively stacked.

| Configuration | Change | AbsRel | Boundary F1 | Finding |
|---|---|---:|---:|---|
| R0 | Common reference: RGB + predicted depth | 0.113218 | 0.460724 | Basic CNN; no evidence that it outperforms simple scale calibration |
| base_scale | Scale-calibrated baseline | 0.112182 | 0.454552 | Slightly lower AbsRel without clear evidence; lower F1 |
| base_flip | Flip-ensemble baseline | 0.113525 | 0.431670 | No accuracy gain; lower F1 |
| base_flip_scale | Flip ensemble + scale baseline | 0.112373 | 0.425180 | No clear additional accuracy gain; lower F1 |
| depth_only | Remove RGB | 0.111006 | 0.461499 | Accuracy improvement trend; interval crosses zero |
| flip | Add flipped prediction | 0.113197 | 0.460625 | Essentially unchanged |
| confidence | Add confidence | 0.113200 | 0.462357 | No clear AbsRel change; small single-seed F1 gain |
| coordinates | Add coordinates | 0.113157 | 0.461649 | No clear AbsRel change; small single-seed F1 gain |
| frozen_features | Add frozen internal features | 0.100650 | 0.462552 | Strongest accuracy candidate; F1 gain unclear |
| rgb_sobel | Add RGB Sobel | 0.113214 | 0.461567 | Overall error essentially unchanged; very small single-seed F1 gain |
| rgb_canny | Add RGB Canny | 0.113190 | 0.460895 | No clear gain |
| depth_sobel | Add predicted-depth Sobel | 0.113127 | 0.463784 | Overall error essentially unchanged; single-seed F1 gain |
| depth_canny | Add predicted-depth Canny | 0.113177 | 0.460971 | No clear gain |
| flip_disagreement | Add flip disagreement | 0.113176 | 0.460684 | Essentially unchanged |
| joint_edges | RGB + predicted-depth Sobel | 0.113184 | 0.465260 | Higher F1; no clear improvement in overall depth error |
| mlp | Per-pixel MLP | 0.113407 | 0.460488 | No gain |
| unet | Small U-Net | 0.110817 | 0.463323 | Accuracy improvement trend; small F1 gain |
| log_output | Multiplicative output | 0.112747 | 0.453308 | Unclear accuracy gain; lower F1 |
| bounded_log_output | Bounded multiplicative output | 0.111149 | 0.453584 | Accuracy improvement trend; lower F1 |
| gradient_loss | Add gradient loss | 0.113218 | 0.460737 | Almost unchanged |
| boundary_loss | Weight boundary loss | 0.113185 | 0.460776 | Overall metrics almost unchanged |
| legacy_bundle | Historical multi-factor combination | 0.107814 | 0.425977 | Better accuracy at a cost to boundaries and runtime; not a single-factor comparison |

Validation AbsRel for the basic baselines B0/B1/B2/B3 was 0.120846/0.112617/0.121375/0.112904, respectively. B1 applies a global scale fitted only on the fitting split. B2 uses a fixed 25% flip ensemble; B3 combines both. The simple B1 method already accounts for part of the improvement over B0.

## Three seeds and combinations

| Method | Mean validation AbsRel ± SD | Boundary F1 | Finding |
|---|---:|---:|---|
| R0 | 0.113272 ± 0.000143 | 0.460822 | Reference |
| Internal-feature CNN | 0.099848 ± 0.000875 | 0.462688 | Clear accuracy gain; additional F1 gain unclear |
| Small U-Net | 0.110363 ± 0.000401 | 0.463782 | AbsRel difference interval crosses zero; small F1 gain supported |
| Historical combination | 0.107104 ± 0.000621 | 0.423720 | Accuracy gain accompanied by a marked boundary decline and higher cost |
| C1: internal features + small U-Net | 0.099889 ± 0.000796 | 0.461370 | Did not surpass the internal-feature CNN |

C1's AbsRel difference relative to the internal-feature CNN was +0.000041, with a scene-bootstrap interval of [-0.003525,+0.003563]. There is no clear combination gain. This result does not imply that all network architectures perform equally.

For seed 320112, C1 with full inputs, zeroed internal features, and no RGB yielded AbsRel 0.099144/0.109718/0.098915 and F1 0.461957/0.464441/0.460682, respectively. Real features helped numerical depth correction; removing RGB failed the prespecified condition of no F1 decline. Zeroing matches the parameter count, but not necessarily the effective capacity. The same zero-feature or no-RGB control has not been completed for the best CNN.

## Data volume, resolution, and cost

| Number of labeled images; 2,000 updates each | B1 AbsRel | R0 AbsRel | Internal-feature CNN AbsRel |
|---:|---:|---:|---:|
| 58 | 0.113809 | 0.115481 | 0.109264 |
| 145 | 0.112730 | 0.116284 | 0.108468 |
| 289 | 0.112756 | 0.114445 | 0.104614 |
| 577 | 0.112617 | 0.113489 | 0.103307 |

With a fixed computation budget, internal features still show an accuracy advantage; the interval for 58 images crosses zero. At smaller data sizes, validation performance began to deteriorate sooner while training error continued to decrease. This is one seed and one scene ordering, not a general law of data efficiency.

Increasing correction resolution from 240×320 to 480×640 changed internal-feature CNN AbsRel from 0.100650 to 0.100712 and F1 from 0.462552 to 0.463258. Both difference intervals cross zero. Peak allocated training GPU memory increased from approximately 436 to 1580 MiB. The study retained 240×320.

Full single-image inference on the local machine took 24.758 ms for B0, 28.899 ms for R0, 30.287 ms for the internal-feature CNN, 32.706 ms for C1, and 67.739 ms for the historical combination. These times include the foundation model and correction, but exclude disk I/O and visualization.

## Final evaluation after freezing the method

| Method | AbsRel | RMSE m | delta1 | Boundary F1 |
|---|---:|---:|---:|---:|
| B0 | 0.110776 | 0.392817 | 0.894781 | 0.456852 |
| B1 | 0.102179 | 0.393628 | 0.896240 | 0.456898 |
| B2 | 0.110101 | 0.390022 | 0.896409 | 0.423111 |
| B3 | 0.101503 | 0.391522 | 0.897630 | 0.423129 |
| R0, mean metrics across three seeds | 0.101263 | 0.388395 | 0.900296 | 0.468205 |
| Internal-feature CNN, mean metrics across three seeds | 0.090448 | 0.362062 | 0.932393 | 0.469133 |

The internal-feature CNN reduced AbsRel by 18.35% relative to B0. Paired intervals also support its accuracy advantage over B1, B3, and R0. Compared with R0, boundary-region AbsRel improved, while an additional F1 gain remains unclear. Compared with B0, 433 images improved and 221 worsened. Visual inspection indicated mostly corrections to regional depth values; recovery of missing fine contours has not been demonstrated.

Final R0 training was fixed at 2 epochs, and final internal-feature CNN training at 76 epochs, under rules derived during development. Their final training costs differ; the preceding data-volume experiment supplies the equal-computation evidence. The three-seed metric means are not a prediction ensemble.

## Records

[Training curves, configurations, per-image metrics, and validation snapshots](residual_records_20261118/README.md) · [Report](residual_report_section.md) · [Final cases and intervals](residual_final_test.md). Weights, per-pixel arrays, source snapshots, and media remain in their original local directories. The previously removed 12.17 GiB consisted only of reconstructible input cache; the cleanup record was retained.
