"""Fixed-support extended sky plus phase-only antenna calibration.

No counterpart coordinates enter the basis or regularization selection.
The fit operates on the supplied sample set, which may be a declared subset.
It never silently equates a subset fit with the full fine-channel dataset.
"""
from pathlib import Path
import copy,json,sys,hashlib
import numpy as np
from scipy.optimize import nnls
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'injection'))
from response import compact_response,ARCSEC

DEFAULT_PROTOCOL={
 'solution_interval_s':120.,'max_phase_interpolation_gap_s':1800.,'minimum_connected_antennas':4,
 'lambda_grid':[0.,1e-4,1e-2,1.], 'selected_lambda':None,
 'outer_iterations':10,'phase_iterations':50,'convergence_relative_tolerance':1e-6,
 'max_design_samples':1000000,'averaging_center_arcsec':[0.,0.],
 'held_scan_modulus':5,'held_scan_residue':0,
 'baseline_modulus':5,'tuning_baseline_residue':1,'test_baseline_residue':0,
 'gain_amplitudes_fixed':1.,'gain_family':'phase_only','source_positions_fitted':False,
 'phase_gauge':'Temporal shared-antenna alignment; absolute astrometry remains a gauge.',
 'regularization':'Integral of squared sky gradient for normalized Gaussian mixture; weak numerical ridge only.',
 'no_counterpart_inputs':True,
}

def published_basis():
    path=HERE.parents[1]/'gw019a_counterpart_test_20261204/registration/STACEY2020_TABLE1.json'
    records=json.loads(path.read_text())['records']
    origin=np.array(next(r['east_north_arcsec'] for r in records if r['image']=='A1' and r['component']=='I'))
    basis=[]
    for image in ['A1','A2','B','C']:
        rows=[r for r in records if r['image']==image and r['use_as_independent_candidate']]
        positions=np.array([r['east_north_arcsec'] for r in rows])-origin
        core=positions[next(i for i,r in enumerate(rows) if r['component']=='I')]
        delta=positions-core
        _,vectors=np.linalg.eigh(delta.T@delta)
        major=vectors[:,-1];minor=np.array([-major[1],major[0]])
        rotation=np.column_stack([major,minor])
        for row,pos in zip(rows,positions):
            for sigma,ratio in [(1.,1.),(4.,.75),(12.,.5)]:
                cov=rotation@np.diag([sigma**2,(sigma*ratio)**2])@rotation.T
                basis.append({'image':image,'anchor':row['component'],'kind':'published_component',
                              'position_arcsec':pos.tolist(),'covariance_mas2':cov.tolist(),
                              'sigma_major_mas':sigma,'axis_ratio':ratio})
        # Smooth jet supports determined solely by published I-to-II/III geometry.
        for row,pos in zip(rows,positions):
            if row['component'] not in ['II','III']:continue
            midpoint=.5*(core+pos)
            for sigma,ratio in [(4.,.75),(12.,.5)]:
                cov=rotation@np.diag([sigma**2,(sigma*ratio)**2])@rotation.T
                basis.append({'image':image,'anchor':'I-'+row['component'],'kind':'jet_midpoint',
                              'position_arcsec':midpoint.tolist(),'covariance_mas2':cov.tolist(),
                              'sigma_major_mas':sigma,'axis_ratio':ratio})
    return basis

def design_matrix(data,basis,protocol):
    n=len(data['vis']);k=len(basis)
    if n>protocol['max_design_samples']:
        raise ValueError('Explicitly select a reproducible subset or stream sufficient statistics; sample cap exceeded.')
    matrix=np.empty((n,k),complex)
    for i,atom in enumerate(basis):
        column=compact_response(data,atom['position_arcsec'],averaging_center_arcsec=protocol['averaging_center_arcsec'])
        cov=np.array(atom['covariance_mas2'])*(0.001*ARCSEC)**2
        exponent=cov[0,0]*data['u']**2+2*cov[0,1]*data['u']*data['v']+cov[1,1]*data['v']**2
        matrix[:,i]=column*np.exp(-2*np.pi**2*exponent)
    return matrix

