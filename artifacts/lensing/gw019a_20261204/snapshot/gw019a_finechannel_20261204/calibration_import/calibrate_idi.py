"""GW019A CL3/BP1/FG1 import. Validation required before scientific use.

Implementation follows ObitUVCalCalibrate.c and ObitUVCalBandpass.c
(Bill Cotton's primary repository), then tests actual archived SPLIT output.
Archives and original FITS are never modified. RR and LL remain separate.
"""
from pathlib import Path
import argparse,json
import numpy as np
from astropy.io import fits

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent.parent
ARCHIVE=ROOT/'gw019a_counterpart_test_20261204/archive'
JD0=2454624.5
IF0=1626990000.+np.array([0,7.5,16,23.5,32,39.5,48,55.5])*1e6
FREQUENCY=IF0[:,None]+np.arange(16)[None,:]*500000.

class Calibration:
    def __init__(self):
        h=fits.open(ARCHIVE/'gw019a.tasav.FITS.gz')
        cl=h['AIPS CL',3];self.cl={}
        mg=float(cl.header.get('MGMOD',1));mg=mg if mg>1e-5 else 1.
        for ant in range(1,23):
            a=cl.data[cl.data['ANTENNA NO.']==ant]
            a=a[np.argsort(a['TIME'],kind='stable')]
            self.cl[ant]={
              't':a['TIME'].astype('f4').astype('f8'),
              'g':np.stack([a[f'REAL{p}']+1j*a[f'IMAG{p}'] for p in (1,2)],-1).astype('c16')/mg,
              'd':np.stack([a[f'DELAY {p}'] for p in (1,2)],-1).astype('f8'),
              'r':np.stack([a[f'RATE {p}'] for p in (1,2)],-1).astype('f8'),
              'w':np.stack([a[f'WEIGHT {p}'] for p in (1,2)],-1).astype('f8'),
              'ref':np.stack([a[f'REFANT {p}'] for p in (1,2)],-1)}
        self.bp=np.full((23,8,16,2),np.nan+1j*np.nan,dtype='c16')
        for a in h['AIPS BP',1].data:
            ant=int(a['ANTENNA'])
            for p in (1,2):
                b=(a[f'REAL {p}']+1j*a[f'IMAG {p}']).reshape(8,16).astype('c16')
                b[a[f'WEIGHT {p}']<=0,:]=np.nan
                self.bp[ant,:,:,p-1]=b
        self.fg=h['AIPS FG',1].data.copy()
        self.nx=h['AIPS NX',1].data.copy()
        h.close()

    def antenna(self,ants,t,return_rate=False):
        """Interpolate delay/rate-aware complex phase and linear amplitude."""
        gains=np.full((len(t),8,2),np.nan+1j*np.nan,dtype='c16')
        delay=np.full((len(t),8,2),np.nan,dtype='f8')
        rates=np.full((len(t),8,2),np.nan,dtype='f8')
        for ant in np.unique(ants):
            ii=np.flatnonzero(ants==ant);a=self.cl[int(ant)];ts=t[ii]
            hi=np.searchsorted(a['t'],ts,side='right').clip(0,len(a['t'])-1)
            lo=(hi-1).clip(0,len(a['t'])-1)
            low=a['t'][lo];high=a['t'][hi]
            width=high-low
            w1=np.divide(high-ts,width,out=np.zeros_like(ts),where=width>0).clip(0,1)[:,None,None]
            w2=1-w1
            g1=a['g'][lo];g2=a['g'][hi];d1=a['d'][lo];d2=a['d'][hi];r1=a['r'][lo];r2=a['r'][hi]
            good1=np.isfinite(g1)&np.isfinite(d1)&np.isfinite(r1)&(a['w'][lo]>0)&(w1>0)
            good2=np.isfinite(g2)&np.isfinite(d2)&np.isfinite(r2)&(a['w'][hi]>0)&(w2>0)
            different=(a['ref'][lo]!=a['ref'][hi])&good1&good2
            good1&=~different|(w1>=w2);good2&=~different|(w2>w1)
            wt1=np.where(good1,np.where(good2,w1,1.),0.)
            wt2=np.where(good2,np.where(good1,w2,1.),0.)
            # CL contains gains whose phases are conjugated when applied.
            v1=np.where(good1,g1*np.exp(2j*np.pi*r1*(ts-low)[:,None,None]*86400*IF0[None,:,None]),0)
            v2=np.where(good2,g2*np.exp(2j*np.pi*r2*(ts-high)[:,None,None]*86400*IF0[None,:,None]),0)
            g=wt1*v1+wt2*v2; amp=wt1*np.abs(v1)+wt2*np.abs(v2)
            g*=np.divide(amp,np.abs(g),out=np.ones_like(amp),where=np.abs(g)>1e-20)
            g[~(good1|good2)]=np.nan
            gains[ii]=g
            delay[ii]=wt1*np.where(good1,d1,0)+wt2*np.where(good2,d2,0)
            rates[ii]=wt1*np.where(good1,r1,0)+wt2*np.where(good2,r2,0)
        return (gains,delay,rates) if return_rate else (gains,delay)

    def flags(self,ant1,ant2,t):
        out=np.zeros((len(t),8,16,2),bool)
        for f in self.fg:
            if f['SOURCE'] not in (0,1) or f['SUBARRAY']>1 or f['FREQ ID']>1:continue
            tr=f['TIME RANGE'];mask=(t>=tr[0])&(t<=tr[1])
            a,b=f['ANTS']
            if a>0 and b>0:mask&=((ant1==a)&(ant2==b))|((ant1==b)&(ant2==a))
            elif a>0:mask&=(ant1==a)|(ant2==a)
            elif b>0:mask&=(ant1==b)|(ant2==b)
            if not mask.any():continue
            fi,fe=f['IFS'];ci,ce=f['CHANS'];fi=max(1,fi);fe=8 if fe<=0 else min(8,fe);ci=max(1,ci);ce=16 if ce<=0 else min(16,ce)
            for p in range(2):
                if f['PFLAGS'][p]:out[mask,fi-1:fe,ci-1:ce,p]=True
        return out

    def apply(self,data,simulate_input_compression=False):
        base=data['BASELINE'].astype('i4');a1=base//256;a2=base%256
        day=data['DATE'].astype('f8')-JD0+data['TIME'].astype('f8')
        t=day.astype('f4').astype('f8')
        full=data['FLUX'].reshape(-1,8,16,4,3)
        f=full[:,:,:,:2,:]
        # FITLD reverses FITS-IDI complex phase convention on import.
        # Required by direct matching against the actual archived SPLIT.
        raw=f[...,0].astype('f8')-1j*f[...,1].astype('f8'); w=f[...,2].astype('f8')
        if simulate_input_compression:
            # Independent reproduction control only; never used for science.
            # NRAO ZUVPAK (copyright1995/1998): one MAXWT and MAXVIS scale
            # shared by every positive-weight correlation, including crosshands.
            valid=full[...,2]>0
            scale=np.max(np.where(valid[...,None],abs(full[...,:2]),0),axis=(1,2,3,4))/32760.
            inv=np.divide(1.,scale,out=np.ones_like(scale),where=scale>1e-10)
            rr=raw.real*inv[:,None,None,None];im=raw.imag*inv[:,None,None,None]
            rr=np.trunc(rr+np.copysign(.5,rr));im=np.trunc(im+np.copysign(.5,im))
            raw=(rr+1j*im)*scale[:,None,None,None]
            maxwt=np.max(np.where(valid,full[...,2],0),axis=(1,2,3))
            w=np.where(w>0,maxwt[:,None,None,None],0.)
        g1,d1,r1=self.antenna(a1,t,True);g2,d2,r2=self.antenna(a2,t,True)
        gain=np.conj(g1)*g2
        correction=gain[:,:,None,:]*np.exp(-2j*np.pi*(d1-d2)[:,:,None,:]*(np.arange(16)*500000.)[None,None,:,None])
        # AIPS additionally corrects the 1-second integration loss associated
        # with the fitted residual fringe rate. This is independent of sky
        # offset time smearing; the latter remains in the forward model.
        rate_sinc=np.sinc((r1-r2)*IF0[None,:,None]*data['INTTIM'][:,None,None])
        correction/=rate_sinc[:,:,None,:]
        with np.errstate(invalid='ignore',divide='ignore'):
            correction/=self.bp[a1]*np.conj(self.bp[a2])
        vis=raw*correction
        # AIPS scales weights for CL amplitudes, but not BP amplitudes.
        w/=np.abs(gain[:,:,None,:])**2
        bad=self.flags(a1,a2,t)|~np.isfinite(vis)|~np.isfinite(w)|(w<=0)
        # Quantized zero correlations in AIPS remain valid if their original
        # weight was positive; dropping them biases the channel average.
        if not simulate_input_compression:
            bad|=((raw.real==0)&(raw.imag==0))
        w[bad]=0;vis[bad]=0
        # Propagate the complete complex correction for a physically consistent
        # relative inverse variance. This differs from legacy AIPS weighting.
        bp_power=abs(self.bp[a1]*np.conj(self.bp[a2]))**2
        noise_weight=np.where(bad,0,w*bp_power*rate_sinc[:,:,None,:]**2)
        uvw=np.stack([data[k] for k in ('UU--SIN','VV--SIN','WW--SIN')],1).astype('f8')
        scans=np.full(len(day),-1,dtype='i2')
        for i,x in enumerate(self.nx):
            if x['SOURCE ID']==1:
                m=np.abs(day-x['TIME'])<=x['TIME INTERVAL']/2+1/86400
                scans[m]=i+1
        return {'time_jd':JD0+day,'time_day':day,'ant1':a1.astype('i2'),'ant2':a2.astype('i2'),
                'uvw_seconds':uvw,'vis_rrll':vis.astype('c8'),'weights_rrll':w.astype('f4'),
                'weights_noise_rrll':noise_weight.astype('f4'),
                'cl_delay_diff_seconds':d1-d2,'cl_rate_diff_seconds_per_second':r1-r2,
                'rate_decorrelation_factor':1/rate_sinc,'integration_seconds':data['INTTIM'].astype('f4'),
                'scan_id':scans,'channel_frequency_hz':FREQUENCY,'channel_width_hz':np.array(500000.)}

