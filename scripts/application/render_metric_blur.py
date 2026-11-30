"""Depth-conditioned background blur from saved NYUv2 metric predictions."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import argparse,json
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from _common import ROOT,repo_path,checksum,write_json
from p3_depth.data.nyuv2 import NYUv2Labeled
from p3_depth.application import metric_background_blur
from render_depth_video import colorize

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--study',default='outputs/part3_improvement/sample_efficiency_20261127')
    p.add_argument('--method',choices=['R','L','J','S'],default='J')
    p.add_argument('--count',type=int,default=577)
    p.add_argument('--seed',type=int,default=320112)
    p.add_argument('--data',default='data/nyuv2/nyu_depth_v2_labeled.mat')
    p.add_argument('--near-m',type=float,default=2.)
    p.add_argument('--far-m',type=float,default=4.)
    p.add_argument('--sigma',type=float,default=5.)
    p.add_argument('--output-dir',default='outputs/application/metric_blur')
    a=p.parse_args();out=repo_path(a.output_dir)
    if out.exists():raise FileExistsError('Use a new directory for new settings')
    study=repo_path(a.study);frozen=json.loads((study/'test_frozen.json').read_text(encoding='utf8'))
    ids=frozen['fixed_test_preview_ids']
    label=f'{a.method}_n{a.count}_seed{a.seed}'
    folders=[study/'final_test/B0/original',study/'final_test'/label/'best']
    records=[json.loads((d/'result.json').read_text(encoding='utf8')) for d in folders]
    for d,r in zip(folders,records):
        if r['identity']['test_freeze_sha256']!=checksum(study/'test_frozen.json'):raise ValueError('Test identity differs')
        if checksum(d/'fixed_predictions.npz')!=r['files']['fixed_predictions.npz']:raise ValueError('Prediction changed')
    sources={str((d/'fixed_predictions.npz').relative_to(ROOT)):checksum(d/'fixed_predictions.npz') for d in folders}
    out.mkdir(parents=True);font=ImageFont.load_default(size=18);files={}
    with NYUv2Labeled(repo_path(a.data)) as data, np.load(folders[0]/'fixed_predictions.npz') as base, np.load(folders[1]/'fixed_predictions.npz') as improved:
        for i in ids:
            rgb=data.load(i).rgb;panels=[];weights=[]
            for name,pred in [('UniDepth',base[str(i)]),(label,improved[str(i)])]:
                valid=np.isfinite(pred)&(pred>0)
                blur,weight=metric_background_blur(rgb,pred,valid,a.near_m,a.far_m,a.sigma)
                depth=colorize(pred,valid,0,10)
                canvas=Image.new('RGB',(1920,530),'white');draw=ImageDraw.Draw(canvas)
                for j,(im,title) in enumerate([(rgb,'RGB'),(depth,name+' depth: 0-10 m'),(blur,'Depth-aware background blur')]):
                    canvas.paste(Image.fromarray(im),(j*640,50));draw.text((j*640+8,8),title,font=font,fill='black')
                panels.append(np.array(canvas));weights.append(weight)
                Image.fromarray(blur).save(out/f'nyuv2_{i:04d}_{name}_blur.png')
            file=out/f'nyuv2_{i:04d}_comparison.png';Image.fromarray(np.concatenate(panels)).save(file)
            np.savez_compressed(out/f'nyuv2_{i:04d}_weights.npz',baseline=weights[0],adapted=weights[1])
    for f in out.iterdir():
        if f.is_file():files[f.name]=checksum(f)
    write_json(out/'metadata.json',{'status':'complete','ids':ids,'adapted':label,'checkpoint':'validation_selected_best',
      'source_sha256':sources,'parameters':{'near_m':a.near_m,'far_m':a.far_m,'sigma_px':a.sigma},
      'selection':'All three predeclared test preview IDs, first declared seed, full fitting count; not ranked by application quality.',
      'scope':'Illustrative fixed distance-based effect. Thresholds are demonstration settings, not learned or selected by a quality metric. No semantic subject selection, physical lens simulation or guaranteed application improvement.',
      'implementation_sha256':{str(Path(__file__).relative_to(ROOT)):checksum(Path(__file__)),'src/p3_depth/application.py':checksum(ROOT/'src/p3_depth/application.py')},'files':files})
    print('PASS',len(ids),'paired metric-depth application images',out)
if __name__=='__main__':main()
