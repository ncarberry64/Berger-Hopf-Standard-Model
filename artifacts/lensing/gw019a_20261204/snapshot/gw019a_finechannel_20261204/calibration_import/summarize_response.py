from calibrate_idi import *
m=json.loads((HERE/'STREAM_MANIFEST_V2.json').read_text())
tot=0.; rate_bins=np.zeros(3);delay_bins=np.zeros(3);max_delay=0.;max_ratefac=0.;n_good=0
for f in m['files']:
    for r in f['chunks']:
        with np.load(r['path']) as d:
            w=d['weights_noise_rrll'].astype('f8').sum(2)
            t=abs(d['rate_decorrelation_factor']-1)
            b=abs(1-np.sinc(d['cl_delay_diff_seconds']*500000))
            good=w>0;tot+=w.sum();n_good+=good.sum()
            for i,threshold in enumerate([.001,.01,.1]):
                rate_bins[i]+=w[(t>threshold)&good].sum();delay_bins[i]+=w[(b>threshold)&good].sum()
            max_delay=max(max_delay,float(np.max(abs(d['cl_delay_diff_seconds'][good]))))
            max_ratefac=max(max_ratefac,float(np.max(abs(d['rate_decorrelation_factor'][good]))))
out={'threshold_fractional_change':[.001,.01,.1],'relative_noise_weight_fraction_above_rate_correction':(rate_bins/tot).tolist(),
 'relative_noise_weight_fraction_above_phasecenter_channel_delay_loss':(delay_bins/tot).tolist(),
 'maximum_abs_valid_delay_seconds':max_delay,'maximum_abs_valid_rate_decorrelation_factor':max_ratefac,
 'good_row_IF_hand_cells':int(n_good),'relative_weight_sum':tot,
 'caveat':'Rectangular0.5MHz channel approximation. Phasecenter channel delay attenuation is not corrected in archived CL/BP application. Absolute noise-weight scale remains unverified.'}
(HERE/'INSTRUMENT_RESPONSE_SUMMARY.json').write_text(json.dumps(out,indent=2));print(json.dumps(out,indent=2))
