"""Independent same-baseline time-difference noise audit, no counterpart inputs."""
from pathlib import Path
import json,hashlib,time,sys
import numpy as np
HERE=Path(__file__).resolve().parent
CAL=HERE.parent/'calibration_import'
ALPHA_RADIOMETER=1/(2*500000.*1.)
ARCSEC=np.pi/(180*3600)
def stats(z):
    z=np.asarray(z);z=z[np.isfinite(z)]
    if not len(z):return {'count':0}
    center=np.median(z.real)+1j*np.median(z.imag)
    zz=z-center;power=abs(zz)**2
    alpha=float(np.median(power)/(2*np.log(2)))
    mad_real=float((np.median(abs(zz.real))/.6744897501960817)**2)
    mad_imag=float((np.median(abs(zz.imag))/.6744897501960817)**2)
    norm=power/(2*alpha)
    return {'count':len(z),'alpha_complex_median':alpha,'alpha_over_1_over_2BT':alpha/ALPHA_RADIOMETER,
            'alpha_real_MAD':mad_real,'alpha_imag_MAD':mad_imag,'mean_power_over2':float(np.mean(power)/2),
            'center_real_imag':[float(center.real),float(center.imag)],
            'normalized_complex_power_quantiles':np.quantile(norm,[.5,.9,.99,.999,1]).tolist(),
            'fraction_above_exponential_99p9':float(np.mean(norm>np.log(1000))),
            'fraction_above_exponential_99p99':float(np.mean(norm>np.log(10000))),
            'fraction_power_in_top_0p1_percent':float(power[power>=np.quantile(power,.999)].sum()/power.sum())}
def correlation(x,y):
    good=np.isfinite(x)&np.isfinite(y);x=np.asarray(x)[good];y=np.asarray(y)[good]
    if not len(x):return {'pairs':0}
    x=x-(np.median(x.real)+1j*np.median(x.imag));y=y-(np.median(y.real)+1j*np.median(y.imag))
    def corr(a,b):
        r=np.mean(a*b.conj())/np.sqrt(np.mean(abs(a)**2)*np.mean(abs(b)**2))
        return [float(r.real),float(r.imag),float(abs(r))]
    # Winsorization is for this robust statistic only, never a visibility flag.
    sx=np.sqrt(np.median(abs(x)**2)/np.log(2));sy=np.sqrt(np.median(abs(y)**2)/np.log(2))
    xc=x*np.minimum(1,4*sx/np.maximum(abs(x),1e-30));yc=y*np.minimum(1,4*sy/np.maximum(abs(y),1e-30))
    return {'pairs':len(x),'untrimmed_real_imag_abs':corr(x,y),'winsor4_complexRMS_real_imag_abs':corr(xc,yc)}
