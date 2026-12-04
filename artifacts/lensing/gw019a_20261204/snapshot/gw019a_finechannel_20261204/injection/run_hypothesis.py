"""Include frozen counterpart positions in the sky hypothesis during calibration.

The H0-only injection test can absorb bright additions into gains. This
complementary test permits counterpart amplitudes while keeping their
positions fixed, and checks prediction on held-out data. It is not a proof
of the physical q assignment or a significance test by itself.
"""
from pathlib import Path
import argparse, copy, json, sys, time
import numpy as np
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'extended'))
import solver
from response import compact_response
from run_recovery import load_targets, serializable


def hypothesis_context(data, protocol, base, targets):
    context=solver.prepare(data,protocol)
    p=len(context['basis'])
    t=np.column_stack([compact_response(data,r['position'],averaging_center_arcsec=protocol['averaging_center_arcsec']) for r in targets])
    extra=[dict(image=r['image'],anchor='frozen-ordinary',kind='counterpart_hypothesis',
                position_arcsec=r['position'],covariance_mas2=[[0.,0.],[0.,0.]],sigma_major_mas=0.,axis_ratio=1.) for r in targets]
    connected,_=solver._connected_training(data,context,context['masks']['training']|context['masks']['tuning_baselines'])
    h=solver._normal(context['matrix'],data['weight'],connected)
    fixed_scale=float(np.trace(h)/np.trace(context['penalty']))
    new_penalty=np.zeros((p+len(extra),p+len(extra)));new_penalty[:p,:p]=context['penalty']
    context['basis']=context['basis']+extra
    context['matrix']=np.column_stack((context['matrix'],t))
    context['penalty']=new_penalty
    context['normal_cache']={}
    return context,t,fixed_scale


