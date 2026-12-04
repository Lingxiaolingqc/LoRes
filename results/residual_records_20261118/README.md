# Residual experiment record snapshot: 2026-11-18

This compact snapshot of completed experiments contains 378 data files totaling 7.38 MiB. It covers 51 formal training runs, 1 engineering smoke test, and 10 complete 654-image test evaluations. No new training was launched, and earlier experiments were not modified.

## Record map

| Directory / file | Contents |
|---|---|
| `runs/` | Initial single-factor screening, three-seed confirmation, and a separately marked smoke test |
| `followups/` | Combinations, removals, data-size and resolution studies, and full-development refits |
| `history.json` | Per-run and per-checkpoint training curves, validation metrics, and recorded events |
| `config.json`, `provenance.json` | Actual configuration, seed, split, source hash, and environment version |
| `validation/` | Per-image validation metrics and summaries |
| `final_test/` | Complete test metrics for four simple baselines and six independently trained models |
| `analysis/` | Matched comparisons, seed summaries, scene-bootstrap intervals, and qualitative review records |
| `frozen_selection.json` | Methods, seeds, training durations, and source identities frozen before test inference |
| `run_ledger.json` | Original sequence of run events, including failures and recoveries |
| `index.json` | Source and SHA-256 of each exported file for copy verification |

Original data, official weights, trained weights, per-pixel predictions, media, and per-run source snapshots remain at their original local paths, including `outputs/part3_improvement/residual_study_20261118/`; they are not part of this Git snapshot. `provenance.json` omits only the contemporaneous Git worktree file list, retaining source identity and environment information. Run events were converted from JSONL to a JSON array. Other files were copied byte for byte, with source and copy hashes recorded separately.

Development used 577 fitting images and 218 scene-disjoint validation images. Final refits used all 795 development images, followed by the 654-image test. Earlier exposure to test data is disclosed. Three-seed means average metrics, not predictions; scene-bootstrap intervals and seed standard deviations describe different uncertainties. Earlier records saying that testing had not begun describe their status at that time; complete results are in `final_test/`.

The selected input at this historical stage already included RGB, predicted depth, and one decoder-initial latent. This snapshot contains no completed multistage decoder-feature fusion experiment and does not treat later discussions as approved or executed work.

[Stage conclusions](../residual_stage_summary_20261118.md) · [Full report](../residual_report_section.md) · [Reproduction guide](../../docs/residual_results_guide.md)
