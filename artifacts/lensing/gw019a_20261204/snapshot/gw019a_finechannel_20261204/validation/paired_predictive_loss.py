"""Paired held-out loss, conditional on fixed fitted gain+sky models.

Bootstrap whole scans and whole baselines separately. Never refits models,
changes data/weights, selects counterpart positions, or claims detection sigma.
"""
from pathlib import Path
import argparse,hashlib,json,time
import numpy as np
HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def split_masks(data,protocol):
    a=np.asarray(data['ant1'],int);b=np.asarray(data['ant2'],int)
    code=(17*np.minimum(a,b)+31*np.maximum(a,b))%protocol['baseline_modulus']
    _,rank=np.unique(data['scan_id'],return_inverse=True)
    held=rank%protocol['held_scan_modulus']==protocol['held_scan_residue']
    tune=(~held)&(code==protocol['tuning_baseline_residue'])
    test=(~held)&(code==protocol['test_baseline_residue'])
    return {'training':(~held)&~tune&~test,'tuning_baselines':tune,'test_baselines':test,'test_scans':held}
def load_model(name,path,metrics,data,masks):
    model=dict(np.load(path));n=len(data['vis'])
    for key in ['model','gain_factors','corrected_vis','valid_sample_gains']:
        assert model[key].shape==(n,),f'{name}: {key} shape mismatch'
    assert np.max(abs(abs(model['gain_factors'])-1))<1e-8,f'{name}: phase-only expected'
    forward=model['gain_factors']*model['model']
    residual=data['vis']-forward
    corrected_check=np.max(abs(model['corrected_vis']*model['gain_factors']-data['vis']))
    assert corrected_check<1e-7,f'{name}: stored corrected data are not this observed input'
    checks={}
    for split,mask in masks.items():
        used=mask&model['valid_sample_gains'];w=data['weight'][used]
        mse=float(w@abs(residual[used])**2/w.sum())
        expected=metrics[split]
        assert int(mask.sum())==expected['requested_samples'],f'{name}/{split}: requested count mismatch'
        assert int(used.sum())==expected['evaluated_samples'],f'{name}/{split}: valid count mismatch'
        assert np.isclose(mse,expected['weighted_mse'],rtol=2e-10,atol=1e-12),f'{name}/{split}: saved MSE mismatch'
        checks[split]={'requested_samples':int(mask.sum()),'evaluated_samples':int(used.sum()),'recomputed_MSE':mse,'saved_MSE':expected['weighted_mse']}
    return {'name':name,'path':str(path),'arrays':model,'residual_power':abs(residual)**2,
            'checks':checks,'corrected_data_forward_max_error':float(corrected_check),'sha256':sha(path)}
