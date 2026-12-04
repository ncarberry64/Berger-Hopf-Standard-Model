"""Evaluate a frozen subset fit on every valid native sample, without refitting."""
from pathlib import Path
import argparse,json,time
import numpy as np
from data_adapter import flatten_chunk
from solver import apply_fit
HERE=Path(__file__).resolve().parent

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--prefix',default='BASELINE');ap.add_argument('--batch',type=int,default=60000);args=ap.parse_args()
    start=time.time();result=json.loads((HERE/f'{args.prefix}_SUMMARY.json').read_text())
    result.update(dict(np.load(HERE/f'{args.prefix}_FIT.npz')))
    original=dict(np.load(HERE/f'{args.prefix}_DATA.npz'))
    result.setdefault('gain_bin_origin_s',float(original['time_s'].min()))
    scans=np.unique(original['scan_id']);p=result['fixed_protocol']
    paths=json.loads((HERE/'BASELINE_CHUNKS.json').read_text())
    accum={name:np.zeros(8) for name in ['all','training','tuning_baselines','test_baselines','test_scans']}
    channel={};total=0;validtotal=0
    for chunkno,path in enumerate(paths):
        data=flatten_chunk(path);n=len(data['vis']);total+=n
        for begin in range(0,n,args.batch):
            d={k:v[begin:begin+args.batch] for k,v in data.items()}
            r=apply_fit(d,result);good=r['valid_sample_gains'];validtotal+=int(good.sum())
            predicted=r['gain_factors']*r['model'];observed=d['vis'];w=d['weight']
            bh=(17*np.minimum(d['ant1'],d['ant2'])+31*np.maximum(d['ant1'],d['ant2']))%p['baseline_modulus']
            ranks=np.searchsorted(scans,d['scan_id'])
            if not np.all(scans[ranks]==d['scan_id']):raise ValueError('Full data contains an unpartitioned scan')
            held=ranks%p['held_scan_modulus']==p['held_scan_residue']
            tune=(~held)&(bh==p['tuning_baseline_residue']);test=(~held)&(bh==p['test_baseline_residue'])
            masks={'all':np.ones(len(w),bool),'training':(~held)&~tune&~test,'tuning_baselines':tune,'test_baselines':test,'test_scans':held}
            for name,m in masks.items():
                use=m&good;ww=w[use];v=observed[use];model=predicted[use];initial=r['model'][use]
                accum[name]+=np.array([m.sum(),use.sum(),ww.sum(),np.sum(ww*abs(v-model)**2),np.sum(ww*abs(v)**2),np.sum(ww*abs(model)**2),np.sum(ww*np.real(model.conj()*v)),np.sum(ww*abs(v-initial)**2)])
            for band in np.unique(d['if_id']):
                for ch in np.unique(d['channel_id']):
                    use=good&(d['if_id']==band)&(d['channel_id']==ch)&test
                    if not use.any():continue
                    key=f'{band}:{ch}';ww=w[use];v=observed[use];model=predicted[use]
                    values=np.array([use.sum(),ww.sum(),np.sum(ww*abs(v-model)**2),np.sum(ww*np.real(model.conj()*v)),np.sum(ww*abs(model)**2)])
                    channel[key]=channel.get(key,np.zeros(5))+values
        if chunkno%10==0:print(json.dumps({'chunks':chunkno+1,'total_chunks':len(paths),'native_samples':total,'seconds':time.time()-start}),flush=True)
    metrics={}
    for key,v in accum.items():
        metrics[key]={'requested_samples':int(v[0]),'evaluated_samples':int(v[1]),'sum_relative_weight':v[2],
          'weighted_mse':v[3]/v[2],'weighted_data_power':v[4]/v[2],'weighted_model_power':v[5]/v[2],
          'weighted_coherent_model_correlation':v[6]/np.sqrt(v[4]*v[5]),'weighted_model_projection':v[6]/v[5],
          'weighted_mse_before_residual_gain_correction':v[7]/v[2]}
    report={'scope':'Frozen subset fit evaluated on all valid IF1-6 V2 native channels; no full-data refitting',
      'prefix':args.prefix,'chunks':len(paths),'total_native_samples':total,'valid_gain_samples':validtotal,
      'metrics':metrics,'held_baseline_per_IF_channel':{k:dict(samples=int(v[0]),weighted_mse=v[2]/v[1],coherent_projection=v[3]/v[4]) for k,v in channel.items()},
      'elapsed_seconds':time.time()-start,'caveat':'Relative weights are not assumed to be absolutely calibrated inverse noise variance; phase-only gains and fixed published source supports remain conditional.'}
    (HERE/f'{args.prefix}_FULL_NATIVE_EVALUATION.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report['metrics'],indent=2),flush=True)

if __name__=='__main__':main()