def main():
    started=time.time();manifest_path=CAL/'STREAM_MANIFEST_V2.json';blob=manifest_path.read_bytes();manifest=json.loads(blob)
    assert manifest['schema_version']==2 and manifest['complete_18_idi']
    (HERE/'NOISE_INPUT_MANIFEST.json').write_bytes(blob)
    z2s=[];z1s=[];legacy=[];clipped=[];metadata=[];bounds=[];inventory=[];rotation=[];responses=[];stokes_i=[];band_i=[]
    for record in manifest['files']:
        entry=record['chunks'][len(record['chunks'])//2];path=Path(entry['path']);d=dict(np.load(path))
        sec=np.rint(d['time_day']*86400-.5).astype(np.int64)
        base=d['ant1'].astype(int)*256+d['ant2'];scan=d['scan_id'].astype(int)
        order=np.lexsort((sec,scan,base));bs=base[order];ts=sec[order];sc=scan[order]
        center=np.arange(1,len(order)-1)
        good=(bs[:-2]==bs[1:-1])&(bs[1:-1]==bs[2:])&(sc[:-2]==sc[1:-1])&(sc[1:-1]==sc[2:])&(sc[1:-1]>=0)
        good&=(ts[1:-1]-ts[:-2]==1)&(ts[2:]-ts[1:-1]==1)&(ts[1:-1]%3==1)
        candidates=center[good]
        if not len(candidates):continue
        anchor=np.unique(np.linspace(0,max(0,len(candidates)-2),min(200,len(candidates)),dtype=int))
        choose=np.unique(np.r_[anchor,np.minimum(anchor+1,len(candidates)-1)])
        c=candidates[choose];im,ic,ip=order[c-1],order[c],order[c+1]
        vm,vc,vp=[d['vis_rrll'][ii].astype(complex) for ii in [im,ic,ip]]
        wm,wc,wp=[d['weights_noise_rrll'][ii].astype(float) for ii in [im,ic,ip]]
        valid=(wm>0)&(wc>0)&(wp>0)&np.isfinite(vm)&np.isfinite(vc)&np.isfinite(vp)
        inv=lambda w:np.divide(1.,w,out=np.full_like(w,np.inf),where=w>0)
        variance=inv(wm)+4*inv(wc)+inv(wp)
        diff2=vm-2*vc+vp;diff1=vc-vm
        z2=np.where(valid,diff2/np.sqrt(variance),np.nan+1j*np.nan)
        z1=np.where(valid,diff1/np.sqrt(inv(wm)+inv(wc)),np.nan+1j*np.nan)
        lw=[d['weights_rrll'][ii].astype(float) for ii in [im,ic,ip]]
        zl=np.where(valid,diff2/np.sqrt(inv(lw[0])+4*inv(lw[1])+inv(lw[2])),np.nan+1j*np.nan)
        within10=(abs(vm)<=10)&(abs(vc)<=10)&(abs(vp)<=10)
        z2s.append(z2);z1s.append(z1);legacy.append(zl);clipped.append(np.where(within10,z2,np.nan+1j*np.nan))
        igood=valid.all(axis=-1)
        iz=(diff2[...,0]+diff2[...,1])/np.sqrt(variance[...,0]+variance[...,1])
        stokes_i.append(np.where(igood,iz,np.nan+1j*np.nan))
        iw=[];iv=[];support=[]
        for vv,ww in [(vm,wm),(vc,wc),(vp,wp)]:
            goodhand=(ww>0).all(axis=-1)&np.isfinite(vv).all(axis=-1)
            wi=np.divide(4.,inv(ww[...,0])+inv(ww[...,1]),out=np.zeros_like(ww[...,0]),where=goodhand)
            total=wi.sum(axis=2);averaged=np.divide((wi*(vv[...,0]+vv[...,1])/2).sum(axis=2),total,out=np.zeros_like(total,dtype=complex),where=total>0)
            iw.append(total);iv.append(averaged);support.append(goodhand)
        stable=(support[0]==support[1]).all(axis=2)&(support[1]==support[2]).all(axis=2)&(support[1].sum(axis=2)>=8)
        ib=(iv[0]-2*iv[1]+iv[2])/np.sqrt(inv(iw[0])+4*inv(iw[1])+inv(iw[2]))
        band_i.append(np.where(stable,ib,np.nan+1j*np.nan))
        meta=np.c_[base[ic],sec[ic],scan[ic],np.full(len(ic),int(d['idi_number']))];metadata.append(meta)
        # Conservative source-curvature bound for total flux1Jy inside a3arcsec field.
        uvw=d['uvw_seconds'];freq=d['channel_frequency_hz'];radius=3*ARCSEC
        first=(uvw[ip]-uvw[im])/2
        omega=2*np.pi/86164.0905;dec=np.deg2rad(5.57861166667);u,v,w=uvw[ic].T
        predicted=omega*np.c_[w*np.cos(dec)-v*np.sin(dec),u*np.sin(dec),-u*np.cos(dec)]
        pu,pv,pw=predicted.T
        second=omega*np.c_[pw*np.cos(dec)-pv*np.sin(dec),pu*np.sin(dec),-pu*np.cos(dec)]
        phase_step=2*np.pi*(np.hypot(predicted[:,0],predicted[:,1])*radius+abs(predicted[:,2])*radius**2/2)[:,None,None]*freq
        phase_curve=2*np.pi*(np.hypot(second[:,0],second[:,1])*radius+abs(second[:,2])*radius**2/2)[:,None,None]*freq
        sky_bound=phase_step**2+phase_curve
        bound=np.where(valid,sky_bound[...,None]/np.sqrt(variance*ALPHA_RADIOMETER),np.nan)
        bounds.append(bound)
        # Check Earth-rotation uvw derivative sign against the actual metadata.
        rotation.append({'file':record['native_file'],'samples':len(ic),'relative_RMS_derivative_error':float(np.sqrt(np.mean((first-predicted)**2)/np.mean(first**2))),
                         'relative_RMS_if_sign_reversed':float(np.sqrt(np.mean((first+predicted)**2)/np.mean(first**2)))})
        # Geometry-only response sample, no target or counterpart coordinates used.
        take=ic[np.linspace(0,len(ic)-1,min(12,len(ic)),dtype=int)]
        for r in take:
            for band in [0,3,5]:
                channel=7
                if np.all(d['weights_noise_rrll'][r,band,channel]>0):
                    responses.append({'uvw_seconds':uvw[r].tolist(),'frequency_hz':float(freq[band,channel]),
                                      'delay':d['cl_delay_diff_seconds'][r,band].tolist(),
                                      'rate':d['cl_rate_diff_seconds_per_second'][r,band].tolist(),
                                      'restoration':d['rate_decorrelation_factor'][r,band].tolist(),
                                      'integration_s':float(d['integration_seconds'][r])})
        inventory.append({'path':str(path),'manifest_sha256':entry['sha256'],'rows':len(sec),'available_disjoint_triplets':len(candidates),'selected_triplets':len(ic)})
        print(json.dumps({'file':record['native_file'],'triplets':len(ic),'elapsed_s':time.time()-started}),flush=True)
    z2=np.concatenate(z2s);z1=np.concatenate(z1s);zl=np.concatenate(legacy);zc=np.concatenate(clipped)
    zi=np.concatenate(stokes_i);zb=np.concatenate(band_i)
    meta=np.concatenate(metadata);bound=np.concatenate(bounds)
    byif=[];bybase=[]
    for band in range(8):
        for hand in range(2):
            byif.append({'IF':band+1,'hand':['RR','LL'][hand],'second_time_difference':stats(z2[:,band,:,hand]),
                         'first_time_difference':stats(z1[:,band,:,hand]),'legacy_weight_second_difference':stats(zl[:,band,:,hand]),
                         'fixed_amplitude10_sensitivity':stats(zc[:,band,:,hand]),
                         'channel_correlations':{str(lag):correlation(z2[:,band,:-lag,hand],z2[:,band,lag:,hand]) for lag in [1,2,4]},
                         'source_curvature_bound_over_predicted_noise_per_Jy_quantiles':np.nanquantile(bound[:,band,:,hand],[.5,.9,.99,1]).tolist()})
    for base in np.unique(meta[:,0]):
        mask=meta[:,0]==base
        bybase.append({'baseline':int(base),'antenna_ids':[int(base//256),int(base%256)],
                       'IF1to6':stats(z2[mask,:6]),'IF1to6_fixed_amplitude10':stats(zc[mask,:6]),
                       'IF1to6_StokesI':stats(zi[mask,:6]),'IF1to6_channel_averaged_StokesI':stats(zb[mask,:6]),
                       'channel1_correlation_IF1to6':correlation(z2[mask,:6,:-1],z2[mask,:6,1:])})
    order=np.lexsort((meta[:,1],meta[:,2],meta[:,0]));m=meta[order];zz=z2[order]
    pairs=(m[:-1,0]==m[1:,0])&(m[:-1,2]==m[1:,2])&(m[1:,1]-m[:-1,1]==3)
    autocorr=correlation(zz[:-1,:6][pairs],zz[1:,:6][pairs])
    out={'scope':'Independent noise-only selection; no counterpart positions, fitted source parameters or image pixels read',
         'manifest_sha256':hashlib.sha256(blob).hexdigest(),'complete18_manifest':True,'chunk_selection':'One middle chunk per IDI; up to200 deterministic adjacent pairs of disjoint3second triplets per chunk',
         'second_difference':'D=V(t-1)-2V(t)+V(t+1); normalize by sqrt(1/wprev+4/wmid+1/wnext)',
         'alpha_definition':'Var(Re(noise))=Var(Im(noise))=alpha/weights_noise_rrll; E|complexnoise|^2=2alpha/weight',
         'reference_alpha_1_over_2BT':ALPHA_RADIOMETER,'primary_robust_estimator':'median(|normalizedD-center|^2)/(2ln2); phase-isotropic complex Gaussian reference only',
         'total_selected_triplets':len(meta),'global_IF1to6':stats(z2[:,:6]),'global_IF1to6_first_difference':stats(z1[:,:6]),
         'global_IF1to6_StokesI':stats(zi[:,:6]),'global_IF1to6_channel_averaged_StokesI':stats(zb[:,:6]),
         'channel_average_condition':'Equal-hand I then noise-weighted channel average; same positive-support mask across3times and at least8valid channels; independently weighted variance denominator for diagnostic correlation inflation only',
         'StokesI_by_IF':[{'IF':k+1,'native_channel':stats(zi[:,k]),'channel_average':stats(zb[:,k])} for k in range(8)],
         'global_IF1to6_amplitude10':stats(zc[:,:6]),'by_IF_hand':byif,'by_baseline':bybase,
         'RR_LL_noise_correlation_IF1to6':correlation(z2[:,:6,:,0],z2[:,:6,:,1]),
         'disjoint_triplet_time3seconds_correlation_IF1to6':autocorr,
         'UVW_derivative_check':rotation,'inventory':inventory,'response_geometry_samples':responses,
         'caveats':['Subset of each file, not all samples; central robust scale does not certify Gaussian tails.',
                    'Second differences suppress smooth sky/gain drift, but rapid residual instrumental errors can remain.',
                    '3arcsec source-curvature bound uses analytic Earth rotation (avoids second-differencing float32 UVW quantization), is per1Jy of total positive compact sky flux and excludes unmodeled gain variability.',
                    'Winsorization is diagnostic only; no visibility flags or weights are changed.'],
         'elapsed_seconds':time.time()-started}
    (HERE/'NOISE_AUDIT.json').write_text(json.dumps(out,indent=2)+'\n')
    print(json.dumps({k:out[k] for k in ['total_selected_triplets','global_IF1to6','global_IF1to6_first_difference','RR_LL_noise_correlation_IF1to6','disjoint_triplet_time3seconds_correlation_IF1to6','elapsed_seconds']},indent=2))
if __name__=='__main__':main()
