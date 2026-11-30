# Metric-depth-aware background blur

- Z <= 2 m: preserve RGB.
- 2 < Z < 4 m: blend with w=3t²−2t³, t=(Z−2)/2.
- Z >= 4 m: Gaussian blur, sigma=5 pixels.
- Invalid/nonpositive depth: preserve RGB.

This distance-based effect does not perform semantic subject selection or simulate a calibrated lens.

```powershell
& $py -X utf8 scripts/application/render_metric_blur.py
```

Default: original UniDepth versus J, n=577, seed=320112, validation-selected best, on all three predeclared test preview IDs (1, 770, 1449). It reads saved metric predictions and RGB; no GT controls the blur. This deterministic showcase choice is not a selection by test application appearance.

Output: `outputs/application/metric_blur/`, paired RGB/depth/blur PNGs, weights and provenance. Existing output is preserved; use `--output-dir` for new settings. Thresholds are demonstration settings, not optimized against a perceptual score. The application does not establish improved blur quality.