def gradient_penalty(basis):
    """Exact integral grad(G_i).grad(G_j), using mas coordinates."""
    positions=np.array([r['position_arcsec'] for r in basis])*1000
    cov=np.array([r['covariance_mas2'] for r in basis]);k=len(basis)
    penalty=np.zeros((k,k))
    for i in range(k):
        for j in range(i,k):
            summed=cov[i]+cov[j];inv=np.linalg.inv(summed);d=positions[i]-positions[j]
            overlap=np.exp(-.5*d@inv@d)/(2*np.pi*np.sqrt(np.linalg.det(summed)))
            value=overlap*(np.trace(inv)-d@inv@inv@d)
            penalty[i,j]=penalty[j,i]=value
    vals,vecs=np.linalg.eigh(penalty)
    if vals.min() < -1e-10*vals.max():raise ArithmeticError('Gradient penalty not PSD')
    return (vecs*np.maximum(vals,0))@vecs.T

def _validate(data):
    required=['u','v','w','frequency_hz','vis','weight','ant1','ant2','time_s','scan_id','if_id']
    n=len(data['vis'])
    for key in required:
        if np.asarray(data[key]).shape!=(n,):raise ValueError(f'{key} must have one scalar per sample')
    if np.any(data['weight']<=0) or not np.all(np.isfinite(data['vis'])):raise ValueError('Filter invalid weights/visibilities explicitly')
    if np.any(data['ant1']<0) or np.any(data['ant2']<0):raise ValueError('Antenna IDs must be zero based')

def prepare(data,fixed_protocol=None,basis=None):
    _validate(data)
    protocol=copy.deepcopy(DEFAULT_PROTOCOL)
    if fixed_protocol:protocol.update(fixed_protocol)
    basis=published_basis() if basis is None else basis
    matrix=design_matrix(data,basis,protocol)
    if_count=int(max(data['if_id']))+1
    interval=np.floor((data['time_s']-data['time_s'].min())/protocol['solution_interval_s']).astype(int)
    keys=interval*if_count+np.asarray(data['if_id'],int)
    unique,bin_index=np.unique(keys,return_inverse=True)
    bin_times=np.bincount(bin_index,weights=data['time_s'])/np.bincount(bin_index)
    bin_ifs=unique%if_count
    a=np.asarray(data['ant1'],int);b=np.asarray(data['ant2'],int)
    baseline_hash=(17*np.minimum(a,b)+31*np.maximum(a,b))%protocol['baseline_modulus']
    _,scan_rank=np.unique(data['scan_id'],return_inverse=True)
    held_scans=(scan_rank%protocol['held_scan_modulus'])==protocol['held_scan_residue']
    tune=(~held_scans)&(baseline_hash==protocol['tuning_baseline_residue'])
    test_baselines=(~held_scans)&(baseline_hash==protocol['test_baseline_residue'])
    training=(~held_scans)&~tune&~test_baselines
    masks={'training':training,'tuning_baselines':tune,'test_baselines':test_baselines,'test_scans':held_scans}
    if min(np.count_nonzero(m) for m in masks.values())==0:raise ValueError('Declared split has an empty partition')
    return {'data_geometry':data,'protocol':protocol,'basis':basis,'matrix':matrix,
            'penalty':gradient_penalty(basis),'bin_index':bin_index,'bin_time_s':bin_times,
            'bin_if':bin_ifs,'nantenna':int(max(a.max(),b.max()))+1,'masks':masks,'target_scan_rank':scan_rank,
            'normal_cache':{}}

