# Inputs

- [analysis/development/review.json](analysis/development/review.json)
- [analysis/development/summary.csv](analysis/development/summary.csv)
- [analysis/screen/review.json](analysis/screen/review.json)
- [analysis/screen/summary.csv](analysis/screen/summary.csv)
- [analysis/visual_review.json](analysis/visual_review.json)

[Per-run numerical evidence](records.zip) includes configurations, training curves and per-image metrics for the retained experiments, including negative results and best/final endpoints. [Manifest](records_manifest.json) records original paths and hashes. Extract with `python -m zipfile -e records.zip <new-directory>`.

For exact historical execution and complete logs, use the [archive instructions](../../../../docs/history.md). The archive contains records, not model weights or datasets.
