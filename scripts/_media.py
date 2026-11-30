"""Automatic previews from saved raw predictions; model timings exclude this work."""
import csv
from fractions import Fraction
import html
import json
import numpy as np
from PIL import Image, ImageDraw, ImageFont

from _common import ROOT, checksum, repo_path, write_json


def checked_comparison(cache, runs, output):
    from render_depth_video import render_comparison
    if not output.exists():
        render_comparison(cache, runs, output)
        return
    meta=json.loads((output/'metadata.json').read_text(encoding='utf-8'))
    cm=json.loads((cache/'metadata.json').read_text(encoding='utf-8'))
    for name,key,render_key in [('frames.npy','frames_sha256','cache_frames_sha256'),
                                ('frames.csv','index_sha256','cache_index_sha256')]:
        if checksum(cache/name)!=cm[key] or meta[render_key]!=cm[key]:
            raise ValueError('Existing visualization cache changed')
    if len(meta['inputs'])!=len(runs):
        raise ValueError('Existing visualization uses different methods')
    for run,saved in zip(runs,meta['inputs']):
        if saved['metadata_sha256']!=checksum(run/'metadata.json'):
            raise ValueError('Existing visualization belongs to different inputs')
        rm=json.loads((run/'metadata.json').read_text(encoding='utf-8'))
        for name,key in [('depths.npy','depths_sha256'),('valid.npy','valid_sha256')]:
            if checksum(run/name)!=rm[key]:
                raise ValueError('Prediction artifact changed')
    for name,key in [('comparison.mp4','video_sha256'),('preview.png','preview_sha256')]:
        if checksum(output/name)!=meta[key]:
            raise ValueError('Existing visualization changed')


def video_preview(cache, run):
    output = run / 'visualizations'
    checked_comparison(cache,[run],output)
    return output




def image_preview(rgb, raw, gt, output, label, relative=False):
    from render_depth_video import colorize
    valid = np.isfinite(raw)
    arrays = [rgb]; labels = ['RGB']
    if gt is not None:
        arrays.append(colorize(gt, np.isfinite(gt)&(gt>0), 0, 10))
        labels.append('GT depth | 0-10 m')
    if relative:
        finite = raw[valid]
        low, high = np.quantile(finite, [.01,.99]) if len(finite) else (0,1)
        high = max(float(high), float(low)+1e-6)
        arrays.append(colorize(raw, valid, low, high)); labels.append('Relative depth | not meters')
    else:
        arrays.append(colorize(raw, valid&(raw>0), 0, 10)); labels.append('Prediction | 0-10 m')
        if gt is not None:
            from p3_depth.data.nyuv2 import evaluation_mask
            region = evaluation_mask(gt) & valid
            error = np.abs(np.clip(raw,.001,10)-gt)
            arrays.append(colorize(error, region, 0, 1)); labels.append('Course absolute error | 0-1 m')
    h,w = rgb.shape[:2]
    try:
        font=ImageFont.load_default(size=18)
    except TypeError:  # Pillow 10.0 has no size argument.
        font=ImageFont.load_default()
    canvas = Image.new('RGB',(w*len(arrays),h+52),(24,24,24)); draw=ImageDraw.Draw(canvas)
    for i,(array,title) in enumerate(zip(arrays,labels)):
        canvas.paste(Image.fromarray(array),(i*w,52))
        draw.text((i*w+8,6),label,fill='white',font=font)
        draw.text((i*w+8,29),title,fill='white',font=font)
    output.parent.mkdir(parents=True,exist_ok=True)
    canvas.save(output)


def nyu_gallery(run, rows, data_root, model_name):
    """Render all saved samples without loading a model, preserving every raw byte."""
    folder=run/'visualizations'; folder.mkdir(exist_ok=True)
    entries=[]; relative=model_name=='dav2_relative'
    for row in rows:
        sample=row['sample_id']; pred=run/'predictions'/f'{sample}.npy'
        record=json.loads((run/'records'/f'{sample}.json').read_text(encoding='utf-8'))
        rgb_path=(data_root/row['rgb_path']).resolve(); gt_path=(data_root/row['depth_gt_path']).resolve()
        if not rgb_path.is_relative_to(data_root) or not gt_path.is_relative_to(data_root):
            raise ValueError('Image path escaped data root')
        for path,key in [(pred,'prediction_sha256'),(rgb_path,'rgb_sha256'),(gt_path,'gt_sha256')]:
            if checksum(path)!=record[key]: raise ValueError('Image preview source changed: '+sample)
        path=folder/f'{sample}.png'
        with Image.open(rgb_path) as im: rgb=np.array(im.convert('RGB'))
        image_preview(rgb,np.load(pred,allow_pickle=False),np.load(gt_path,allow_pickle=False),path,sample,relative)
        entries.append({'sample_id':sample,'file':path.name,'sha256':checksum(path),'prediction_sha256':record['prediction_sha256']})
    cards='\n'.join(f'<figure><figcaption>{html.escape(e["sample_id"])}</figcaption><a href="{e["file"]}"><img loading="lazy" src="{e["file"]}" width="960"></a></figure>' for e in entries)
    (folder/'index.html').write_text('<!doctype html><meta charset="utf-8"><title>NYUv2 predictions</title><h1>NYUv2 predictions</h1>'+cards,encoding='utf-8')
    write_json(folder/'metadata.json',{'images':len(entries),'raw_predictions_modified':False,
        'prediction_type':'relative' if relative else 'metric_depth','display_depth_m':[0,10] if not relative else None,
        'error_display_m':[0,1] if not relative else None,'files':entries,
        'implementation_sha256':checksum(ROOT/'scripts/_media.py')})
    print(f'PASS: {len(entries)} individual PNG previews and gallery: {folder}',flush=True)