def _connected_training(data,context,mask):
    bins=context['bin_index'];na=context['nantenna'];nb=len(context['bin_time_s'])
    a=np.asarray(data['ant1'],int);b=np.asarray(data['ant2'],int)
    idx=(bins[mask]*na+a[mask])*na+b[mask]
    adjacency=np.bincount(idx,minlength=nb*na*na).reshape(nb,na,na)>0
    adjacency|=adjacency.transpose(0,2,1).copy()
    support=np.zeros((nb,na),bool);sizes=[]
    minimum=context['protocol']['minimum_connected_antennas']
    for row,graph in enumerate(adjacency):
        unseen=set(np.flatnonzero(graph.any(axis=1)).tolist());components=[]
        while unseen:
            queue=[min(unseen)];unseen.remove(queue[0]);component=[]
            while queue:
                ant=queue.pop();component.append(ant)
                neighbors=set(np.flatnonzero(graph[ant]).tolist())&unseen
                unseen-=neighbors;queue.extend(sorted(neighbors))
            components.append(component)
        if components:
            largest=max(components,key=len);sizes.append(len(largest))
            if len(largest)>=minimum:support[row,largest]=True
    usable=mask&support[bins,a]&support[bins,b]
    return usable,{'minimum_connected_antennas':minimum,'requested_training_samples':int(mask.sum()),
                   'retained_connected_samples':int(usable.sum()),'retained_bins':int(support.any(axis=1).sum()),
                   'largest_component_sizes':sizes,'policy':'Only the largest connected component per solution bin is retained.'}

def _normal(matrix,weight,mask):
    h=np.zeros((matrix.shape[1],matrix.shape[1]));norm=float(weight[mask].sum())
    ids=np.flatnonzero(mask)
    for start in range(0,len(ids),8192):
        sel=ids[start:start+8192];x=matrix[sel]
        h+=np.real(x.conj().T@(x*(weight[sel]/norm)[:,None]))
    return h

def _phase_solve(data,model,context,mask,initial):
    bins=context['bin_index'];na=context['nantenna'];nb=len(context['bin_time_s'])
    a=np.asarray(data['ant1'],int);b=np.asarray(data['ant2'],int)
    idx=(bins[mask]*na+a[mask])*na+b[mask]
    c=data['weight'][mask]*data['vis'][mask]*model[mask].conj()
    size=nb*na*na
    r=(np.bincount(idx,weights=c.real,minlength=size)+1j*np.bincount(idx,weights=c.imag,minlength=size)).reshape(nb,na,na)
    r+=r.conj().transpose(0,2,1).copy()
    support=np.sum(abs(r),axis=2)>0
    g=initial.copy()
    for _ in range(context['protocol']['phase_iterations']):
        previous=g.copy()
        for ant in range(na):
            d=np.einsum('bi,bi->b',r[:,ant,:],g)
            g[:,ant]=np.divide(d,abs(d),out=np.ones_like(d),where=abs(d)>0)
        # A common per-bin phase is unobservable and removed deterministically.
        ref=np.argmax(np.sum(abs(r),axis=2),axis=1)
        g/=g[np.arange(nb),ref,None]
        if np.max(abs(g-previous))<1e-7:break
    return g,support

def _interpolate(g,support,context):
    """Temporal gauge alignment then phase interpolation, with explicit validity."""
    g=g.copy();valid=support.copy();times=context['bin_time_s'];ifs=context['bin_if']
    gap=context['protocol']['max_phase_interpolation_gap_s']
    for band in np.unique(ifs):
        bins=np.flatnonzero(ifs==band);bins=bins[np.argsort(times[bins])]
        previous=None
        for row in bins:
            if not support[row].any():continue
            if previous is not None:
                shared=support[row]&support[previous]
                if shared.any():
                    rotation=np.sum(g[row,shared]*g[previous,shared].conj())
                    if abs(rotation)>0:g[row]*=rotation.conjugate()/abs(rotation)
            previous=row
        for ant in range(g.shape[1]):
            known=bins[support[bins,ant]]
            missing=bins[~support[bins,ant]]
            if len(known)<2:continue
            phase=np.unwrap(np.angle(g[known,ant]))
            for row in missing:
                distance=np.min(abs(times[known]-times[row]))
                if distance>gap:continue
                if times[row]<times[known[0]] or times[row]>times[known[-1]]:
                    if distance>context['protocol']['solution_interval_s']:continue
                else:
                    right=np.searchsorted(times[known],times[row]);left=right-1
                    if times[known[right]]-times[known[left]]>gap:continue
                log_amplitude=np.log(np.maximum(abs(g[known,ant]),1e-30))
                g[row,ant]=np.exp(np.interp(times[row],times[known],log_amplitude)+1j*np.interp(times[row],times[known],phase))
                valid[row,ant]=True
    return g,valid

