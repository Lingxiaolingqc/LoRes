# Sample Efficiency

- [analysis/checkpoint_drift.json](analysis/checkpoint_drift.json)
- [analysis/incremental_gains.json](analysis/incremental_gains.json)
- [analysis/paired_comparisons.json](analysis/paired_comparisons.json)
- [analysis/per_seed.csv](analysis/per_seed.csv)
- [analysis/stage_parent_comparisons.json](analysis/stage_parent_comparisons.json)
- [analysis/summary.json](analysis/summary.json)
- [analysis/visual_review.json](analysis/visual_review.json)
- [test_analysis/checkpoint_drift.json](test_analysis/checkpoint_drift.json)
- [test_analysis/final_report.md](test_analysis/final_report.md)
- [test_analysis/final_review.json](test_analysis/final_review.json)
- [test_analysis/incremental_gains.json](test_analysis/incremental_gains.json)
- [test_analysis/paired_comparisons.json](test_analysis/paired_comparisons.json)
- [test_analysis/per_seed.csv](test_analysis/per_seed.csv)
- [test_analysis/stage_parent_comparisons.json](test_analysis/stage_parent_comparisons.json)
- [test_analysis/summary.json](test_analysis/summary.json)
- [test_analysis/visual_review.json](test_analysis/visual_review.json)

[Per-run numerical evidence](records.zip) includes configurations, training curves and per-image metrics for the retained experiments, including negative results and best/final endpoints. [Manifest](records_manifest.json) records original paths and hashes. Extract with `python -m zipfile -e records.zip <new-directory>`.

For exact historical execution and complete logs, use the [archive instructions](../../../docs/history.md). The archive contains records, not model weights or datasets.
