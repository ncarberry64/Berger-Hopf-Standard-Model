"""Training-selected restrained amplitude/phase calibration sensitivity."""
from pathlib import Path
import argparse,json,time
import numpy as np
from solver import prepare,fit,_fit_once,_metrics
from run_baseline import clean
HERE=Path(__file__).resolve().parent

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--prefix',default='AMPLITUDE_SENSITIVITY');ap.add_argument('--outer',type=int,default=10);ap.add_argument('--bounds',type=float,nargs=2,default=[.5,2.]);ap.add_argument('--prior-fixed',type=float);ap.add_argument('--baseline-prefix',default='BASELINE');ap.add_argument('--tolerance',type=float,default=1e-6);args=ap.parse_args()
    started=time.time();data=dict(np.load(HERE/f'{args.baseline_prefix}_DATA.npz'));base=json.loads((HERE/f'{args.baseline_prefix}_SUMMARY.json').read_text())
    protocol=dict(base['fixed_protocol'],gain_family='restrained_amplitude_phase',gain_amplitudes_fixed=None,
      amplitude_bounds=args.bounds,amplitude_prior_reference_flux_jy=.5,amplitude_prior_strength=1.,outer_iterations=args.outer,convergence_relative_tolerance=args.tolerance,
      amplitude_prior_interpretation='Assumed bounded sensitivity family with fixed .5-Jy reference scale, not measured amplitude uncertainty',
      regularization_scale_override=base['regularization_scale'])
    context=prepare(data,protocol);scores=[]
    for prior in ([args.prior_fixed] if args.prior_fixed is not None else [.001,.01,.1,1.,10.]):
        context['protocol']['amplitude_prior_strength']=prior
        candidate=_fit_once(data,context,context['masks']['training'],base['chosen_lambda'],20261204)
        metric=_metrics(data,candidate,context['masks']['tuning_baselines'])
        scores.append(dict(amplitude_prior_strength=prior,iterations=len(candidate['trace']),**metric))
        print(json.dumps({'stage':'amplitude_prior_cv',**scores[-1]}),flush=True)
    selected=min(scores,key=lambda r:r['weighted_mse'])['amplitude_prior_strength']
    protocol['amplitude_prior_strength']=selected
    result=fit(data,protocol,20261204,prepared=context)
    np.savez(HERE/f'{args.prefix}_FIT.npz',**{k:v for k,v in result.items() if isinstance(v,np.ndarray)})
    summary={k:v for k,v in result.items() if not isinstance(v,np.ndarray)}
    summary.update(amplitude_prior_selection=scores,baseline_data_path=str(HERE/f'{args.baseline_prefix}_DATA.npz'),elapsed_seconds=time.time()-started,
       source_image_flux={image:float(sum(c for c,b in zip(result['source_amplitudes'],result['basis']) if b['image']==image)) for image in ['A1','A2','B','C']})
    (HERE/f'{args.prefix}_SUMMARY.json').write_text(json.dumps(clean(summary),indent=2)+'\n')
    print(json.dumps(clean({k:summary[k] for k in ['amplitude_diagnostics','source_image_flux','validation_metrics','elapsed_seconds']}),indent=2),flush=True)

if __name__=='__main__':main()