def _initial_coefficients(basis,seed):
    # Same initialization is reused in every baseline/injection run.
    rng=np.random.default_rng(seed)
    c=np.full(len(basis),1e-5)
    core_flux=dict(A1=.40,A2=.32,B=.13,C=.05)
    for i,r in enumerate(basis):
        if r['anchor']=='I' and r['kind']=='published_component' and r['sigma_major_mas']==1.:
            c[i]=core_flux[r['image']]
    return c*(1+rng.normal(0,1e-5,len(c)))

def _fit_once(data,context,mask,strength,seed):
    if context['protocol'].get('gain_family','phase_only')=='restrained_amplitude_phase':
        from amplitude_solver import fit_once
        return fit_once(data,context,mask,strength,seed)
    x=context['matrix'];w=np.asarray(data['weight'],float);a=np.asarray(data['ant1'],int);b=np.asarray(data['ant2'],int)
    key=hashlib.sha256(mask.tobytes()).hexdigest()
    if key not in context['normal_cache']:
        connected,graph_diagnostics=_connected_training(data,context,mask)
        if not connected.any():raise ValueError('No connected gain solution bin meets the declared minimum antenna count')
        context['normal_cache'][key]=(connected,graph_diagnostics,_normal(x,w,connected))
    mask,graph_diagnostics,h=context['normal_cache'][key]
    norm=float(w[mask].sum())
    p=context['penalty'];scale=np.trace(h)/max(np.trace(p),1e-30)
    override=context['protocol'].get('regularization_scale_override')
    if override is not None:
        scale=float(override)
        if not np.isfinite(scale) or scale<0:raise ValueError('regularization_scale_override must be finite and nonnegative')
    regularizer=strength*scale*p
    floor=max(np.trace(h)/len(h),1e-30)*1e-11
    penalized=h+regularizer+floor*np.eye(len(h))
    chol=np.linalg.cholesky(penalized)
    supplied=context['protocol'].get('initial_source_amplitudes')
    c=_initial_coefficients(context['basis'],seed) if supplied is None else np.asarray(supplied,float).copy()
    if c.shape!=(len(context['basis']),) or np.any(c<0) or not np.all(np.isfinite(c)):
        raise ValueError('initial_source_amplitudes must match the basis length and be finite and nonnegative')
    gains=np.ones((len(context['bin_time_s']),context['nantenna']),complex)
    trace=[]
    for iteration in range(context['protocol']['outer_iterations']):
        model=x@c
        gains,support=_phase_solve(data,model,context,mask,gains)
        gain=gains[context['bin_index'],a]*gains[context['bin_index'],b].conj()
        corrected=np.asarray(data['vis'])*gain.conj()
        rhs=np.real(x[mask].conj().T@(w[mask]*corrected[mask]/norm))
        target=np.linalg.solve(chol,rhs)
        c,_=nnls(chol.T,target,maxiter=20*len(c),atol=1e-10)
        model=x@c
        residual=float(np.sum(w[mask]*abs(corrected[mask]-model[mask])**2)/norm)
        objective=residual+float(c@regularizer@c)
        trace.append({'iteration':iteration,'training_mse':residual,'penalized_objective':objective})
        if len(trace)>2 and abs(trace[-2]['penalized_objective']-objective)<context['protocol'].get('convergence_relative_tolerance',1e-6)*max(objective,1e-12):break
    gains,support=_phase_solve(data,x@c,context,mask,gains)
    gains,valid=_interpolate(gains,support,context)
    factors=gains[context['bin_index'],a]*gains[context['bin_index'],b].conj()
    available=valid[context['bin_index'],a]&valid[context['bin_index'],b]
    corrected=np.asarray(data['vis'])*factors.conj()
    return {'source_amplitudes':c,'gains':gains,'gain_support_direct':support,'gain_valid':valid,
            'gain_factors':factors,'valid_sample_gains':available,'model':x@c,'corrected_vis':corrected,
            'calibrated_weight':w.copy(),
            'source_normal_unregularized':h,'source_normal_regularized':penalized,
            'source_gradient_penalty':p,'regularization_scale':scale,'trace':trace,'gain_graph_diagnostics':graph_diagnostics}

