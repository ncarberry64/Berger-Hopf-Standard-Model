"""Known-source handedness control using antenna-phase-invariant triangles.

Native channels are averaged within each original 1-second/IF/baseline cell,
using identical weights for the observed visibility and each exact-channel
sky prediction. Antenna phases cancel if constant within that IF/cell. This
diagnostic does not assign thermal significance to nonlinear noisy phases.
"""
from pathlib import Path
from itertools import combinations
import json,time
import numpy as np
from data_adapter import flatten_chunk
from solver import design_matrix
HERE=Path(__file__).resolve().parent

def main():
    started=time.time();summaries=[];fits=[]
    for prefix in ['CONVERGED','HANDEDNESS_CONJUGATED']:
        summaries.append(json.loads((HERE/f'{prefix}_SUMMARY.json').read_text()))
        fits.append(dict(np.load(HERE/f'{prefix}_FIT.npz')))
    paths=json.loads((HERE/'BASELINE_CHUNKS.json').read_text())[:3]
    errors=[[],[]];weights=[];origamp=[]
    for path in paths:
        data=flatten_chunk(path);n=len(data['vis']);models=np.empty((n,2),complex)
        for start in range(0,n,80000):
            d={k:v[start:start+80000] for k,v in data.items()}
            matrix=design_matrix(d,summaries[0]['basis'],summaries[0]['fixed_protocol'])
            models[start:start+len(d['vis'])]=matrix@np.column_stack([r['source_amplitudes'] for r in fits])
        lo=np.minimum(data['ant1'],data['ant2']);hi=np.maximum(data['ant1'],data['ant2'])
        reverse=data['ant1']>data['ant2']
        vis=np.where(reverse,data['vis'].conj(),data['vis']);models=np.where(reverse[:,None],models.conj(),models)
        # 1-ms index only merges floating-point representations of the same
        # recorded second; no temporal averaging across integrations.
        t=np.rint(data['time_s']*1000).astype(np.int64)
        key=((t*8+data['if_id'])*32+lo)*32+hi
        order=np.argsort(key);key=key[order]
        begins=np.r_[0,np.flatnonzero(np.diff(key))+1]
        unique=key[begins];w=data['weight'][order]
        weight=np.add.reduceat(w,begins)
        visibility=np.add.reduceat(w*vis[order],begins)/weight
        model=np.add.reduceat(w[:,None]*models[order],begins,axis=0)/weight[:,None]
        groups=unique//1024;a=(unique//32)%32;b=unique%32
        split=np.r_[0,np.flatnonzero(np.diff(groups))+1,len(groups)]
        for begin,end in zip(split[:-1],split[1:]):
            mapping={(int(a[k]),int(b[k])):k for k in range(begin,end)}
            ants=sorted(set(a[begin:end])|set(b[begin:end]))
            for ant1,ant2,ant3 in combinations(ants,3):
                keys=[(ant1,ant2),(ant2,ant3),(ant1,ant3)]
                if any(k not in mapping for k in keys):continue
                ia,ib,ic=[mapping[k] for k in keys]
                observed=visibility[ia]*visibility[ib]*visibility[ic].conjugate()
                predicted=model[ia]*model[ib]*model[ic].conjugate()
                if abs(observed)==0 or np.any(abs(predicted)==0):continue
                errors[0].append(float(np.angle(observed*predicted[0].conjugate())))
                errors[1].append(float(np.angle(observed.conjugate()*predicted[1].conjugate())))
                weights.append(float(1/(1/weight[ia]+1/weight[ib]+1/weight[ic])))
                origamp.append(float(abs(observed)))
    weight=np.array(weights);errors=np.array(errors);threshold=np.quantile(weight,.75)
    results={}
    for label,mask in [('all_complete_triangles',np.ones(len(weight),bool)),('top_relative_weight_quartile',weight>=threshold)]:
        results[label]={}
        for k,name in enumerate(['original_AIPS_visibility','conjugated_visibility_diagnostic']):
            e=errors[k,mask];w=weight[mask]
            results[label][name]={'triangles':len(e),'absolute_closure_residual_degrees_quantiles':np.quantile(abs(np.rad2deg(e)),[.1,.5,.9]).tolist(),
              'mean_one_minus_cos_error':float(np.mean(1-np.cos(e))),
              'relative_weighted_one_minus_cos_error':float(np.sum(w*(1-np.cos(e)))/w.sum())}
    report={'scope':'Counterpart-blind handedness check on first three native V2 chunks, exact-channel sky prediction, 1-second/IF frequency averaging',
      'chunk_paths':paths,'convention_altered':'Conjugated Stokes I only; uvw and all instrumental response metadata deliberately unchanged',
      'relative_weight':'Harmonic of three aggregated visibility weights, common to both cases; not calibrated closure-phase variance',
      'limitations':['Thermal closure bias is not removed; no p-value or significance claim','Phase cancellation assumes antenna residual phase is constant within an IF and one integration','Triangle errors are correlated; triangulated count is not independent sample count','Physical convention must come from archive/software provenance, not lowest diagnostic loss'],
      'results':results,'elapsed_seconds':time.time()-started}
    (HERE/'HANDEDNESS_CLOSURE_DIAGNOSTIC.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2))

if __name__=='__main__':main()
