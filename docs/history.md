# Historical source and complete records

The complete repository immediately before publication cleanup is preserved at [archive/pre-cleanup-20261204](https://github.com/Lingxiaolingqc/LoRes/tree/archive/pre-cleanup-20261204), commit `5ec0d94c39ab58aa2f99dacd32a8879f9e69a116`. It includes all 3,327 tracked files: original documentation, development tests, configurations, experiment records and source snapshots. No Git history was rewritten.

Use an independent checkout to inspect or reproduce historical studies:

```powershell
git clone --branch archive/pre-cleanup-20261204 https://github.com/Lingxiaolingqc/LoRes.git LoRes-history
```

That checkout's README and records retain the original layout. A recorded run's numerical source snapshot and environment are the authority for exact historical execution; the publication tag also contains later documentation and source-organization changes. Do not change a stored hash to make incompatible code resume. A new run uses a new output location/source identity and may vary with hardware/software.

The publication tree exposes report results under [results](../results/README.md). Each Part 3 study has `records.zip` with original relative member paths and `records_manifest.json` with original byte sizes/hashes. These preserve configurations, curves and per-image evidence, including negative and best/final outcomes. Extract a record archive into a new local directory with `python -m zipfile -e <archive> <directory>`. Record archives do not contain trained weights, datasets or full prediction arrays; training and inference commands regenerate those inputs.

On the original machine, `outputs/repository_cleanup_20261204/` contains a verified byte-for-byte tracked-file ZIP, `archive_manifest.json`, and a verified `history.bundle` covering all local refs. Datasets, trained checkpoints, raw experiment outputs and submission files were left in place. The bundle can restore the repository even without GitHub. Public readers can use the tag without access to that machine.

Development tests and process/recovery logs remain in the archive. Source/weight/data identity checks inside training and evaluation remain active in the publication code.
