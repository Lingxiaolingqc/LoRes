# Part 2 — pretrained metric and video models

UniDepthV2 Small, 654 NYU test images, course crop/clip: AbsRel 0.110776; RMSE 0.392817 m; delta1 0.894781. Boundary macro F1 0.456852; pooled F1 0.523194 (different aggregation). Lower edge recall indicates many GT discontinuities are missed. These local protocol results are not a leaderboard reproduction.

VDA and DA use matching RGB frames and fixed per-model relative color spans. Both preserve broad structure and can miss thin rods. Their outputs do not have a common metric scale; qualitative comparison is separate from NYU accuracy.

Offline/streaming: three repeats, original 70 frames, Small/FP16/input364. Offline median 84.69 ms/output and peak 2386.35 MiB; streaming 62.97 ms/output and 682.80 MiB. First API returns are 5928.53 vs 91.52 ms. Resident-RGB timing excludes load/decode/render; offline API returns the full clip. This short clip does not establish long-video quality or general latency.

See `nyu_summary.json`, `nyu_per_image.csv`, `nyu_boundary_summary.json`, `vda_mode_resources.csv` and source hashes. Full new media: outputs/part2_models/video_comparison/ and outputs/part2_models/vda_modes/.
