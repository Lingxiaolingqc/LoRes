"""Explain frozen Residual corrections with matched maps and pixel diagnostics.

Run `infer`, then `summarize`. Existing training/test records are read-only.
Only B0/R/L scratch arrays are retained between passes; `clean` removes these
named arrays after successful completion. The three fixed examples stay saved.
"""
import argparse
import ast
import csv
import gc
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import time
import zipfile

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'src'))
from p3_depth.residual.records import sha, write_json, now
from p3_depth.residual.locking import study_lock
from p3_depth.sample_efficiency.protocol import load
from p3_depth.evaluation.course import score_course_nyu

CONFIG = ROOT / 'configs/residual_diagnostics_20261204.json'


def read(path):
    return json.loads(path.read_text(encoding='utf8'))


def write_csv(path, rows):
    with path.open('w', encoding='utf8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)


def gain_map(before, after, truth):
    """Positive is better, using the existing clipped meter-depth protocol."""
    return (np.abs(np.clip(before, .001, 10).astype('float64') - truth)
            - np.abs(np.clip(after, .001, 10).astype('float64') - truth)) / np.maximum(truth, .001)


def region_diagnostics(before, after, delta, truth, mask, band, cfg):
    gain = gain_map(before, after, truth)
    e0 = np.abs(np.clip(before, .001, 10).astype('float64') - truth) / np.maximum(truth, .001)
    smooth = cv2.GaussianBlur(delta, (0, 0), cfg['highpass_gaussian_sigma_px'])
    high = delta - smooth
    all_pixels = int(mask.sum()); rows = []
    for label, selected in [('all', mask), ('boundary', mask & band), ('interior', mask & ~band)]:
        g, d = gain[selected], delta[selected].astype('float64')
        rms = float(np.sqrt(np.mean(d*d)))
        eps = cfg['gain_epsilon_absrel']
        rows.append(dict(region=label, pixels=int(selected.sum()),
            before_absrel=float(e0[selected].mean()), after_absrel=float((e0[selected]-g).mean()),
            gain=float(g.mean()), gain_contribution_to_all=float(g.sum()/all_pixels),
            benefit=float(np.maximum(g, 0).mean()), harm=float(np.maximum(-g, 0).mean()),
            improved_fraction=float((g > eps).mean()), worsened_fraction=float((g < -eps).mean()),
            unchanged_fraction=float((np.abs(g) <= eps).mean()),
            delta_mean_m=float(d.mean()), delta_abs_mean_m=float(np.abs(d).mean()), delta_rms_m=rms,
            delta_p10_m=float(np.quantile(d, .1)), delta_p50_m=float(np.median(d)), delta_p90_m=float(np.quantile(d, .9)),
            highpass_rms_ratio=float(np.sqrt(np.mean(high[selected].astype('float64')**2))/rms) if rms > 1e-12 else None,
            positive_floor_fraction=float(((before+delta)[selected] < .001).mean()),
            scoring_high_clip_fraction=float((after[selected] > 10).mean())))
    assert abs(rows[0]['gain'] - rows[1]['gain_contribution_to_all'] - rows[2]['gain_contribution_to_all']) < 1e-10
    return rows


def overlap_diagnostics(base, r, l, truth, mask, band, cfg):
    gr, gl = gain_map(base, r, truth), gain_map(base, l, truth)
    result=[]; eps=cfg['gain_epsilon_absrel']
    for region, selected in [('all', mask), ('boundary', mask & band), ('interior', mask & ~band)]:
        a, b = gr[selected] > eps, gl[selected] > eps
        both, union = int((a & b).sum()), int((a | b).sum())
        result.append(dict(region=region, pixels=int(selected.sum()), both=both, union=union,
            r_improved=int(a.sum()), l_improved=int(b.sum()),
            r_only=int((a & ~b).sum()), l_only=int((b & ~a).sum()), neither=int((~a & ~b).sum()),
            jaccard=both/union if union else None,
            l_also_improves_given_r=both/int(a.sum()) if a.any() else None,
            r_also_improves_given_l=both/int(b.sum()) if b.any() else None))
    return result


def old_folder(study, label):
    return study/'final_test'/label/('original' if label == 'B0' else 'best')


def verify_numerical_sources(root, study, train):
    """Accept exact current sources or the verified historical edge relocation."""
    modules=['src/p3_depth/sample_efficiency/model.py','src/p3_depth/residual/model.py',
             'src/p3_depth/adaptation_study/model.py','src/p3_depth/adaptation_study/lora.py',
             'src/p3_depth/residual_inputs/data.py','src/p3_depth/models/runtime.py',
             'src/p3_depth/data/nyuv2.py','src/p3_depth/evaluation/course.py',
             'src/p3_depth/evaluation/depth.py']
    for p in modules:
        assert sha(root/p) == train['sources'][p], f'Frozen numerical source changed: {p}'
    boundary='src/p3_depth/evaluation/boundary.py'
    edges='src/p3_depth/evaluation/edges.py'
    if sha(root/boundary) == train['sources'][boundary]:
        # Fresh studies archive the relocated helper directly.
        assert sha(root/edges) == train['sources'].get(edges), f'Frozen numerical source changed: {edges}'
    else:
        legacy='src/p3_depth/temporal/fusion.py'
        with zipfile.ZipFile(study/'source.zip') as archive:
            def archived_source(name):
                content=archive.read(name)
                assert hashlib.sha256(content).hexdigest() == train['sources'].get(name), f'Archived source changed: {name}'
                return content.decode('utf8')
            old=archived_source(boundary)
            old_import='from p3_depth.temporal.fusion import log_edge_strength'
            assert old_import in old, 'Boundary mismatch is not the historical import relocation'
            relocated=old.replace(old_import, 'from p3_depth.evaluation.edges import log_edge_strength')
            assert relocated.splitlines() == (root/boundary).read_text(encoding='utf8').splitlines(), 'Boundary implementation changed'
            old_edges=archived_source(legacy)
        def function(text, name):
            return next(ast.dump(n,include_attributes=False) for n in ast.parse(text).body
                        if isinstance(n,ast.FunctionDef) and n.name==name)
        current_edges=(root/edges).read_text(encoding='utf8')
        for name in ('edge_strength', 'log_edge_strength'):
            assert function(old_edges,name) == function(current_edges,name), f'Relocated helper changed: {name}'
    return modules+[boundary,edges]


def check_output_identity(out, identity, *, create=False):
    """Keep recorded provenance intact; unrelated commits do not change results."""
    path=out/'identity.json'
    if path.exists():
        previous=read(path)
        comparable=lambda record: {k:v for k,v in record.items() if k!='git_commit'}
        assert comparable(previous)==comparable(identity), (
            'Diagnostic inputs or code changed; use --output with a new directory. '
            'Existing records are preserved.')
    elif out.exists() and any(out.iterdir()):
        raise ValueError('Output is not empty and has no diagnostic identity; choose a new --output directory')
    elif create:
        write_json(path,identity)


def initialize(cfg, out, study, config_path=CONFIG, *, create_identity=True):
    frozen=read(study/'test_frozen.json'); train=read(study/'frozen.json')
    assert sha(study/'frozen.json') == frozen['source_freeze_sha256']
    assert len(frozen['test_ids']) == 654 and frozen['fixed_test_preview_ids'] == cfg['fixed_visual_ids']
    modules=verify_numerical_sources(ROOT,study,train)
    assert sha(ROOT/'scripts/part3_improvement/evaluate_sample_efficiency.py') == frozen['evaluation_script_sha256']
    entries={('B0' if x['job']=='B0' else f"{x['job']['method']}_n{x['job']['count']}_seed{x['job']['seed']}"):x for x in frozen['entries']}
    checks={}
    for method in cfg['methods']:
        for seed in cfg['seeds']:
            label=f'{method}_n577_seed{seed}'; p=study/'runs'/label/'best.pt'
            assert sha(p)==entries[label]['checkpoints']['best.pt']
            checks[label]=sha(p)
            if method=='S':
                assert read(study/'runs'/label/'config.json')['parent_lora_sha256']==entries[f'L_n577_seed{seed}']['checkpoints']['best.pt']
    identity=dict(config=cfg, config_sha256=sha(config_path), test_freeze_sha256=sha(study/'test_frozen.json'),
        checkpoints=checks, source_sha256={p:sha(ROOT/p) for p in modules},
        inference_source_sha256=sha(ROOT/'scripts/part3_improvement/evaluate_sample_efficiency.py'),
        analysis_source_sha256=sha(Path(__file__)), git_commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip())
    check_output_identity(out,identity,create=create_identity)
    return frozen


def run_pass(label, cfg, out, study, frozen, scratch):
    import torch
    from torch.nn import functional as F
    from evaluate_sample_efficiency import OnlinePack, LiveResidual
    from p3_depth.sample_efficiency.model import Pipeline
    from p3_depth.residual.evaluation import score_image
    destination=out/'runs'/label; destination.mkdir(parents=True,exist_ok=True)
    done=destination/'complete.json'
    if done.exists():
        record=read(done)
        for f,h in record['files'].items(): assert sha(destination/f)==h
        print('REUSE',label,flush=True);return
    method=label.split('_')[0]; seed=int(label.split('seed')[-1]) if method!='B0' else 320112
    kept=method in ('B0','R','L')
    if shutil.disk_usage(out).free < 2*2**30: raise RuntimeError('At least 2 GiB free disk required')
    arrays={}
    for role,key in [('B0','B0'),('R',f'R_n577_seed{seed}'),('L',f'L_n577_seed{seed}')]:
        path=scratch/(key+'.npy')
        if path.exists() and key!=label: arrays[role]=np.load(path,mmap_mode='r')
    target=np.lib.format.open_memmap(scratch/(label+'.npy'),mode='w+',dtype='float32',shape=(654,480,640)) if kept else None
    historic=old_folder(study,label); old_result=read(historic/'result.json')
    for n,h in old_result['files'].items(): assert sha(historic/n)==h
    with (historic/'per_image.csv').open(encoding='utf8') as f: old={x['sample_id']:x for x in csv.DictReader(f)}
    previews=np.load(historic/'fixed_predictions.npz')
    pack=OnlinePack(frozen['test_ids']); pipe=None; holder={}; handle=None
    rows=[]; overlap=[]; parent_rows=[]; jbase_rows=[]; checks=[]
    started=time.perf_counter()
    try:
        basecfg=load(ROOT)
        if method=='B0': pipe=Pipeline(ROOT,basecfg,'B0',seed)
        else:
            state=torch.load(study/'runs'/label/'best.pt',map_location='cpu',weights_only=False)['pipeline']
            if method=='R': pipe=LiveResidual(basecfg,seed,state)
            else:
                pipe=Pipeline(ROOT,basecfg,method,seed,state if method=='S' else None)
                pipe.restore(state)
                if pipe.refiner: pipe.refiner.eval()
                pipe.trace=method in ('J','S')
            del state
        if method in ('R','S','J'):
            ref=pipe.ref.refiner if method=='R' else pipe.refiner
            def capture(module,args,value): holder['native']=value.detach()
            handle=ref.register_forward_hook(capture)
        buffers=pipe.buffers(); torch.cuda.reset_peak_memory_stats()
        for i,index in enumerate(frozen['test_ids']):
            with torch.inference_mode():
                sample=pack.select(i); pred=pipe.predict(pack,[i])[0,0].cpu().numpy()
                assert np.isfinite(pred).all()
                native=holder.pop('native',None)
                delta=F.interpolate(native.float(),size=pred.shape,mode='bilinear',align_corners=False)[0,0].cpu().numpy() if native is not None else None
                branchbase=pipe.last_paths['depth'][0,0].detach().cpu().numpy() if method in ('S','J') else None
                if method in ('S','J'): pipe.last_paths.clear()
            scores=score_course_nyu(pred,sample.depth_m)
            diffs={k:abs(scores[k]-float(old[sample.sample_id][k])) for k in ('abs_rel','rmse_m','delta1')}
            assert max(diffs.values())<2e-6,(label,sample.sample_id,diffs)
            check=dict(sample_id=sample.sample_id,**diffs)
            if str(index+1) in previews:
                check['fixed_max_depth_difference_m']=float(np.max(np.abs(pred-previews[str(index+1)])))
                assert check['fixed_max_depth_difference_m']<1e-4
            checks.append(check)
            if target is not None: target[i]=pred
            mask=pack['mask'][i]; band=pack['band'][i]; truth=sample.depth_m
            before=None
            if method in ('R','S','J'):
                before=arrays['B0'][i] if method=='R' else branchbase
                reconstructed=np.maximum(before+delta,.001)
                assert np.max(np.abs(pred-reconstructed))<2e-6
                if method=='S':
                    assert np.max(np.abs(before-arrays['L'][i]))<1e-4,'S parent differs from matching L'
                for record in region_diagnostics(before,pred,delta,truth,mask,band,cfg):
                    rows.append(dict(sample_id=sample.sample_id,scene=sample.scene,method=method,seed=seed,**record))
                if method=='J':
                    jbase_rows.append(score_image(before,pack,i))
                if method=='S':
                    lg=gain_map(arrays['B0'][i],before,truth); sg=gain_map(before,pred,truth)
                    for category,selected in [('L_improved',mask&(lg>cfg['gain_epsilon_absrel'])),('L_not_improved',mask&(lg<=cfg['gain_epsilon_absrel']))]:
                        parent_rows.append(dict(sample_id=sample.sample_id,scene=sample.scene,seed=seed,category=category,pixels=int(selected.sum()),
                            added_gain=float(sg[selected].mean()) if selected.any() else None,
                            gain_contribution=float(sg[selected].sum()/mask.sum())))
            if method=='L':
                for record in overlap_diagnostics(arrays['B0'][i],arrays['R'][i],pred,truth,mask,band,cfg):
                    overlap.append(dict(sample_id=sample.sample_id,scene=sample.scene,seed=seed,**record))
            if index+1 in cfg['fixed_visual_ids']:
                values=dict(prediction=pred,rgb=sample.rgb,truth=truth,mask=mask,band=band)
                if delta is not None: values.update(before=before,delta_native=native[0,0].float().cpu().numpy(),delta=delta)
                np.savez_compressed(destination/f'{sample.sample_id}.npz',**values)
            if (i+1)%100==0 or i==653:
                print(f'{label} {i+1}/654, {time.perf_counter()-started:.1f}s',flush=True)
        after=pipe.buffers(); assert buffers.keys()==after.keys() and all(torch.equal(v,after[k]) for k,v in buffers.items())
        for n,table in [('regions.csv',rows),('overlap.csv',overlap),('parent_regions.csv',parent_rows),('joint_base_metrics.csv',jbase_rows),('reproduction.csv',checks)]:
            if table: write_csv(destination/n,table)
        if target is not None: target.flush()
        write_json(done,dict(label=label,images=654,at=now(),elapsed_seconds=time.perf_counter()-started,
            peak_allocated_mib=torch.cuda.max_memory_allocated()/2**20,buffers_unchanged=True,
            files={p.name:sha(p) for p in destination.iterdir() if p.is_file() and p.name!='complete.json'}))
    finally:
        if handle:handle.remove()
        if pipe:pipe.close()
        pack.close();previews.close()
        if target is not None:target._mmap.close()
        for a in arrays.values():a._mmap.close()
        del pipe;gc.collect();torch.cuda.empty_cache()


def infer(cfg,out,study,config_path=CONFIG):
    frozen=initialize(cfg,out,study,config_path);scratch=out/'scratch';scratch.mkdir(exist_ok=True)
    with study_lock(study/'gpu_worker'):
        run_pass('B0',cfg,out,study,frozen,scratch)
        for seed in cfg['seeds']:
            for method in cfg['methods']:run_pass(f'{method}_n577_seed{seed}',cfg,out,study,frozen,scratch)
            # Only this diagnostic's completed scratch arrays may be deleted.
            for method in ('R','L'):
                path=(scratch/f'{method}_n577_seed{seed}.npy').resolve()
                assert path.parent==scratch.resolve()
                path.unlink(missing_ok=True)
    write_json(out/'inference_complete.json',dict(at=now(),passes=13,images_per_pass=654,identity_sha256=sha(out/'identity.json')))


def load_csv(path):
    with path.open(encoding='utf8') as f: rows=list(csv.DictReader(f))
    for r in rows:
        for k,v in r.items():
            if k not in ('sample_id','scene','method','region','category'):r[k]=float(v) if v else None
    return rows


def summarize(cfg,out,study):
    assert (out/'inference_complete.json').exists()
    tables=[];overlaps=[];parents=[];joint=[]
    for seed in cfg['seeds']:
        for method in ('R','S','J'):
            folder=out/'runs'/f'{method}_n577_seed{seed}'
            table=load_csv(folder/'regions.csv')
            assert len(table)==654*3
            for region in ('all','boundary','interior'):
                rows=[r for r in table if r['region']==region]
                keys=[k for k,v in rows[0].items() if isinstance(v,(int,float)) and k!='seed']
                if 'highpass_rms_ratio' not in keys: keys.append('highpass_rms_ratio')
                record=dict(method=method,seed=seed,region=region,images=len(rows))
                for key in keys:
                    values=[r[key] for r in rows if r[key] is not None]
                    record[key]=float(np.mean(values)) if values else None
                record['highpass_contributing_images']=sum(r['highpass_rms_ratio'] is not None for r in rows)
                tables.append(record)
            if method=='S':
                rows=load_csv(folder/'parent_regions.csv')
                for category in ('L_improved','L_not_improved'):
                    selected=[r for r in rows if r['category']==category]
                    parents.append(dict(seed=seed,category=category,added_gain=float(np.mean([r['added_gain'] for r in selected if r['added_gain'] is not None])),
                        gain_contribution=float(np.mean([r['gain_contribution'] for r in selected]))))
            if method=='J':
                rows=load_csv(folder/'joint_base_metrics.csv')
                original=read(old_folder(study,f'J_n577_seed{seed}')/'metrics.json')
                for metric in ('abs_rel','rmse_m','delta1','boundary_f1','boundary_band_abs_rel'):
                    base=float(np.mean([r[metric] for r in rows]))
                    joint.append(dict(seed=seed,metric=metric,without_branch=base,with_branch=original[metric],with_minus_without=original[metric]-base))
        rows=load_csv(out/'runs'/f'L_n577_seed{seed}'/'overlap.csv')
        for region in ('all','boundary','interior'):
            selected=[r for r in rows if r['region']==region]
            sums={k:sum(r[k] for r in selected) for k in ('pixels','both','union','r_improved','l_improved','r_only','l_only','neither')}
            overlaps.append(dict(seed=seed,region=region,**sums,
                jaccard=sums['both']/sums['union'],l_given_r=sums['both']/sums['r_improved'],r_given_l=sums['both']/sums['l_improved']))
    write_csv(out/'region_summary_per_seed.csv',tables);write_csv(out/'overlap_summary_per_seed.csv',overlaps)
    write_csv(out/'parent_summary_per_seed.csv',parents);write_csv(out/'joint_branch_per_seed.csv',joint)
    groups=[]
    for method in ('R','S','J'):
        for region in ('all','boundary','interior'):
            selected=[r for r in tables if r['method']==method and r['region']==region];stats={}
            for k in selected[0]:
                if k in ('method','region','seed'):continue
                values=[r[k] for r in selected if r[k] is not None]
                stats[k]=dict(mean=float(np.mean(values)) if values else None,sd=float(np.std(values,ddof=1)) if len(values)>1 else None,n=len(values))
            groups.append(dict(method=method,region=region,statistics=stats))
    write_json(out/'summary.json',dict(at=now(),scope=cfg['scope'],groups=groups,
        overlap=overlaps,parent=parents,joint_branch=joint,
        aggregation='Per-image means followed by equal three-seed mean/SD; overlap conditional rates pool pixels within each seed. Zero-delta roughness is undefined, not zero.'))
    render(cfg,out)


def render(cfg,out):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    plt.rcParams.update({'font.size':9})
    destination=out/'visualizations';destination.mkdir(exist_ok=True)
    seed=cfg['visual_seed']
    for sample in cfg['fixed_visual_ids']:
        title=f'nyuv2_{sample:04d}'
        files={method:np.load(out/'runs'/f'{method}_n577_seed{seed}'/(title+'.npz')) for method in ('R','S','J')}
        fig,axes=plt.subplots(3,6,figsize=(17,7.3),layout='constrained')
        for row,method in enumerate(('R','S','J')):
            p=files[method];before=p['before'];after=p['prediction'];mask=p['mask']
            axes[row,0].imshow(p['rgb']);axes[row,0].set_title(method+' | RGB')
            for col,values,label in [(1,p['truth'],'GT'),(2,before,'Before'),(3,after,'After')]:
                im=axes[row,col].imshow(values,vmin=0,vmax=10,cmap='viridis');axes[row,col].set_title(label+' [0-10 m]')
            im=axes[row,4].imshow(p['delta'],vmin=-cfg['correction_display_limit_m'],vmax=cfg['correction_display_limit_m'],cmap='coolwarm')
            axes[row,4].set_title('Raw correction [m]')
            g=gain_map(before,after,p['truth'])
            gi=axes[row,5].imshow(np.ma.array(g,mask=~mask),vmin=-cfg['gain_display_limit_absrel'],vmax=cfg['gain_display_limit_absrel'],cmap='PiYG')
            axes[row,5].set_title(f'AbsRel gain: {g[mask].mean():+.4f}')
        fig.colorbar(im,ax=axes[:,4].tolist(),shrink=.7,label='Blue: nearer; red: farther')
        fig.colorbar(gi,ax=axes[:,5].tolist(),shrink=.7,label='Green: improves; magenta: worsens')
        for ax in axes.flat:ax.axis('off')
        fig.suptitle(f'{title} | n=577, seed {seed}, frozen validation-best | R before=B0; S before=L parent; J before=its own adapted base')
        fig.savefig(destination/(title+'.png'),dpi=160);plt.close(fig)
        for p in files.values():p.close()
    # All fixed examples, the same seed, and all residual routes in one report panel.
    fig,axes=plt.subplots(3,7,figsize=(15,6.1),layout='constrained')
    for row,sample in enumerate(cfg['fixed_visual_ids']):
        for j,method in enumerate(('R','S','J')):
            with np.load(out/'runs'/f'{method}_n577_seed{seed}'/f'nyuv2_{sample:04d}.npz') as p:
                if j==0:
                    axes[row,0].imshow(p['rgb']);axes[row,0].set_ylabel(f'{sample:04d}')
                di=axes[row,1+2*j].imshow(p['delta'],vmin=-.5,vmax=.5,cmap='coolwarm')
                g=gain_map(p['before'],p['prediction'],p['truth'])
                gi=axes[row,2+2*j].imshow(np.ma.array(g,mask=~p['mask']),vmin=-.15,vmax=.15,cmap='PiYG')
                if row==0:
                    axes[row,1+2*j].set_title(method+' correction [m]');axes[row,2+2*j].set_title(method+' AbsRel gain')
        for ax in axes[row]:ax.set_xticks([]);ax.set_yticks([])
    axes[0,0].set_title('RGB / fixed ID')
    fig.colorbar(di,ax=axes[:,[1,3,5]].ravel().tolist(),shrink=.6,orientation='horizontal',pad=.025,label='Correction: nearer (-) / farther (+), meters')
    fig.colorbar(gi,ax=axes[:,[2,4,6]].ravel().tolist(),shrink=.6,orientation='horizontal',pad=.025,label='Error gain: worse (-) / better (+)')
    fig.savefig(destination/'report_corrections.png',dpi=200);plt.close(fig)


def clean(out):
    assert (out/'summary.json').exists() and (out/'inference_complete.json').exists()
    scratch=(out/'scratch').resolve()
    for p in scratch.glob('*.npy'):
        assert p.resolve().parent==scratch and (p.stem=='B0' or p.stem.startswith(('R_n577_seed','L_n577_seed')))
        p.unlink()


def arguments(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('phase',choices=['preflight','infer','summarize','clean'])
    parser.add_argument('--config',type=Path,default=CONFIG,help='Diagnostic JSON; paths are relative to the repository root')
    parser.add_argument('--study',type=Path,help='Completed sample-efficiency study to inspect')
    parser.add_argument('--output',type=Path,help='Separate diagnostic output directory; pass the same path to all phases')
    args=parser.parse_args(argv)
    args.config=(ROOT/args.config).resolve()
    cfg=read(args.config)
    if args.study is not None:cfg['study']=args.study.as_posix()
    if args.output is not None:cfg['output']=args.output.as_posix()
    if (cfg['count']!=577 or cfg['checkpoint']!='best' or cfg['methods']!=['R','L','S','J']
            or cfg['seeds']!=[320112,320113,320114]):
        parser.error('This diagnostic requires n=577 best checkpoints, methods R/L/S/J and seeds 320112/320113/320114')
    out=(ROOT/cfg['output']).resolve();study=(ROOT/cfg['study']).resolve()
    if out==study or out.is_relative_to(study) or study.is_relative_to(out):
        parser.error('--output must be separate from the training/test study')
    return args,cfg,out,study


def main():
    args,cfg,out,study=arguments()
    if args.phase=='preflight':
        initialize(cfg,out,study,args.config,create_identity=False)
        print('PASS: sources, checkpoints and output identity; no inference or output writes')
    elif args.phase=='infer':infer(cfg,out,study,args.config)
    elif args.phase=='summarize':
        assert (out/'identity.json').is_file(), 'Run infer in this output directory first'
        initialize(cfg,out,study,args.config,create_identity=False)
        summarize(cfg,out,study)
    else:clean(out)


if __name__=='__main__':main()
