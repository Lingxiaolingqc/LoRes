"""Compare saved offline/streaming frames and measured resource traces."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import argparse
import numpy as np
from _common import ROOT,repo_path,write_csv,write_json,checksum
from _video_review import read_rows
from _video_analysis import analyze
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--clip',required=True,choices=['dev_tokyo_100','course_rollercoaster_70'])
    p.add_argument('--output-dir')
    a=p.parse_args();split='dev' if a.clip=='dev_tokyo_100' else 'test'
    parent=ROOT/'outputs/part2_models/vda_modes'/split/a.clip
    out=repo_path(a.output_dir) if a.output_dir else parent/'submission_analysis'
    runs=[parent/m for m in ['offline','streaming']]
    loaded=analyze(ROOT/'outputs/shared/video_cache'/a.clip,runs,out,['VDA offline','VDA streaming'])
    rows=[]
    for mode,run,(meta,_,_) in zip(['offline','streaming'],runs,loaded):
        times=read_rows(run/'timing_repeats.csv')
        get=lambda k:np.array([float(r[k]) for r in times])
        row={'mode':mode,'repeats':len(times),'median_seconds':float(np.median(get('seconds'))),
             'median_ms_per_frame':float(np.median(get('seconds')))*1000/meta['frames'],
             'first_api_return_ms':float(np.median(get('first_api_return_ms'))),
             'peak_allocated_mib':float(np.max(get('peak_allocated_mib'))),
             'subsequent_median_ms':None,'subsequent_p95_ms':None}
        if mode=='streaming':
            dt=[float(r['seconds'])*1000 for r in read_rows(run/'per_frame_latency.csv') if int(r['frame'])>0]
            row.update(subsequent_median_ms=float(np.median(dt)),subsequent_p95_ms=float(np.quantile(dt,.95)))
        rows.append(row)
    write_csv(out/'mode_resources.csv',rows)
    write_json(out/'resource_scope.json',{'source_hashes':{str(r.relative_to(ROOT)/'timing_repeats.csv'):checksum(r/'timing_repeats.csv') for r in runs},
      'scope':'Resident RGB; synchronized model preprocessing/inference/CPU return; excludes model load, capture, decoding and rendering. Offline API returns full clip, streaming returns first frame; first API return is not intrinsic lookahead.'})
    print('PASS offline/streaming qualitative and efficiency comparison')
if __name__=='__main__':main()
