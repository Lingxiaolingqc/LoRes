# Current report

`final/` is the current CVPR report source and selected evidence. Five sections organize the paper: Introduction, Related Work, Method, Experiments and Conclusion. Experiments 4.1-4.4 cover geometry/video baselines, the NYU metric protocol, adaptation/diagnostics, and the application/failure cases, with course Parts 1-3 identified explicitly.

The report title is **LoRes: Low-Rank and Residual Adaptation for Sample-Efficient Monocular Metric Depth**. Section 3.2 defines the four adaptation routes and links their selection evidence; Section 4.3 explains the learned corrections, overlap with LoRA and the joint-model inference intervention.

[Design-selection appendix](final/appendix.pdf) ([LaTeX source](final/appendix.tex)) expands Section 3.2: initial Residual factors, feature/architecture combinations, added inputs, decoder fusion, StyleSketch-inspired SS1, encoder controls and LoRA position/rank/learning-rate search. It separates one-seed screening, three-seed confirmation and best/final endpoints, and includes a fixed qualitative case. These are validation design experiments, not additional independent test evaluations. [Source hashes](final/appendix_sources.json) identify the existing records used for its tables and figure; no new training was run to write it.

Compile the supplement from `final/` with `tectonic appendix.tex`. The appendix is a separate six-page supporting PDF, available on GitHub and in the local submission package. The course specifies 6-8 report pages excluding references but does not explicitly exempt appendices; keep the appendix separate from the main report.

Compile from `final/` with a LaTeX distribution supporting the included CVPR style, for example `tectonic main.tex`. The 2026-12-08 build has eight body pages and one references page (nine pages total). The compiled report is tracked at [`final/main.pdf`](final/main.pdf).

Source records remain in `results/` with their original hashes. The current PDFs are compiled from the accompanying TeX sources. Both members should review the final package before submitting it to Canvas.

## Submission contents

The course requires a CVPR-style PDF with 6-8 body pages excluding references, `depth_results.zip` containing comparisons and the depth-aware application, and the public GitHub URL. The local package also identifies the exact source commit. Include the repository URL at the end of the abstract and cite all required references. The reminder gives December 11, 23:59 as the deadline.

The 2026-12-08 delivery is available locally as `outputs/LoRes_submission_20261208.zip`, with an unpacked copy under `outputs/submission_20261208/`:

- `report/main.pdf`: eight body pages plus references.
- `report/appendix.pdf`: separate design-selection supplement.
- `depth_results.zip`: quantitative summaries, comparison media, correction diagnostics, design-selection summaries and application outputs.
- `GitHub_Link.txt`: public repository, pinned source revision and reproduction guides.
- `README.md`: package contents and reading order.

Full design-record archives and implementation code remain on GitHub. Datasets and model weights are prepared using the reproduction guide. These local delivery files are ignored by Git; packaging does not upload to Canvas or publish to arXiv.
