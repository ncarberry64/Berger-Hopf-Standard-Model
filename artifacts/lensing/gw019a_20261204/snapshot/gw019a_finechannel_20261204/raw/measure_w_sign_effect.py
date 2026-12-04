"""Isolate longitudinal W sign without changing transverse UV or their rates."""
from pathlib import Path
import sys,json,hashlib
import numpy as np
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'injection'))
from response import compact_response

def kernel(d,pos,center,w_sign):
    q=np.array(pos)*np.pi/648000.;c=np.array(center)*np.pi/648000.
    nm1=-q@q/(1+np.sqrt(1-q@q));ncm1=-c@c/(1+np.sqrt(1-c@c))
    u,v,w=[d[k]for k in ['u','v','w']];nu=d['frequency_hz']
    dec=np.deg2rad(5.57861166667);om=2*np.pi/86164.0905
    udot=om*(w*np.cos(dec)-v*np.sin(dec));vdot=om*u*np.sin(dec);wdot=-om*u*np.cos(dec)
    phase=u*q[0]+v*q[1]+w_sign*w*nm1
    differential=u*(q[0]-c[0])+v*(q[1]-c[1])+w_sign*w*(nm1-ncm1)
    rate=udot*(q[0]-c[0])+vdot*(q[1]-c[1])+w_sign*wdot*(nm1-ncm1)
    phase_only=np.exp(2j*np.pi*phase)
    h=np.sinc(d['channel_width_hz'][:,None]*(d['instrument_delay_seconds']+differential[:,None]/nu[:,None]))
    h*=np.sinc(d['integration_s'][:,None]*(d['instrument_rate_hz']+rate[:,None]))*d['applied_rate_decorrelation_factor']
    return phase_only,phase_only*np.mean(h,axis=1)

def stats(a,b,w):
    diff=b-a;power=float(np.sum(w*abs(a)**2));err=float(np.sum(w*abs(diff)**2))
    dot=np.sum(w*np.conj(a)*b)
    coherence=abs(dot)/np.sqrt(power*np.sum(w*abs(b)**2))
    return {'max_absolute_unit_kernel_difference':float(np.max(abs(diff))),
            'weighted_rms_absolute_unit_kernel_difference':float(np.sqrt(err/np.sum(w))),
            'weighted_rms_difference_relative_to_reference_kernel':float(np.sqrt(err/power)),
            'normalized_kernel_coherence':float(coherence),
            'best_global_complex_multiplier':{'real':float((dot/power).real),'imag':float((dot/power).imag)}}

def main():
    path=HERE.parent/'extended/POSITIVE_SKY600K_DATA.npz'
    with np.load(path) as f:d={k:f[k]for k in f.files}
    positive=np.isfinite(d['weight'])&(d['weight']>0)
    d={k:v[positive]for k,v in d.items()};w=d['weight']
    positions={'A1':[0.,0.],'A2':[.133959,.405112],'B':[-.589932,1.938372],'C':[-1.944832,.300152]}
    rows=[];roundoff=0.
    for centerlabel,center in [('A1',[0.,0.]),('A2',[.133959,.405112])]:
        for label,pos in positions.items():
            p,a=kernel(d,pos,center,1);pm,b=kernel(d,pos,center,-1)
            err=float(np.max(abs(a-compact_response(d,pos,averaging_center_arcsec=center))))
            # Stable n-1 formula differs from root direct sqrt subtraction by floating-point cancellation.
            assert err<5e-8,err
            roundoff=max(roundoff,err)
            rows.append({'landmark':label,'averaging_center':centerlabel,
                         'phase_only':stats(p,pm,w),'full_delay_rate_kernel':stats(a,b,w)})
    out={'scope':'Only sign of longitudinal w*(n-1) and its matching differential delay/rate is reversed. Transverse physical east/north and baseline time derivatives stay fixed.',
         'input':str(path),'input_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'samples':len(w),
         'weights':'Existing positive relative statistical weights, no sky residual or counterpart coordinates used for selection.',
         'reference_kernel_agreement_max_absolute':roundoff,
         'interpretation':'Kernel differences are not fitted flux errors or a refitted physical-model comparison. A complex gain fit may absorb some phase differences.',
         'cases':rows}
    (HERE/'W_SIGN_KERNEL_EFFECT.json').write_text(json.dumps(out,indent=2)+'\n')
    print(json.dumps(out,indent=2))
if __name__=='__main__':main()