def block_bootstrap(weights,loss0,loss1,groups,repetitions,seed):
    unique,inverse=np.unique(groups,return_inverse=True);g=len(unique)
    sw=np.bincount(inverse,weights=weights);s0=np.bincount(inverse,weights=weights*loss0);s1=np.bincount(inverse,weights=weights*loss1)
    count=np.bincount(inverse);difference=s1-s0;rng=np.random.default_rng(seed)
    draws=[];fraction=[]
    for start in range(0,repetitions,500):
        select=rng.integers(0,g,size=(min(500,repetitions-start),g))
        num=difference[select].sum(axis=1);den=sw[select].sum(axis=1)
        draws.extend(num/den);fraction.extend(num/s0[select].sum(axis=1))
    draws=np.array(draws);fraction=np.array(fraction)
    block_effect=difference/sw
    leave_one_out=(difference.sum()-difference)/(sw.sum()-sw) if g>1 else np.array([np.nan])
    return {'blocks':g,'effective_blocks_by_weight':float(sw.sum()**2/(sw@sw)),
            'largest_block_weight_fraction':float(sw.max()/sw.sum()),'repetitions':repetitions,'seed':seed,
            'few_blocks_warning':bool(g<10),
            'few_blocks_interpretation':'Fewer than10 blocks is a descriptive caution threshold, not a universal validity boundary; a two-block percentile range is not a defensible generalization confidence interval.' if g<10 else None,
            'delta_MSE_percentile_interval95':np.quantile(draws,[.025,.975]).tolist(),
            'delta_MSE_bootstrap_median':float(np.median(draws)),'delta_MSE_bootstrap_standard_deviation':float(draws.std(ddof=1)),
            'delta_fraction_reference_MSE_interval95':np.quantile(fraction,[.025,.975]).tolist(),
            'fraction_bootstrap_delta_below_zero_descriptive_not_pvalue':float(np.mean(draws<0)),
            'leave_one_block_out_delta_MSE_range':[float(np.nanmin(leave_one_out)),float(np.nanmax(leave_one_out))] if g>1 else None,
            'leave_one_block_out_fraction_delta_below_zero':float(np.mean(leave_one_out<0)) if g>1 else None,
            'block_table':[{'id':int(k),'samples':int(nn),'weight_sum':float(w),'reference_weighted_loss_sum':float(a),
                            'candidate_weighted_loss_sum':float(b),'delta_MSE_within_block':float(e)}
                           for k,nn,w,a,b,e in zip(unique,count,sw,s0,s1,block_effect)]}
def compare(reference,candidate,data,masks,repetitions,seed):
    records=[];a=np.asarray(data['ant1'],int);b=np.asarray(data['ant2'],int)
    # Human-readable one-based station pair encoding.
    baseline=(np.minimum(a,b)+1)*256+np.maximum(a,b)+1
    valid=reference['arrays']['valid_sample_gains']&candidate['arrays']['valid_sample_gains']
    valid&=np.isfinite(reference['residual_power'])&np.isfinite(candidate['residual_power'])&np.isfinite(data['weight'])&(data['weight']>0)
    for i,split in enumerate(['test_baselines','test_scans']):
        requested=masks[split];mask=requested&valid
        w=data['weight'][mask];l0=reference['residual_power'][mask];l1=candidate['residual_power'][mask]
        mse0=float(w@l0/w.sum());mse1=float(w@l1/w.sum());delta=float(w@(l1-l0)/w.sum())
        assert np.isclose(delta,mse1-mse0,rtol=1e-9,atol=1e-13)
        records.append({'split':split,'requested_samples':int(requested.sum()),'paired_evaluated_samples':int(mask.sum()),
                        'reference_valid_samples':int((requested&reference['arrays']['valid_sample_gains']).sum()),
                        'candidate_valid_samples':int((requested&candidate['arrays']['valid_sample_gains']).sum()),
                        'weight_sum':float(w.sum()),'reference_MSE':mse0,'candidate_MSE':mse1,
                        'delta_MSE_candidate_minus_reference':delta,'delta_fraction_reference_MSE':delta/mse0,
                        'scan_block_bootstrap':block_bootstrap(w,l0,l1,data['scan_id'][mask],repetitions,seed+2*i),
                        'baseline_block_bootstrap':block_bootstrap(w,l0,l1,baseline[mask],repetitions,seed+2*i+1)})
    return {'reference':reference['name'],'candidate':candidate['name'],'held_out':records}