def averaged(chunk):
    w=chunk['weights_rrll'];ws=w.sum(2);v=(chunk['vis_rrll']*w).sum(2)
    return np.divide(v,ws,out=np.zeros_like(v),where=ws>0),ws

def load_reference():
    h=fits.open(ARCHIVE/'gw019a_MG0414.UVDATA.FITS',memmap=True);d=h[0].data
    day=d.par('DATE')-JD0;bl=d.par('BASELINE').astype('i8')
    keys=np.rint(day*86400*2).astype('i8')*10000+bl
    order=np.argsort(keys,kind='stable')
    return h,keys[order],order

def compare(chunk,reference):
    h,keys,order=reference
    rk=np.rint(chunk['time_day']*86400*2).astype('i8')*10000+chunk['ant1']*256+chunk['ant2']
    ix=np.searchsorted(keys,rk).clip(0,len(keys)-1);ok=keys[ix]==rk
    ri=order[ix[ok]].copy();pred,pw=averaged(chunk);pred=pred[ok];pw=pw[ok]
    # Fifty archived keys have two rows with complementary channel/IF support.
    # Match the flag pattern, rather than arbitrarily taking the first row.
    nmatch=np.searchsorted(keys,rk[ok],side='right')-ix[ok]
    for j in np.flatnonzero(nmatch>1):
        candidates=order[ix[ok][j]:ix[ok][j]+nmatch[j]]
        rr=h[0].data.data[candidates].reshape(-1,8,4,3)[:,:,:2,:]
        mismatch=np.sum((rr[...,2]>0)!=(pw[j]>0),axis=(1,2))
        ri[j]=candidates[np.argmin(mismatch)]
    rd=h[0].data.data[ri].reshape(-1,8,4,3)[:,:,:2,:];rv=rd[...,0]+1j*rd[...,1];rw=rd[...,2]
    m=(pw>0)&(rw>0)
    z=pred[m];r=rv[m];weight=rw[m]; diff=z-r
    ratio=np.abs(z)/(np.abs(r)+1e-30)
    uv=np.stack([h[0].data.par(x)[ri] for x in ['UU---SIN','VV---SIN','WW---SIN']],1)
    all_pw=averaged(chunk)[1]
    metrics={'rows_raw':len(rk),'rows_matched':int(ok.sum()),'unmatched_rows_with_positive_weights':int(np.any(all_pw[~ok]>0,axis=(1,2)).sum()),'matched_good_cells':int(m.sum()),
      'matched_flag_disagreement':int(np.sum((pw>0)!=(rw>0))),
      'uvw_max_abs_difference_seconds':float(np.max(np.abs(chunk['uvw_seconds'][ok]-uv))) if ok.any() else None,
      'relative_complex_rms':float(np.sqrt(np.sum(weight*abs(diff)**2)/np.sum(weight*abs(r)**2))) if m.any() else None,
      'relative_conjugated_rms':float(np.sqrt(np.sum(weight*abs(z-np.conj(r))**2)/np.sum(weight*abs(r)**2))) if m.any() else None,
      'amplitude_ratio_quantiles':np.quantile(ratio,[.01,.5,.99]).tolist() if m.any() else [],
      'phase_difference_deg_quantiles':np.quantile(np.angle(z*np.conj(r))*180/np.pi,[.01,.5,.99]).tolist() if m.any() else [],
      'weight_ratio_quantiles':np.quantile(pw[m]/rw[m],[.01,.5,.99]).tolist() if m.any() else []}
    cw=np.minimum(pw[m],rw[m])
    metrics['native_weighted_error_power']=float(np.sum(cw*abs(diff)**2))
    metrics['native_weighted_reference_power']=float(np.sum(cw*abs(r)**2))
    metrics['native_weighted_relative_complex_rms']=float(np.sqrt(np.sum(cw*abs(diff)**2)/np.sum(cw*abs(r)**2))) if np.sum(cw*abs(r)**2)>0 else None
    return metrics,(ok,ri,pred,pw,rv,rw)

def main():
    ap=argparse.ArgumentParser();ap.add_argument('file');ap.add_argument('--limit',type=int,default=10000);ap.add_argument('--save',action='store_true');args=ap.parse_args()
    p=Path(args.file);cal=Calibration();h=fits.open(p,memmap=True);d=h['UV_DATA'].data
    inds=np.flatnonzero((d['SOURCE_ID']==1)&(d['BASELINE']//256!=d['BASELINE']%256))
    if args.limit>0:inds=inds[:args.limit]
    chunk=cal.apply(d[inds]);chunk['raw_row']=inds
    ref=load_reference();metrics,_=compare(chunk,ref)
    print(json.dumps(metrics,indent=2));(HERE/(p.name+'.validation.json')).write_text(json.dumps(metrics,indent=2))
    if args.save:np.savez(HERE/(p.name+'.calibrated.npz'),**chunk)
    ref[0].close();h.close()
if __name__=='__main__':main()
