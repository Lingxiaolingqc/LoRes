"""Saved frame-wise/video evidence: fixed scales, corresponding frames and runtime."""
import json
import numpy as np
from _common import ROOT, checksum, write_json, write_csv
from _video_review import read_json, read_rows, contact_sheet
from _media import checked_comparison

def load_run(run, cache_metadata):
    meta = read_json(run/'metadata.json')
    if meta['status'] != 'complete' or any(meta['cache_metadata'][k] != cache_metadata[k] for k in ['frames_sha256','index_sha256']):
        raise ValueError('Run/cache identity differs')
    for name,key in [('depths.npy','depths_sha256'),('valid.npy','valid_sha256')]:
        if checksum(run/name) != meta[key]: raise ValueError('Prediction changed: '+name)
    depth=np.load(run/'depths.npy',mmap_mode='r',allow_pickle=False)
    valid=np.load(run/'valid.npy',mmap_mode='r',allow_pickle=False)
    if depth.shape!=valid.shape or len(depth)!=cache_metadata['frames'] or valid.dtype!=np.bool_:
        raise ValueError('Prediction shape/mask differs')
    return meta,depth,valid

def analyze(cache,runs,out,labels=None):
    if out.exists(): raise FileExistsError('Use a fresh analysis directory')
    cm=read_json(cache/'metadata.json')
    for name,key in [('frames.npy','frames_sha256'),('frames.csv','index_sha256')]:
        if checksum(cache/name)!=cm[key]:raise ValueError('Cache changed')
    rgb=np.load(cache/'frames.npy',mmap_mode='r',allow_pickle=False)
    times=[float(r['timestamp_s']) for r in read_rows(cache/'frames.csv')]
    loaded=[load_run(r,cm) for r in runs]
    if any(d.shape!=rgb.shape[:3] for _,d,_ in loaded):raise ValueError('Frame shapes differ')
    names=labels or [m['model']['model'] for m,_,_ in loaded]
    spans=[]
    for m,d,v in loaded:
        if m['prediction_type']!='inverse_depth_like':raise ValueError('Relative-depth models required')
        low,high=map(float,np.quantile(d[v & np.isfinite(d)],[.01,.99]))
        spans.append([low,max(high,low+1e-6)])
    out.mkdir(parents=True)
    checked_comparison(cache,runs,out/'visualizations')
    indices=sorted(set([0,len(rgb)//2,len(rgb)-1]))
    contact_sheet(rgb,[d for _,d,_ in loaded],[v for _,_,v in loaded],spans,names,times,indices,out/'fixed_frames.png')
    # Fixed consecutive window, not selected by appearance or a temporal score.
    window=list(range(max(0,len(rgb)//2-2),min(len(rgb),len(rgb)//2+4)))
    contact_sheet(rgb,[d for _,d,_ in loaded],[v for _,_,v in loaded],spans,names,times,window,out/'consecutive_frames.png')
    rows=[]
    for name,(m,d,v) in zip(names,loaded):
        rows.append({'model':name,'frames':len(d),'inference_seconds':m['inference_seconds'],
          'amortized_ms':1000*m['inference_seconds']/len(d),
          'peak_allocated_mib':m.get('peak_cuda_allocated_bytes',0)/2**20 if 'peak_cuda_allocated_bytes' in m else None,
          'timing_scope':m.get('timing_scope','See original run metadata; excludes visualization')})
    write_csv(out/'resources.csv',rows)
    write_json(out/'sources.json',{'cache_metadata_sha256':checksum(cache/'metadata.json'),
      'runs':{r.relative_to(ROOT).as_posix():checksum(r/'metadata.json') for r in runs},
      'fixed_preview_indices':indices,'consecutive_indices':window,
      'limits':dict(zip(names,spans)),'scope':'Qualitative video comparison and recorded runtime; no depth GT or accuracy claims.'})
    return loaded
