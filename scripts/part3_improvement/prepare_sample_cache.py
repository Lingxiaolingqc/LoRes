"""Prepare the final R/L/J/S cache without running earlier architecture searches."""
import argparse
import json
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'src'))
import numpy as np
import torch
import yaml
from p3_depth.sample_efficiency.protocol import load
from p3_depth.residual.cache import validate_split
from p3_depth.residual.records import sha, write_json
from p3_depth.residual_inputs.data import observable_inputs
from p3_depth.stylesketch_residual.data import Capture, state_digest
from p3_depth.models.runtime import ImageModel
from p3_depth.data.nyuv2 import NYUv2Labeled
from p3_depth.evaluation.boundary import boundary_masks
from p3_depth.evaluation.rgb_depth_edges import near_edges


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--smoke', action='store_true', help='One fitting image in a separate disposable cache')
    parser.add_argument('--output-root', help='Required separate output for --smoke; formal paths come from the frozen configuration')
    args = parser.parse_args()
    if args.smoke != bool(args.output_root):
        parser.error('--smoke requires --output-root; formal cache paths come from config')
    cfg = load(ROOT)
    split, split_check = validate_split(ROOT, cfg)
    ids = sorted(split['fit_ids'] + split['validation_ids'])
    if args.smoke:
        ids = [split['fit_ids'][0]]
        base = (ROOT / args.output_root).resolve()
        disk, features = base / 'disk_inputs', base / 'features'
    else:
        disk, features = ROOT / cfg['disk_inputs'], ROOT / cfg['features']
    # Historical caches remain valid and are verified by run_sample_efficiency prepare.
    if any(p.exists() for p in [disk, features]):
        raise FileExistsError('Cache already exists; preserve it and use run_sample_efficiency.py prepare to verify/reuse.')
    for p in [disk, features]:
        p.mkdir(parents=True)
        write_json(p / 'metadata.json', {'status': 'running', 'ids': ids})
    settings = yaml.safe_load((ROOT / 'configs/paths.local.yaml').read_text())
    adapter = ImageModel('unidepth', ROOT, settings, 'cuda', precision='fp16', threads=4)
    adapter.model.eval().requires_grad_(False)
    before = state_digest(adapter.model)
    capture = Capture(adapter.model)
    arrays, stages, scenes = {}, {}, []
    tick = time.perf_counter()
    try:
        with NYUv2Labeled(ROOT / cfg['data']) as source:
            for n, index in enumerate(ids):
                sample = source.load(index + 1)
                with torch.inference_mode():
                    result = adapter.model.infer(torch.from_numpy(sample.rgb).permute(2, 0, 1))
                depth = result['depth'][0, 0].float().cpu().numpy()
                native = {'init': result['depth_features'][0].cpu().numpy(),
                          'mid': capture.values['mid'][0].cpu().numpy(),
                          'late': capture.values['late'][0].cpu().numpy()}
                region, _, edges, _ = boundary_masks(sample.depth_m, sample.depth_m, sample.valid_gt, sample.valid_gt)
                values = {'original': depth, 'truth': sample.depth_m, 'mask': sample.valid_gt,
                          'band': near_edges(edges, 2) & region,
                          'inputs': observable_inputs(sample.rgb, depth, None, {'drop_rgb': False, 'extra_inputs': []}, cfg['feature_hw'], {})}
                for mapping, folder, entries in [(arrays, disk, values), (stages, features, native)]:
                    for name, value in entries.items():
                        dtype = np.float16 if mapping is stages else (np.bool_ if name in ['mask', 'band'] else np.float32)
                        if name not in mapping:
                            mapping[name] = np.lib.format.open_memmap(folder / (name + '.npy'), mode='w+', dtype=dtype, shape=(len(ids), *value.shape))
                        mapping[name][n] = value
                scenes.append(sample.scene)
                if n == 0 or (n + 1) % 50 == 0:
                    print(f'CACHE {n+1}/{len(ids)}', flush=True)
        assert state_digest(adapter.model) == before
        assert all(p.grad is None and not p.requires_grad for p in adapter.model.parameters())
        for mapping, folder in [(arrays, disk), (stages, features)]:
            shapes = {k: list(v.shape) for k, v in mapping.items()}
            for value in mapping.values():
                value.flush(); value._mmap.close()
            write_json(folder / 'metadata.json', {'status': 'smoke_only' if args.smoke else 'complete',
                'ids': ids, 'scenes': scenes, 'split_sha256': sha(ROOT / cfg['split']),
                'split_check': split_check, 'model': adapter.metadata, 'shapes': shapes,
                'elapsed_seconds': time.perf_counter() - tick, 'foundation_frozen': True,
                'feature_sources': {'init': 'infer.depth_features (decoder initial latents)', 'mid': 'depth_layer.ups.1', 'late': 'depth_layer.ups.2'},
                'scope': 'Only selected F3 branches; GT supplies training targets and masks, never feature inference.',
                'implementation_sha256': sha(Path(__file__)),
                'sha256': {k + '.npy': sha(folder / (k + '.npy')) for k in mapping}})
    finally:
        capture.close()
    print('PASS', len(ids), 'cached images; no training')


if __name__ == '__main__':
    main()
