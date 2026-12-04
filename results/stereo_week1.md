# Week 1 StereoSGBM: results for 15 pairs

The fixed configuration is `configs/stereo_sgbm_selected.yaml`: block size 3, P1=72, P2=288, and a 1 px left-right consistency threshold. Block sizes 5, 3, and 7 were compared only on the two development scenes, Adirondack and Pipes; the other 13 scenes were not used for parameter selection. See the [tuning table](tables/stereo_tuning_week1.csv), [per-scene table](tables/stereo_week1_per_scene.csv), [summary table](tables/stereo_week1_summary.csv), and [run provenance](stereo_week1_provenance.json).

| Scope / GT region           | Scenes | Pixel-weighted coverage | Bad>1 px (invalid penalized) | Scene-macro RMSE (valid predictions only) |
| --------------------------- | -----: | ----------------------: | ---------------------------: | ----------------------------------------: |
| evaluation / all-GT         |     13 |                  61.26% |                       46.38% |                                  0.1201 m |
| evaluation / nonoccluded-GT |     13 |                  67.14% |                       39.87% |                                  0.1016 m |
| All scenes / all-GT         |     15 |                  62.65% |                       44.73% |                                  0.1498 m |

The 15-pair summary includes the development scenes and is descriptive only. The evaluation subset also comes from labeled trainingQ data, not the official hidden Middlebury test. Low conditional RMSE does not imply whole-image accuracy: 38.74% of evaluation GT pixels still have no valid prediction. The GT region is fixed; holes were not filled, and the model mask did not shrink the denominator.

## Three identifiable failure cases

Gray in the figures means invalid or unavailable. Mask percentages in the figure titles use the **whole image** as their denominator; coverage in the table below and metric tables uses the **fixed GT region**. Depth is displayed on a fixed 0–4 m scale and error on a fixed 0–0.2 m scale. Values above those display limits saturate in color; raw arrays and metrics are not clipped by the visualization.

| Scene                  | All-GT coverage | Conditional RMSE | Observed behavior and interpretation limits                                                                                                                                                                                                                                                                                   |
| ---------------------- | --------------: | ---------------: | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Jadeplant (evaluation) |          37.39% |         0.1291 m | Missing predictions are conspicuous around leaves, thin branches, and foreground latticework; error and LR residual are high near disparity boundaries. Thin structures, occlusion, and matching windows crossing depth boundaries are possible causes, but no factor-by-factor ablation was run.                             |
| PianoL (evaluation)    |          39.42% |         0.3594 m | Large areas near the wall, lamp, and parts of the piano bench are invalid; some surviving wall matches are plainly wrong. Weak texture and lighting differences are candidate explanations. The LR check cannot remove every incorrect match.                                                                                 |
| Pipes (dev)            |          67.66% |         0.5913 m | Predictions are missing around pipe edges and overlaps, with substantial error in the background and distant regions. Depth above 4 m saturates in the figure, so raw values must be checked. Because Z=fB/(d+doffs), distant depth is more sensitive to disparity error, but color alone does not establish error magnitude. |

![Jadeplant failure](figures/stereo_week1_Jadeplant.png)
![PianoL failure](figures/stereo_week1_PianoL.png)
![Pipes development failure](figures/stereo_week1_Pipes.png)

## Recalculation

Complete raw arrays remain local under `outputs/stereo_all_week1_20261021/<scene>/`. The source commit was `6090a01a29825ecf9158eed8a2ae87d8f299f57e`, and the worktree was clean during the run.

```sh
python scripts/part1_baseline/run_stereo_suite.py --phase verify --output-dir outputs/stereo_all_week1_20261021
```

The recorded checks found no missing scenes among the 15, matching input and output hashes, and successful recalculation of saved predictions, validity masks, per-scene metrics, and summaries. Recalculation also passed after integration with the shared seven-metric function. B's independent reproduction was not recorded as complete.
