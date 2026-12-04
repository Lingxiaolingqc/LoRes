# Middlebury 15-Scene Baseline

Adirondack and Pipes were fixed as development scenes before tuning; the other 13 scenes are the evaluation set. Motorcycle/MotorcycleE, Piano/PianoL, and Playtable/PlaytableP remain on the same side of the split. The official trainingQ data have ground truth. Here, `evaluation` means the scenes were not used for parameter selection; it is not the official hidden test set.

Only three block sizes, 5, 3, and 7, are compared. Other parameters follow the single-pair baseline, while P1/P2 vary with block size according to the existing formula. Selection uses mean all-GT Bad>1 px across the two development scenes, including the penalty for invalid predictions. Ties favor the value closest to 5, then the smaller value. Evaluation scenes are not loaded during tuning.

```sh
python scripts/part1_baseline/run_stereo_suite.py --phase tune --output-dir outputs/stereo_tuning_week1
# Save selected.yaml from that run as configs/stereo_sgbm_selected.yaml and commit it before the fixed-configuration run.
python scripts/part1_baseline/run_stereo_suite.py --phase all --output-dir outputs/stereo_all_week1
python scripts/part1_baseline/run_stereo_suite.py --phase verify --output-dir outputs/stereo_all_week1
```

For each scene, retain the same raw predictions, masks, disparity, metrics, figures, and metadata as in the [single-pair baseline](stereo_baseline.md). `per_scene.csv` has 15×2 rows. `summary.csv/json` separately summarize development, evaluation, and all 15 pairs, including the development scenes. Depth errors are macro-averaged by scene. Coverage and Bad are reported either as macro-averages or explicitly labeled pixel-weighted results. Count zero-coverage scenes separately rather than treating an empty result as zero error.

`verify` recomputes every metric from saved arrays and checks data and artifact hashes, merged tables, and summaries. Complete raw outputs remain in `outputs/`; verified selected tables and three failure cases are in the [Week 1 results](../results/stereo_week1.md). Do not describe the all-15-pair summary as an entirely independent test.