def main():
    parser=argparse.ArgumentParser();parser.add_argument('--h0-prefix',default='BASELINE');parser.add_argument('--candidate',action='append')
    parser.add_argument('--output-prefix',default='BASELINE_IMPLEMENTATION_CHECK');parser.add_argument('--repetitions',type=int,default=20000)
    parser.add_argument('--role',default='Implementation check on early nonconverged fits; superseded by converged analysis')
    args=parser.parse_args();start=time.time();ext=ROOT/'extended'
    data_path=ext/(args.h0_prefix+'_DATA.npz');fit_path=ext/(args.h0_prefix+'_FIT.npz');summary_path=ext/(args.h0_prefix+'_SUMMARY.json')
    data=dict(np.load(data_path));summary=json.loads(summary_path.read_text());protocol=summary['fixed_protocol']
    assert protocol.get('gain_family','phase_only')=='phase_only'
    assert sha(data_path)==summary['data_sha256']
    masks=split_masks(data,protocol)
    h0=load_model('H0',fit_path,summary['validation_metrics'],data,masks);models=[h0];sources=[data_path,fit_path,summary_path]
    candidates=args.candidate or ['observed=injection/hypothesis','control120=injection/hypothesis_control120','control240=injection/hypothesis_control240']
    for item in candidates:
        name,folder=item.split('=',1);folder=Path(folder);folder=folder if folder.is_absolute() else ROOT/folder
        metrics_path=folder/'HYPOTHESIS_RECOVERY.json';j=json.loads(metrics_path.read_text());observed=next(c for c in j['cases'] if c['case']=='observed')
        path=folder/'OBSERVED_H1_FIT.npz';models.append(load_model(name,path,observed['validation_metrics'],data,masks));sources.extend([metrics_path,path])
    comparisons=[compare(h0,m,data,masks,args.repetitions,2026120400+i*20) for i,m in enumerate(models[1:])]
    observed=next((m for m in models if m['name']=='observed'),None)
    if observed:
        comparisons.extend(compare(m,observed,data,masks,args.repetitions,2026120600+i*20) for i,m in enumerate(models[1:]) if m is not observed)
    checks={m['name']:{k:v for k,v in m.items() if k not in ['arrays','residual_power','name']} for m in models}
    out={'role':args.role,'classification':'Conditional paired predictive-loss uncertainty, not physical detection significance',
         'metric':'Weighted squared complex residual in ORIGINAL calibrated visibility domain: V - gain_factor*sky_model',
         'effect_sign':'Negative candidate-minus-reference delta means lower predictive loss for candidate',
         'data_samples':len(data['vis']),'fixed_protocol':protocol,'checks':checks,'comparisons':comparisons,
         'resampling':'Whole held-out scans or whole held-out baselines, sampled with replacement separately; identical paired sample intersection and relative weights',
         'conditional_on_fitted_models':True,'gain_or_sky_refits_in_bootstrap':False,'physical_detection_claim':False,
         'caveats':['Intervals condition on fixed trained models and this explicit native-channel subset; they are not a refitted posterior.',
                    'Separate scan and baseline bootstraps are sensitivity estimates, not a crossed-cluster covariance correction; baselines share antennas and neighboring scans may correlate.',
                    'Small or weight-dominated block counts can make percentile intervals unstable.',
                    'Bootstrap fraction below zero is descriptive, not a detection p-value.',
                    'Model/regularization/start searches and cross-frequency q identification are not accounted for by these intervals.'],
         'input_sha256':{str(p):sha(p) for p in sources},'script_sha256':sha(Path(__file__)),'elapsed_seconds':time.time()-start}
    dest=HERE/(args.output_prefix+'.json');dest.write_text(json.dumps(out,indent=2)+'\n')
    compact=[]
    for c in comparisons:
        for r in c['held_out']:
            compact.append({'reference':c['reference'],'candidate':c['candidate'],'split':r['split'],'samples':r['paired_evaluated_samples'],
                            'delta':r['delta_MSE_candidate_minus_reference'],'fraction':r['delta_fraction_reference_MSE'],
                            'scan95':r['scan_block_bootstrap']['delta_MSE_percentile_interval95'],
                            'baseline95':r['baseline_block_bootstrap']['delta_MSE_percentile_interval95'],
                            'scan_blocks':r['scan_block_bootstrap']['blocks'],'baseline_blocks':r['baseline_block_bootstrap']['blocks']})
    print(json.dumps({'output':str(dest),'results':compact,'elapsed_seconds':out['elapsed_seconds']},indent=2))
if __name__=='__main__':main()