def _metrics(data,result,mask):
    requested=int(mask.sum());m=mask&result['valid_sample_gains'];w=data['weight'][m]
    if not len(w):return {'requested_samples':requested,'evaluated_samples':0,'weighted_mse':None}
    predicted=result['gain_factors'][m]*result['model'][m]
    residual=data['vis'][m]-predicted
    cross=np.sum(w*np.real(predicted.conj()*data['vis'][m]))
    mp=np.sum(w*abs(predicted)**2);dp=np.sum(w*abs(data['vis'][m])**2)
    return {'requested_samples':requested,'evaluated_samples':int(m.sum()),
            'weighted_mse':float(np.sum(w*abs(residual)**2)/np.sum(w)),
            'weighted_data_power':float(dp/np.sum(w)),
            'weighted_model_power':float(mp/np.sum(w)),
            'weighted_coherent_model_correlation':float(cross/np.sqrt(mp*dp)) if mp*dp>0 else None,
            'weighted_model_projection':float(cross/mp) if mp>0 else None,
            'metric_domain':'Original calibrated visibility domain; forward residual gains included'}

def fit(data,fixed_protocol=None,initialization_seed=20261204,prepared=None):
    """Refit phase gains AND nonnegative extended sky from the same initializer.

    Baseline run selects lambda by development-baseline validation. For injected
    runs set selected_lambda to that baseline value and reuse the prepared basis.
    Return arrays refer only to the explicitly supplied sample set.
    """
    context=prepare(data,fixed_protocol) if prepared is None else prepared
    protocol=copy.deepcopy(context['protocol'])
    if fixed_protocol:protocol.update(fixed_protocol)
    context=dict(context,protocol=protocol)
    cv=[];chosen=protocol.get('selected_lambda')
    if chosen is None:
        for strength in protocol['lambda_grid']:
            result=_fit_once(data,context,context['masks']['training'],strength,initialization_seed)
            score=_metrics(data,result,context['masks']['tuning_baselines'])
            cv.append({'lambda':strength,**score})
        eligible=[r for r in cv if r['weighted_mse'] is not None]
        chosen=min(eligible,key=lambda r:r['weighted_mse'])['lambda']
    development=context['masks']['training']|context['masks']['tuning_baselines']
    result=_fit_once(data,context,development,chosen,initialization_seed)
    protocol['selected_lambda']=float(chosen)
    result.update(chosen_lambda=float(chosen),lambda_selection=cv,basis=context['basis'],
                  bin_index=context['bin_index'],bin_time_s=context['bin_time_s'],bin_if=context['bin_if'],
                  fixed_protocol=protocol,initialization_seed=initialization_seed,
                  gain_bin_origin_s=float(data['time_s'].min()),
                  sample_scope='Explicit input sample set; no automatic full-data equivalence',
                  validation_metrics={name:_metrics(data,result,m) for name,m in context['masks'].items()})
    vals=np.linalg.eigvalsh(result['source_normal_unregularized'])
    result['normal_diagnostics']={'eigenvalues':vals,'numerical_rank':int(np.sum(vals>vals.max()*1e-10)),
                                  'condition_number':float(vals.max()/max(vals.min(),1e-300)),
                                  'covariance_interpretation':'Curvature only; weights/systematics and active positivity constraints not a calibrated posterior'}
    return result

