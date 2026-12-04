"""Compact FITS-IDI metadata inspection, original files remain unchanged."""
from pathlib import Path
import json,sys,numpy as np
from astropy.io import fits
HERE=Path(__file__).resolve().parent
def aslist(v):
    if isinstance(v,np.ndarray):return v.tolist()
    if isinstance(v,np.generic):return v.item()
    return v
def inspect(path):
    with fits.open(path,memmap=True) as h:
        h.verify('exception');uv=h['UV_DATA'];d=uv.data;header=uv.header
        columns=[{'name':x.name,'format':x.format,'unit':x.unit,'dim':x.dim} for x in uv.columns]
        source=[{k:aslist(r[k]) for k in ['SOURCE_ID','SOURCE','QUAL','RAEPO','DECEPO','FREQOFF']} for r in h['SOURCE'].data]
        counts={int(k):int(n) for k,n in zip(*np.unique(d['SOURCE_ID'],return_counts=True))}
        frequency=[{k:aslist(r[k]) for k in h['FREQUENCY'].columns.names} for r in h['FREQUENCY'].data]
        times=d['DATE']+d['TIME'];sample=d['FLUX'][::max(1,len(d)//10000)]
        w=sample[...,2];vis=np.hypot(sample[...,0],sample[...,1])
        keys=['OBJECT','OBSERVER','DATE-OBS','REF_FREQ','REF_PIXL','CHAN_BW','NO_CHAN','NO_BAND','NO_STKD','STK_1','BUNIT']
        out={'file':path.name,'bytes':path.stat().st_size,'fits_verify':'passed',
             'HDUs':[{'name':x.name,'rows':len(x.data) if x.data is not None else 0} for x in h],
             'UV_header':{k:header.get(k) for k in keys},'UV_columns':columns,
             'FLUX_numpy_shape':list(d['FLUX'].shape),'FLUX_axes':'row, singleton DEC, singleton RA, band/IF, channel, RR/LL/RL/LR, real/imag/weight',
             'sources':source,'source_row_counts':counts,'frequency':frequency,
             'integration_seconds':np.unique(d['INTTIM']).tolist(),'JD_range':[float(times.min()),float(times.max())],
             'baseline_count':len(np.unique(d['BASELINE'])),'all_row_freqids':np.unique(d['FREQID']).tolist(),
             'sampled_flux_rows':len(sample),'sampled_data_finite':bool(np.isfinite(sample).all()),
             'sampled_weight_quantiles':np.quantile(w,[0,.1,.5,.9,.99,1]).tolist(),
             'sampled_zero_weight_fraction':float(np.mean(w==0)),'sampled_negative_weight_fraction':float(np.mean(w<0)),
             'sampled_visibility_amplitude_quantiles_uncalibrated':np.quantile(vis,[0,.1,.5,.9,.99,1]).tolist(),
             'uv_history':list(header.get('HISTORY',[]))}
        return out
def main():
    paths=[HERE/x for x in sys.argv[1:]] if len(sys.argv)>1 else sorted(HERE.glob('gw019a_1_1.IDI*'),key=lambda p:p.name)
    paths=[p for p in paths if p.name.rsplit('IDI',1)[-1].isdigit()]
    results=[]
    for p in paths:
        record=inspect(p);results.append(record)
        (HERE/(p.name+'.inspection.json')).write_text(json.dumps(record,indent=2)+'\n')
        print(json.dumps({k:record[k] for k in ['file','fits_verify','FLUX_numpy_shape','source_row_counts','JD_range','sampled_data_finite','sampled_zero_weight_fraction']}),flush=True)
    (HERE/'RAW_FITS_INSPECTION.json').write_text(json.dumps(results,indent=2)+'\n')
if __name__=='__main__':main()
