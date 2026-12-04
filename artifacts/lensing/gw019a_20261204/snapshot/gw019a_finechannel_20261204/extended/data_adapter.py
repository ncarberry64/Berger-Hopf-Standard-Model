"""Flatten calibrated fine-channel chunks without spectral/time averaging."""
from pathlib import Path
import json
import numpy as np

def flatten_chunk(chunk,if_max=6,parallel_hand_amplitude_limit=10.):
    if isinstance(chunk,(str,Path)):chunk=dict(np.load(chunk))
    # Native noise propagation is scientifically distinct from AIPS SPLIT's
    # per-record compressed weight. Fail closed on obsolete V1 chunks.
    vis=chunk['vis_rrll'];weight=chunk['weights_noise_rrll']
    wr,wl=weight[...,0].astype(float),weight[...,1].astype(float)
    valid=(wr>0)&(wl>0)&np.isfinite(weight).all(axis=-1)&np.isfinite(vis).all(axis=-1)
    valid&=(abs(vis[...,0])<=parallel_hand_amplitude_limit)&(abs(vis[...,1])<=parallel_hand_amplitude_limit)
    shape=valid.shape
    valid&=(np.asarray(chunk['ant1'])!=np.asarray(chunk['ant2']))[:,None,None]
    valid&=(np.asarray(chunk['scan_id'])>=0)[:,None,None]
    valid[:,if_max:,:]=False
    rrll=(vis[...,0].astype(complex)+vis[...,1])/2
    combined=np.divide(4*wr*wl,wr+wl,out=np.zeros_like(wr),where=(wr+wl)>0)
    freqs=np.asarray(chunk['channel_frequency_hz'])
    uvw=np.asarray(chunk['uvw_seconds'])
    out={key:(uvw[:,axis,None,None]*freqs[None,:,:])[valid] for axis,key in enumerate(['u','v','w'])}
    out.update(vis=rrll[valid],weight=combined[valid],
               frequency_hz=np.broadcast_to(freqs[None,:,:],shape)[valid],
               channel_width_hz=np.full(int(valid.sum()),float(chunk['channel_width_hz'])),
               integration_s=np.broadcast_to(np.asarray(chunk['integration_seconds'])[:,None,None],shape)[valid])
    per_hand_shape=shape+(2,)
    out['instrument_delay_seconds']=np.broadcast_to(np.asarray(chunk['cl_delay_diff_seconds'])[:,:,None,:],per_hand_shape)[valid]
    out['instrument_rate_hz']=(np.broadcast_to(np.asarray(chunk['cl_rate_diff_seconds_per_second'])[:,:,None,:],per_hand_shape)*freqs[None,:,:,None])[valid]
    out['applied_rate_decorrelation_factor']=np.broadcast_to(np.asarray(chunk['rate_decorrelation_factor'])[:,:,None,:],per_hand_shape)[valid]
    for key in ['ant1','ant2','scan_id']:
        values=np.asarray(chunk[key],int)-(1 if key.startswith('ant') else 0)
        out[key]=np.broadcast_to(values[:,None,None],shape)[valid]
    times=(np.asarray(chunk['time_jd'])-2454624.5)*86400
    out['time_s']=np.broadcast_to(times[:,None,None],shape)[valid]
    out['if_id']=np.broadcast_to(np.arange(shape[1])[None,:,None],shape)[valid]
    out['channel_id']=np.broadcast_to(np.arange(shape[2])[None,None,:],shape)[valid]
    return out

def deterministic_subset(chunks,max_samples=300000,seed=20261204):
    """Bounded uniform reservoir over valid native samples, with explicit inventory.

    Not stratification by signal or image residual. Per-scan/IF/antenna coverage
    must be audited and subset-size stability checked before promotion.
    """
    rng=np.random.default_rng(seed);kept=None;priority=None;total=0;inventory=[]
    for path in chunks:
        d=flatten_chunk(path);n=len(d['vis']);total+=n
        if not n:continue
        p=rng.random(n);sel=np.argpartition(p,min(max_samples,n)-1)[:min(max_samples,n)]
        d={k:v[sel] for k,v in d.items()};p=p[sel]
        if kept is not None:
            d={k:np.concatenate([kept[k],v]) for k,v in d.items()};p=np.r_[priority,p]
        count=min(max_samples,len(p));choose=np.argpartition(p,count-1)[:count]
        kept={k:v[choose] for k,v in d.items()};priority=p[choose]
        inventory.append({'path':str(path),'valid_native_samples':n})
    if kept is None:raise ValueError('No valid data')
    order=np.lexsort((kept['channel_id'],kept['if_id'],kept['ant2'],kept['ant1'],kept['time_s']))
    kept={k:v[order] for k,v in kept.items()}
    metadata={'total_valid_native_samples_seen':total,'subset_samples':len(order),'seed':seed,
              'weight_source':'weights_noise_rrll; harmonic inverse-variance combination of equal-hand Stokes I',
              'instrument_response':'Native per-hand CL delay/rate with stored applied AIPS rate-decorrelation correction',
              'selection':'Uniform deterministic priority reservoir over native samples; no averaging or sky selection',
              'inventory':inventory,'time_range_s':[float(kept['time_s'].min()),float(kept['time_s'].max())],
              'target_scans':np.unique(kept['scan_id']).tolist(),'IFs':np.unique(kept['if_id']).tolist()}
    return kept,metadata