def fit_hypothesis(data, context, protocol, base, expected, scale, seed):
    trials=[];best=None
    for fraction in [0.,.1,1.]:
        fixed=copy.deepcopy(protocol)
        fixed['initial_source_amplitudes']=np.r_[base['source_amplitudes'],fraction*expected].tolist()
        fixed['regularization_scale_override']=scale
        result=solver.fit(data,fixed,seed,prepared=context)
        # Choose the numerical start by the development objective, never by
        # test-baseline/test-scan scores or by proximity to injected truth.
        mask=context['masks']['training']|context['masks']['tuning_baselines']
        mask,_=solver._connected_training(data,context,mask)
        w=data['weight'][mask]
        residual=result['corrected_vis'][mask]-result['model'][mask]
        objective=float(w@np.abs(residual)**2/w.sum()+protocol['selected_lambda']*scale*(result['source_amplitudes']@context['penalty']@result['source_amplitudes']))
        trials.append(dict(initial_fraction=fraction,development_objective=objective,
                           amplitudes=result['source_amplitudes'][-3:].tolist(),validation_metrics=result['validation_metrics']))
        if best is None or objective<best[0]:best=(objective,result)
    return best[1],trials


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--data',default=str(HERE.parent/'extended/BASELINE_DATA.npz'))
    ap.add_argument('--baseline',default=str(HERE.parent/'extended/BASELINE_FIT.npz'))
    ap.add_argument('--summary',default=str(HERE.parent/'extended/BASELINE_SUMMARY.json'))
    ap.add_argument('--output',default=str(HERE/'hypothesis'))
    ap.add_argument('--synthetic',action='store_true')
    ap.add_argument('--control-rotation',type=int,choices=[120,240])
    ap.add_argument('--observed-only',action='store_true')
    ap.add_argument('--flux-reference',help='Frozen RUN_CONFIGURATION.json for identical nonzero injection amplitudes across calibration variants.')
    args=ap.parse_args();out=Path(args.output);out.mkdir(parents=True,exist_ok=True)
    start=time.time();data=dict(np.load(args.data));base=dict(np.load(args.baseline));summary=json.loads(Path(args.summary).read_text())
    protocol=copy.deepcopy(summary['fixed_protocol']);protocol['selected_lambda']=summary['chosen_lambda']
    protocol['no_counterpart_inputs']=False
    protocol['sky_basis_scope']='Published extended-source basis plus three frozen-position compact counterpart hypotheses; amplitudes free.'
    if protocol.get('gain_family','phase_only') != 'phase_only':
        raise ValueError('The development objective here is valid for phase-only gains; amplitude-family testing must include gain-dependent variance and gain prior.')
    seed=summary.get('initialization_seed',20261204)
    _,all_targets,_=load_targets()
    targets=all_targets[:3] if args.control_rotation is None else [r for r in all_targets if r['label'].endswith(str(args.control_rotation))]
    context,t,scale=hypothesis_context(data,protocol,base,targets)
    core={image:float(sum(a for atom,a in zip(context['basis'][:-3],base['source_amplitudes']) if atom['image']==image and atom['anchor']=='I' and atom['kind']=='published_component')) for image in ['A1','A2','C']}
    if args.flux_reference:
        reference=json.loads(Path(args.flux_reference).read_text())['fitted_I_core_flux_reference']
        core={image:reference[image] for image in ['A1','A2','C']}
    if any(v<=0 for v in core.values()):
        raise ValueError('A fitted I-anchor is zero; use an explicit frozen positive --flux-reference for meaningful injections and initialization controls.')
    expected=np.array([core[r['image']]*r['ratio'] for r in targets])
    records=[];baseline_h1=None
    cases=[('observed',np.zeros(3)),('all_0p07',.07*expected),('all_0p35',.35*expected),('all_1p0',expected)]
    if args.observed_only:cases=cases[:1]
    for label,injected in cases:
        altered=dict(data);altered['vis']=data['vis']+base['gain_factors']*(t@injected)
        fitted,trials=fit_hypothesis(altered,context,protocol,base,expected,scale,seed)
        amplitudes=fitted['source_amplitudes'][-3:]
        if baseline_h1 is None:
            baseline_h1=amplitudes.copy()
            np.savez(out/'OBSERVED_H1_FIT.npz',**{k:fitted[k] for k in ['source_amplitudes','gains','gain_factors','corrected_vis','model','valid_sample_gains','bin_index','bin_time_s','bin_if']})
        delta=amplitudes-baseline_h1
        recovery=np.divide(delta,injected,out=np.full(3,np.nan),where=injected!=0)
        records.append(dict(case=label,input_fluxes=injected,amplitudes=amplitudes,recovered_fraction=recovery,
                            validation_metrics=fitted['validation_metrics'],initialization_trials=trials,
                            trace=fitted['trace'],elapsed_s=time.time()-start))
        result={'classification':'Counterpart-inclusive calibration hypothesis and injection diagnostic',
                'synthetic_fixture':args.synthetic,'explicit_subset_only':True,'counterpart_positions_refitted':False,
                'control_rotation_degrees':args.control_rotation,
                'q_identification_established':False,'calibrated_detection_significance':False,
                'counterpart_amplitudes_free':True,'prior_lens_prediction_modified':False,
                'core_flux_reference':core,'conditional_ratio_scaled_fluxes':expected,'targets':targets,
                'frozen_flux_reference_file':args.flux_reference,
                'model_selection':'Initialization selected by development objective only; fixed baseline regularization retained on extended nuisance sky; added compact hypothesis columns unpenalized.',
                'baseline_H0_validation_metrics':summary['validation_metrics'],'cases':records}
        (out/'HYPOTHESIS_RECOVERY.json').write_text(json.dumps(serializable(result),indent=2,allow_nan=False)+'\n')
        print(json.dumps(serializable({'case':label,'amplitudes':amplitudes,'recovery':recovery,'elapsed_s':time.time()-start})),flush=True)


if __name__=='__main__':main()
