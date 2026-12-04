"""Independent synthetic four-image positive control and full-refit injection."""
from pathlib import Path
import argparse,json,sys,time
import numpy as np
HERE=Path(__file__).resolve().parent
from solver import prepare,fit,DEFAULT_PROTOCOL,design_matrix,published_basis,gradient_penalty
sys.path.insert(0,str(HERE.parent/'injection'))
from response import compact_response

def synthetic_data():
    rng=np.random.default_rng(18192008);ants=8
    station=rng.normal(size=(ants,3))*1.5e7
    rows=[]
    for scan in range(15):
        for step in range(6):
            t=scan*360+step*15
            angle=t/4000
            for band in range(3):
                for a in range(ants):
                    for b in range(a+1,ants):
                        baseline=station[a]-station[b]
                        u=np.cos(angle)*baseline[0]+np.sin(angle)*baseline[1]
                        v=.7*(-np.sin(angle)*baseline[0]+np.cos(angle)*baseline[1])+.3*baseline[2]
                        w=baseline[2]
                        channel=int(rng.integers(16));frequency=1.62699e9+band*12e6+(channel-7.5)*.5e6
                        rows.append((u,v,w,frequency,a,b,t,10+scan*4,band,channel))
    a=np.array(rows)
    data={k:a[:,i].copy() for i,k in enumerate(['u','v','w','frequency_hz','ant1','ant2','time_s','scan_id','if_id','channel_id'])}
    for key in ['ant1','ant2','scan_id','if_id','channel_id']:data[key]=data[key].astype(int)
    n=len(rows);data['weight']=np.ones(n)/(0.002**2);data['vis']=np.zeros(n,complex)
    data['channel_width_hz']=np.full(n,.5e6);data['integration_s']=np.ones(n)
    basis=published_basis();matrix=design_matrix(data,basis,DEFAULT_PROTOCOL)
    amplitudes=np.zeros(len(basis));flux={'A1':.4,'A2':.32,'B':.13,'C':.05}
    for i,atom in enumerate(basis):
        if atom['kind']=='published_component' and atom['anchor']=='I' and atom['sigma_major_mas']==1:
            amplitudes[i]=flux[atom['image']]
        if atom['kind']=='published_component' and atom['anchor']=='III' and atom['sigma_major_mas']==4:
            amplitudes[i]=.08*flux[atom['image']]
        if atom['kind']=='jet_midpoint' and atom['anchor']=='I-II' and atom['sigma_major_mas']==12:
            amplitudes[i]=.1*flux[atom['image']]
    def antenna_phase(ant):
        return .13*(ant+1)*np.sin(data['time_s']/1800+.2*ant)+.025*data['if_id']*ant
    gains=np.exp(1j*(antenna_phase(data['ant1'])-antenna_phase(data['ant2'])))
    noise=.002/np.sqrt(2)*(rng.normal(size=n)+1j*rng.normal(size=n))
    data['vis']=gains*(matrix@amplitudes)+noise
    return data,amplitudes,gains

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--prefix',default='SYNTHETIC');args=ap.parse_args()
    started=time.time();data,truth,true_gain=synthetic_data()
    protocol={'lambda_grid':[0.,1e-4,1e-2],'outer_iterations':10,'phase_iterations':40}
    context=prepare(data,protocol)
    baseline=fit(data,protocol,20261204,prepared=context)
    frozen=dict(protocol,selected_lambda=baseline['chosen_lambda'])
    repeat=fit(data,frozen,20261204,prepared=context)
    repeat_error=float(np.max(abs(repeat['model']-baseline['model'])))
    assert repeat_error<1e-10
    baseline_flux={image:float(sum(c for c,b in zip(baseline['source_amplitudes'],baseline['basis']) if b['image']==image)) for image in ['A1','A2','B','C']}
    truth_flux={image:float(sum(c for c,b in zip(truth,baseline['basis']) if b['image']==image)) for image in baseline_flux}
    errors={k:abs(baseline_flux[k]/truth_flux[k]-1) for k in truth_flux}
    assert max(errors.values())<.15,errors
    ratios={k:(m['weighted_mse']/m['weighted_data_power'] if m['evaluated_samples'] else None) for k,m in baseline['validation_metrics'].items()}
    assert ratios['test_baselines']<.01,ratios
    template=compact_response(data,[.8,-1.2])
    mask=context['masks']['test_baselines']&baseline['valid_sample_gains']
    injections=[]
    for amplitude in [0.,.01,.03]:
        injected=dict(data,vis=data['vis']+true_gain*template*amplitude)
        result=fit(injected,frozen,20261204,prepared=context)
        residual=(result['corrected_vis']-result['model'])-(baseline['corrected_vis']-baseline['model'])
        w=data['weight'][mask];p=template[mask]
        recovered=float(np.real(np.sum(w*p.conj()*residual[mask]))/np.sum(w*abs(p)**2))
        injections.append({'input_flux':amplitude,'recovered_signed_flux':recovered,
                           'recovery_fraction':None if amplitude==0 else recovered/amplitude})
    assert abs(injections[0]['recovered_signed_flux'])<1e-10
    assert all(.6<r['recovery_fraction']<1.2 for r in injections[1:]),injections
    penalty=context['penalty'];eig=np.linalg.eigvalsh(penalty)
    out={'checks_passed':True,'scope':'Synthetic exact-basis four-image sky, smooth phase corruption and Gaussian noise; not actual data calibration',
         'samples':len(data['vis']),'basis_atoms':len(truth),'chosen_lambda':baseline['chosen_lambda'],
         'lambda_selection':baseline['lambda_selection'],'repeat_fit_max_model_error':repeat_error,
         'true_image_fluxes':truth_flux,'recovered_image_fluxes':baseline_flux,'relative_flux_errors':errors,
         'heldout_mse_over_data_power':ratios,'gain_graph':baseline['gain_graph_diagnostics'],
         'injection_refit_results':injections,'minimum_gradient_penalty_eigenvalue':float(eig.min()),
         'phase_only_gain_family':True,'elapsed_seconds':time.time()-started}
    (HERE/f'{args.prefix}_CHECK.json').write_text(json.dumps(out,indent=2)+'\n')
    np.savez(HERE/f'{args.prefix}_DATA.npz',**data)
    print(json.dumps(out,indent=2))

if __name__=='__main__':main()
