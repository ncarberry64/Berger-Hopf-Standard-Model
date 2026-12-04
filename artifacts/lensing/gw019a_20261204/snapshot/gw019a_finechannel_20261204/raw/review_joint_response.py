"""Independent double quadrature for instrument/sky delay-rate response."""
from pathlib import Path
import json,hashlib,sys,numpy as np
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'injection'))
from response import compact_response
ARCSEC=np.pi/(180*3600)
def main():
    source=json.loads((HERE/'NOISE_AUDIT.json').read_text())['response_geometry_samples']
    uvw=np.array([x['uvw_seconds'] for x in source]);nu=np.array([x['frequency_hz'] for x in source])
    delay=np.array([x['delay'] for x in source]);rate=np.array([x['rate'] for x in source])
    restore=np.array([x['restoration'] for x in source]);duration=np.array([x['integration_s'] for x in source])
    data={'u':uvw[:,0]*nu,'v':uvw[:,1]*nu,'w':uvw[:,2]*nu,'frequency_hz':nu,
          'channel_width_hz':np.full(len(nu),500000.),'integration_s':duration,
          'instrument_delay_seconds':delay,'instrument_rate_hz':rate*nu[:,None],
          'applied_rate_decorrelation_factor':restore}
    dec=np.deg2rad(5.57861166667);omega=2*np.pi/86164.0905
    generator=np.array([[0,-np.sin(dec),np.cos(dec)],[np.sin(dec),0,0],[-np.cos(dec),0,0]])
    gen2=generator@generator
    x,w=np.polynomial.legendre.leggauss(32);delta_nu=x*250000.;quadweight=w/2
    positions={'A1':[0.,0.],'A2':[.133959,.405112],'B':[-.589932,1.938372],'C':[-1.944832,.300152]}
    rows=[]
    for centername,centerpos in [('A1',[0.,0.]),('A2',[.133959,.405112])]:
        cc=np.array(centerpos)*ARCSEC
        sc=np.r_[cc,np.sqrt(1-cc@cc)]
        for label,position in positions.items():
            th=np.array(position)*ARCSEC;st=np.r_[th,np.sqrt(1-th@th)];direction=st-sc
            tau0=uvw@direction;phase0=nu*(uvw@(st-np.array([0.,0.,1.])))
            hand=np.zeros((len(nu),2),complex)
            for xt,wt in zip(x,quadweight):
                # Integration times are all1s here; retain per-row duration.
                t=xt*duration/2;angle=omega*t
                bt=uvw+np.sin(angle)[:,None]*(uvw@generator.T)+(1-np.cos(angle))[:,None]*(uvw@gen2.T)
                tau=bt@direction
                # Instrument phase +2pi*nu*rate*t; physical AIPS sky phase +2pi*nu*tau(t).
                # Center-frequency phase calibration is applied at the midpoint.
                term=(delta_nu[None,None,:]*(delay[:,:,None]+tau[:,None,None])
                      +nu[:,None,None]*(rate[:,:,None]*t[:,None,None]+(tau-tau0)[:,None,None])
                      +delta_nu[None,None,:]*rate[:,:,None]*t[:,None,None])
                hand+=wt*np.sum(np.exp(2j*np.pi*term)*quadweight[None,None,:],axis=2)
            exact=np.exp(2j*np.pi*phase0)*np.mean(hand*restore,axis=1)
            analytic=compact_response(data,position,averaging_center_arcsec=centerpos)
            wrong=dict(data);wrong['instrument_rate_hz']=-data['instrument_rate_hz']
            wrong_response=compact_response(wrong,position,averaging_center_arcsec=centerpos)
            error=abs(exact-analytic);good=abs(exact)>.05
            rows.append({'source_landmark':label,'averaging_center':centername,'samples':len(nu),
                         'absolute_error_quantiles':np.quantile(error,[.5,.9,.99,1]).tolist(),
                         'relative_error_where_exact_abs_above0p05_quantiles':np.quantile(error[good]/abs(exact[good]),[.5,.9,.99,1]).tolist(),
                         'wrong_instrument_rate_sign_absolute_error_quantiles':np.quantile(abs(exact-wrong_response),[.5,.9,.99,1]).tolist()})
    out={'scope':'Geometry-only samples from noise-selected data; published four macroimage locations, no counterpart coordinates or measured brightnesses used',
         'samples':len(nu),'quadrature':'32x32 Gauss-Legendre over0.5MHz and actual1s integration; exact Earth rotation in fixed uvw basis',
         'joint_integrand':'exp(2pi i [dnu*(instrument_delay+tau_sky(t)) + nu0*(instrument_rate*t+(tau_sky(t)-tau_sky(0))) + dnu*instrument_rate*t])',
         'rate_sign':'instrumental PLUS sky rate for the imported physical AIPS exp(+2pi i nu tau_sky) convention',
         'physical_sign_basis':'Independent AIPS VISDFT caller plus QXXPTS sine accumulation; SHISIN returns positive2pi(l,m,n-1). Obit source trace independently confirms.',
         'supersedes':'NOISE_AUDIT_RESPONSE_MINUS_SUPERSEDED.json; the older check validated mathematics conditional on a physically incorrect negative sky convention',
         'factorization_limit':'Root product of channel and time sinc neglects the small dnu*t coupling and Earth-rotation curvature; tested quantitatively here',
         'equal_hand_injection_assumption':'Unit StokesI source with V=0; differing handresponses would mix nonzeroV into the mean',
         'root_source_sha256':hashlib.sha256((HERE.parent/'injection/response.py').read_bytes()).hexdigest(),
         'delay_seconds_abs_quantiles':np.quantile(abs(delay),[.5,.9,.99,1]).tolist(),
         'instrument_rate_Hz_abs_quantiles':np.quantile(abs(rate*nu[:,None]),[.5,.9,.99,1]).tolist(),
         'cases':rows}
    (HERE/'NOISE_AUDIT_RESPONSE.json').write_text(json.dumps(out,indent=2)+'\n')
    print(json.dumps(out,indent=2))
if __name__=='__main__':main()
