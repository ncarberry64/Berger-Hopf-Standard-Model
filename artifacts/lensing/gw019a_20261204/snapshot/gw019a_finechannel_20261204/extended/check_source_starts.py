"""Counterpart-blind nonlinear sensitivity to published-only sky initialization."""
from pathlib import Path
import argparse,json,time
import numpy as np
from solver import prepare,fit
from run_baseline import clean
HERE=Path(__file__).resolve().parent

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--baseline-prefix',default='CONVERGED');ap.add_argument('--prefix',default='SOURCE_START');args=ap.parse_args()
    started=time.time();data=dict(np.load(HERE/f'{args.baseline_prefix}_DATA.npz'));base=json.loads((HERE/f'{args.baseline_prefix}_SUMMARY.json').read_text())
    protocol=dict(base['fixed_protocol'],regularization_scale_override=base['regularization_scale'])
    context=prepare(data,protocol);basis=context['basis'];flux=dict(A1=.4,A2=.32,B=.13,C=.05)
    results=[dict(name='compact_I_canonical',objective=base['trace'][-1]['penalized_objective'],iterations=len(base['trace']),
      image_flux=base['source_image_flux'],validation_metrics=base['validation_metrics'])]
    for label,width in [('I_width4mas',4.),('I_width12mas',12.),('distributed_published_supports',None)]:
        c=np.zeros(len(basis))
        for image in flux:
            indices=[i for i,b in enumerate(basis) if b['image']==image and (width is None or (b['anchor']=='I' and b['sigma_major_mas']==width))]
            c[indices]=flux[image]/len(indices)
        p=dict(protocol,initial_source_amplitudes=c.tolist())
        result=fit(data,p,20261204,prepared=context)
        record=dict(name=label,objective=result['trace'][-1]['penalized_objective'],iterations=len(result['trace']),
          image_flux={image:float(sum(v for v,b in zip(result['source_amplitudes'],basis) if b['image']==image)) for image in flux},
          validation_metrics=result['validation_metrics'])
        results.append(record)
        np.savez(HERE/f'{args.prefix}_{label}_FIT.npz',**{k:v for k,v in result.items() if isinstance(v,np.ndarray)})
        (HERE/f'{args.prefix}_{label}_SUMMARY.json').write_text(json.dumps(clean({k:v for k,v in result.items() if not isinstance(v,np.ndarray)}),indent=2)+'\n')
        print(json.dumps(record),flush=True)
    out={'scope':'Fixed published-only source starts; no counterpart coordinates or held-out scores used to choose minimum',
      'selection':'Minimum development penalized objective at frozen training-selected lambda and penalty scale',
      'lowest_development_objective_start':min(results,key=lambda r:r['objective'])['name'],'results':results,'elapsed_seconds':time.time()-started}
    (HERE/f'{args.prefix}_SENSITIVITY.json').write_text(json.dumps(out,indent=2)+'\n')

if __name__=='__main__':main()