def apply_fit(data,result):
    """Evaluate a saved sky and interpolate its residual gains on a native chunk.

    No new source/gain fitting. Retains native channel response. Validity reports
    missing antenna/IF coverage and bracket spans; it is not a calibration proof.
    """
    protocol=result['fixed_protocol'];basis=result['basis']
    matrix=design_matrix(data,basis,dict(protocol,max_design_samples=max(len(data['vis']),protocol['max_design_samples'])))
    model=matrix@result['source_amplitudes'];n=len(model)
    g1=np.ones(n,complex);g2=np.ones(n,complex);valid1=np.zeros(n,bool);valid2=np.zeros(n,bool)
    times=result['bin_time_s'];bands=result['bin_if'];gap=protocol['max_phase_interpolation_gap_s']
    for antname,gout,vout in [('ant1',g1,valid1),('ant2',g2,valid2)]:
        for ant in np.unique(data[antname]):
            if ant>=result['gains'].shape[1]:continue
            for band in np.unique(data['if_id']):
                target=np.flatnonzero((data[antname]==ant)&(data['if_id']==band))
                known=np.flatnonzero((bands==band)&result['gain_valid'][:,int(ant)])
                if len(known)<2:continue
                known=known[np.argsort(times[known])];t=times[known];query=data['time_s'][target]
                phase=np.unwrap(np.angle(result['gains'][known,int(ant)]))
                right=np.searchsorted(t,query).clip(1,len(t)-1);left=right-1
                span=t[right]-t[left];nearest=np.minimum(abs(query-t[left]),abs(query-t[right]))
                inside=(query>=t[0])&(query<=t[-1])
                good=(nearest<=gap)&np.where(inside,span<=gap,nearest<=protocol['solution_interval_s'])
                log_amplitude=np.log(np.maximum(abs(result['gains'][known,int(ant)]),1e-30))
                gout[target]=np.exp(np.interp(query,t,log_amplitude)+1j*np.interp(query,t,phase));vout[target]=good
    # The fitted model uses piecewise-constant solution bins. Preserve these
    # exact bins when evaluating new native samples; interpolate only gaps.
    if 'gain_bin_origin_s' in result:
        origin=result['gain_bin_origin_s'];dt=protocol['solution_interval_s']
        fitted_intervals=np.floor((times-origin)/dt).astype(int)
        target_intervals=np.floor((data['time_s']-origin)/dt).astype(int)
        for band in np.unique(data['if_id']):
            rows=np.flatnonzero(bands==band)
            lookup={int(fitted_intervals[row]):int(row) for row in rows}
            targets=np.flatnonzero(data['if_id']==band)
            for interval in np.unique(target_intervals[targets]):
                row=lookup.get(int(interval))
                if row is None:continue
                idx=targets[target_intervals[targets]==interval]
                for antname,gout,vout in [('ant1',g1,valid1),('ant2',g2,valid2)]:
                    ants=np.asarray(data[antname][idx],int)
                    exists=ants<result['gains'].shape[1]
                    valid_idx=idx[exists];ants=ants[exists]
                    gout[valid_idx]=result['gains'][row,ants]
                    vout[valid_idx]=result['gain_valid'][row,ants]
    factors=g1*g2.conj()
    return {'model':model,'gain_factors':factors,'corrected_vis':data['vis']/factors,
            'calibrated_weight':data['weight']*abs(factors)**2,
            'valid_sample_gains':valid1&valid2}
