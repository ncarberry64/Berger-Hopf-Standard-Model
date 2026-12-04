"""Optional, explicitly assumed amplitude-calibration sensitivity family.

Positive bounded antenna amplitudes have per-bin geometric mean one, preserving
the sky flux gauge. A fixed-reference quadratic amplitude prior is selected on
development baselines. This is not an inferred instrument uncertainty prior.
"""
import numpy as np
from scipy.optimize import nnls
from solver import _connected_training,_normal,_initial_coefficients,_interpolate

def _project_amplitude(amplitude,support,bounds):
    lo,hi=np.log(bounds)
    if not lo<=0<=hi:raise ValueError('Amplitude bounds must contain unity')
    z=np.log(np.maximum(amplitude,1e-30))
    # Project log-amplitudes onto the bounded, mean-zero flux gauge.
    left=np.full(z.shape[0],-20.);right=np.full(z.shape[0],20.)
    for _ in range(45):
        mid=(left+right)/2
        clipped=np.clip(z-mid[:,None],lo,hi)*support
        positive=clipped.sum(axis=1)>0
        left=np.where(positive,mid,left);right=np.where(positive,right,mid)
    return np.where(support,np.exp(np.clip(z-((left+right)/2)[:,None],lo,hi)),1.)

def solve_gains(data,model,context,mask,initial):
    p=context['protocol'];bins=context['bin_index'];na=context['nantenna'];nb=len(context['bin_time_s'])
    a=np.asarray(data['ant1'],int);b=np.asarray(data['ant2'],int)
    idx=(bins[mask]*na+a[mask])*na+b[mask];size=nb*na*na
    w=data['weight'][mask];c=w*data['vis'][mask]*model[mask].conj()
    r=(np.bincount(idx,weights=c.real,minlength=size)+1j*np.bincount(idx,weights=c.imag,minlength=size)).reshape(nb,na,na)
    r+=r.conj().transpose(0,2,1).copy()
    d=np.bincount(idx,weights=w*abs(model[mask])**2,minlength=size).reshape(nb,na,na)
    d+=d.transpose(0,2,1).copy()
    weight_degree=np.bincount(idx,weights=w,minlength=size).reshape(nb,na,na)
    weight_degree+=weight_degree.transpose(0,2,1).copy()
    support=weight_degree.sum(axis=2)>0
    prior=float(p['amplitude_prior_strength'])*float(p['amplitude_prior_reference_flux_jy'])**2*weight_degree.sum(axis=2)
    g=initial.copy()
    for _ in range(p['phase_iterations']):
        previous=g.copy()
        for ant in range(na):
            direction=np.einsum('bi,bi->b',r[:,ant,:],g)
            denominator=np.einsum('bi,bi->b',d[:,ant,:],abs(g)**2)
            phase=np.divide(direction,abs(direction),out=np.ones_like(direction),where=abs(direction)>0)
            amplitude=np.divide(abs(direction)+prior[:,ant],denominator+prior[:,ant],out=np.ones(nb),where=(denominator+prior[:,ant])>0)
            g[:,ant]=amplitude*phase
        phase=np.divide(g,abs(g),out=np.ones_like(g),where=abs(g)>0)
        g=_project_amplitude(abs(g),support,p['amplitude_bounds'])*phase
        ref=np.argmax(weight_degree.sum(axis=2),axis=1)
        refphase=np.angle(g[np.arange(nb),ref])
        g*=np.exp(-1j*refphase[:,None])
        if np.max(abs(g-previous))<1e-7:break
    return g,support,prior

def fit_once(data,context,mask,strength,seed):
    p=context['protocol'];x=context['matrix'];w=np.asarray(data['weight'],float)
    a=np.asarray(data['ant1'],int);b=np.asarray(data['ant2'],int);bins=context['bin_index']
    for key in ['amplitude_prior_strength','amplitude_prior_reference_flux_jy','amplitude_bounds']:
        if key not in p:raise ValueError('Amplitude family requires explicit '+key)
    if p['amplitude_prior_strength']<0:raise ValueError('Negative amplitude prior')
    mask,graph=_connected_training(data,context,mask)
    if not mask.any():raise ValueError('No connected gain bins')
    norm=float(w[mask].sum());h0=_normal(x,w,mask);penalty=context['penalty']
    scale=p.get('regularization_scale_override')
    scale=float(np.trace(h0)/max(np.trace(penalty),1e-30) if scale is None else scale)
    if not np.isfinite(scale) or scale<0:raise ValueError('Invalid regularization scale override')
    reg=strength*scale*penalty
    supplied=p.get('initial_source_amplitudes')
    c=_initial_coefficients(context['basis'],seed) if supplied is None else np.asarray(supplied,float).copy()
    if c.shape!=(len(context['basis']),) or np.any(c<0) or not np.all(np.isfinite(c)):raise ValueError('Invalid initial source amplitudes')
    gains=np.ones((len(context['bin_time_s']),context['nantenna']),complex);trace=[]
    for iteration in range(p['outer_iterations']):
        gains,support,prior=solve_gains(data,x@c,context,mask,gains)
        factors=gains[bins,a]*gains[bins,b].conj()
        cw=w*abs(factors)**2
        h=_normal(x,cw,mask)*(cw[mask].sum()/norm)
        penalized=h+reg+max(np.trace(h)/len(h),1e-30)*1e-11*np.eye(len(h))
        chol=np.linalg.cholesky(penalized)
        rhs=np.real(x[mask].conj().T@(w[mask]*factors[mask].conj()*data['vis'][mask]/norm))
        c,_=nnls(chol.T,np.linalg.solve(chol,rhs),maxiter=20*len(c),atol=1e-10)
        residual=float(np.sum(w[mask]*abs(data['vis'][mask]-factors[mask]*(x[mask]@c))**2)/norm)
        prior_cost=float(np.sum(prior*(abs(gains)-1)**2)/norm)
        objective=residual+float(c@reg@c)+prior_cost
        trace.append({'iteration':iteration,'training_mse':residual,'penalized_objective':objective,'gain_prior_cost':prior_cost})
        if len(trace)>2 and abs(trace[-2]['penalized_objective']-objective)<p.get('convergence_relative_tolerance',1e-6)*max(objective,1e-12):break
    gains,support,prior=solve_gains(data,x@c,context,mask,gains)
    gains,valid=_interpolate(gains,support,context)
    factors=gains[bins,a]*gains[bins,b].conj();available=valid[bins,a]&valid[bins,b]
    cw=w*abs(factors)**2;h=_normal(x,cw,mask)*(cw[mask].sum()/norm)
    penalized=h+reg+max(np.trace(h)/len(h),1e-30)*1e-11*np.eye(len(h))
    direct=abs(gains[support]);logsum=np.sum(np.where(support,np.log(np.maximum(abs(gains),1e-30)),0),axis=1)
    return {'source_amplitudes':c,'gains':gains,'gain_support_direct':support,'gain_valid':valid,
            'gain_factors':factors,'valid_sample_gains':available,'model':x@c,'corrected_vis':data['vis']/factors,
            'calibrated_weight':cw,'source_normal_unregularized':h,'source_normal_regularized':penalized,
            'source_gradient_penalty':penalty,'regularization_scale':scale,'trace':trace,'gain_graph_diagnostics':graph,
            'amplitude_diagnostics':{'minimum':float(direct.min()),'maximum':float(direct.max()),
              'quantiles':np.quantile(direct,[0,.01,.1,.5,.9,.99,1]).tolist(),
              'max_abs_log_gauge_sum':float(np.max(abs(logsum))),
              'scope':'Assumed restrained calibration family; not measured instrument amplitude uncertainty'}}
