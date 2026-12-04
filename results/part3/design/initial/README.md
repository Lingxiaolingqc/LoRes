# Initial

- [analysis/combination/review.json](analysis/combination/review.json)
- [analysis/combination/summary.csv](analysis/combination/summary.csv)
- [analysis/data_size/review.json](analysis/data_size/review.json)
- [analysis/data_size/summary.csv](analysis/data_size/summary.csv)
- [analysis/resolution/review.json](analysis/resolution/review.json)
- [analysis/resolution/summary.csv](analysis/resolution/summary.csv)
- [analysis/review.json](analysis/review.json)
- [analysis/test/review.json](analysis/test/review.json)
- [analysis/test/summary.csv](analysis/test/summary.csv)

[Per-run numerical evidence](records.zip) includes configurations, training curves and per-image metrics for the retained experiments, including negative results and best/final endpoints. [Manifest](records_manifest.json) records original paths and hashes. Extract with `python -m zipfile -e records.zip <new-directory>`.

For exact historical execution and complete logs, use the [archive instructions](../../../../docs/history.md). The archive contains records, not model weights or datasets.
