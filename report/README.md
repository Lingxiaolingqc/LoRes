# Current report

`final/` is the current CVPR report source and selected evidence. Five sections organize the paper: Introduction, Related Work, Method, Experiments and Conclusion. Experiments 4.1-4.4 cover geometry/video baselines, the NYU metric protocol, adaptation/diagnostics, and the application/failure cases, with course Parts 1-3 identified explicitly.

The report title is **LoRes: Low-Rank and Residual Adaptation for Sample-Efficient Monocular Metric Depth**. Section 3.2 defines the four adaptation routes and links their selection evidence; Section 4.3 explains the learned corrections, overlap with LoRA and the joint-model inference intervention.

[Design-selection appendix](final/appendix.pdf) ([LaTeX source](final/appendix.tex)) expands Section 3.2: initial Residual factors, feature/architecture combinations, added inputs, decoder fusion, StyleSketch-inspired SS1, encoder controls and LoRA position/rank/learning-rate search. It separates one-seed screening, three-seed confirmation and best/final endpoints, and includes a fixed qualitative case. These are validation design experiments, not additional independent test evaluations. [Source hashes](final/appendix_sources.json) identify the existing records used for its tables and figure; no new training was run to write it.

Compile the supplement from `final/` with `tectonic appendix.tex`. It is a separate GitHub supplement: the task specifies 6-8 report pages excluding references but does not explicitly exempt appendices. Keep the main report within its limit; do not assume the additional PDF may be appended to the Canvas report. The separate submission package is unchanged.

Compile from final with a LaTeX distribution supporting the included CVPR style, for example `tectonic main.tex`. The PDF has eight pages in total; references follow the conclusion on the last page. The compiled review copy is tracked at [`final/main.pdf`](final/main.pdf). The separate submission PDF and results ZIP remain local under `outputs/submission_20261130/`.

The report is a review draft until both members approve prose, contributions and submission links. Source records remain in results with their original hashes. Packaging does not upload to Canvas or publish to arXiv.

## Submission contents

The course requires a CVPR-style PDF with 6-8 body pages excluding references, `depth_results.zip` containing comparisons and the depth-aware application, and the public GitHub URL pinned to the submitted commit. Put these in the Canvas submission ZIP; raw source belongs on GitHub. Include the repository URL at the end of the abstract and cite all required references. The reminder gives December 11, 23:59 as the deadline.

This repository cleanup does not rebuild or change the local submission package. Package review and Canvas upload are separate steps.
