"""Build bounded native-channel chunks from checksum-verified IDI files.

Repeated execution resumes at whole-file receipt. No source model is used.
The manifest explicitly keeps archived calibration, native correlator weights,
and quality limitations separate from any subsequent sky/self-calibration fit.
"""
from calibrate_idi import *
import hashlib,time

def file_hash(p):
    x=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(8*1024**2),b''):x.update(b)
    return x.hexdigest()

def main():
    out=HERE/'chunks_v2';out.mkdir(exist_ok=True)
    cal=Calibration();ref=load_reference()
    receipts=sorted((HERE.parent/'raw').glob('gw019a_1_1.IDI*.receipt.json'),key=lambda p:int(p.name.split('.IDI')[1].split('.')[0]))
    manifest={'schema_version':2,'phase_center_deg':[63.6571958333,5.57861166667],
      'antenna_ids':'original AIPS 1-based','polarizations':['RR','LL'],
      'vis_convention':'matches AIPS SPLIT; conjugate of original FITS-IDI complex convention',
      'uvw_units':'seconds; multiply by channel_frequency_hz for wavelengths',
      'weights':'native positive correlator weights divided by CL baseline amplitude squared; AIPS convention does not apply BP amplitude to weights; absolute variance scale unvalidated',
      'weights_noise_rrll':'relative inverse variance propagated through full CL/BP/fringe-rate amplitude correction; preferred statistical weight for science',
      'conditional_response':'for sky phase exp(-2pi i nu*tau_sky), residual time response sinc((nu*cl_rate_diff - sky_rate_hz)*integration_seconds)/sinc(nu*cl_rate_diff*integration_seconds); native channel delay response sinc((cl_delay_diff-tau_sky)*500000), no delay decorrelation amplitude correction was applied',
      'scan_id':'AIPS NX 1-based row; -1 if not covered',
      'channel_width_hz':500000,'channel_frequency_hz':FREQUENCY.tolist(),
      'calibration':'archived CL3 + BP1 + FG1; no new target selfcal; no absolute crosshand/polarization calibration',
      'files':[]}
    for receipt in receipts:
        p=receipt.with_suffix('').with_suffix('');done=HERE/(p.name+'.stream_v2.json')
        if done.exists():
            manifest['files'].append(json.loads(done.read_text()));continue
        h=fits.open(p,memmap=True);d=h['UV_DATA'].data
        inds=np.flatnonzero((d['SOURCE_ID']==1)&(d['BASELINE']//256!=d['BASELINE']%256))
        rec={'native_file':p.name,'native_sha256':json.loads(receipt.read_text()).get('sha256'),'rows_target_cross':len(inds),'rows_kept':0,'chunks':[],'validation':[]}
        for start in range(0,len(inds),20000):
            ix=inds[start:start+20000];c=cal.apply(d[ix]);c['raw_row']=ix
            # Deterministic validation subsample, independent of positions or flux model.
            vi=np.arange(0,len(ix),max(1,len(ix)//2000))
            sample={k:v[vi] if k not in ['channel_frequency_hz','channel_width_hz'] else v for k,v in c.items()}
            metrics,_=compare(sample,ref);rec['validation'].append(metrics)
            keep=np.any(c['weights_rrll']>0,axis=(1,2,3))
            if not keep.any():continue
            for k in list(c):
                if k not in ['channel_frequency_hz','channel_width_hz']:c[k]=c[k][keep]
            c['idi_number']=np.array(int(p.name.split('.IDI')[-1]),dtype='i2')
            dest=out/(p.name+f'.{start//20000:03d}.npz')
            np.savez(dest,**c)
            rec['rows_kept']+=int(keep.sum());rec['chunks'].append({'path':str(dest),'rows':int(keep.sum()),'bytes':dest.stat().st_size,'sha256':file_hash(dest)})
        h.close();done.write_text(json.dumps(rec,indent=2));manifest['files'].append(rec)
        (HERE/'STREAM_MANIFEST_V2.json').write_text(json.dumps(manifest,indent=2))
        print(p.name,'kept',rec['rows_kept'],'chunks',len(rec['chunks']),flush=True)
    manifest['total_rows']=sum(f['rows_kept'] for f in manifest['files'])
    manifest['total_chunks']=sum(len(f['chunks']) for f in manifest['files'])
    manifest['complete_18_idi']=len(manifest['files'])==18
    (HERE/'STREAM_MANIFEST_V2.json').write_text(json.dumps(manifest,indent=2))
    ref[0].close();print('COMPLETE',len(manifest['files']),manifest['total_rows'],manifest['total_chunks'],flush=True)

if __name__=='__main__':main()
