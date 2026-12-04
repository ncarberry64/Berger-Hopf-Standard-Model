"""Descriptive expected complex-MSE noise contribution, not goodness-of-fit."""
from pathlib import Path
import json,hashlib
import numpy as np
from paired_predictive_loss import split_masks
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent
noise_path=ROOT/'raw/NOISE_AUDIT.json'
noise=json.loads(noise_path.read_text())
global_stat=noise['global_IF1to6_StokesI']
by_baseline={int(r['baseline']):r['IF1to6_StokesI'] for r in noise['by_baseline'] if r.get('IF1to6_StokesI',{}).get('count',0)>=100}
out={'classification':'Descriptive central-noise scale and second-moment sensitivity, NOT calibrated goodness-of-fit significance',
     'noise_input_sha256':hashlib.sha256(noise_path.read_bytes()).hexdigest(),
     'formula':'Expected weighted complex MSE = 2*sum(alpha_i)/sum(weight_i), when each real/imag marginal noise variance is alpha_i/weight_i.',
     'caveats':['Triplet-derived alpha estimates are transferred from a subset, not measured directly for this test mask.',
                'Median-based central alpha does not capture all heavy-tailed variance; raw second moment can include sky/gain variation.',
                'Correlations and calibration overlap affect uncertainty and fitted residuals; no chi-square/p-value is justified.',
                'Baseline estimates with fewer than100 I differences fall back to the global estimate; this threshold is fixed for stability, not inferred from residuals.',
                'This is an approximate thermal contribution, not a rigorous lower bound after data-dependent fitting.'],
     'datasets':[]}
for prefix in ['POSITIVE_SKY','POSITIVE_SKY600K']:
    path=ROOT/'extended'/f'{prefix}_DATA.npz'
    d=dict(np.load(path));f=dict(np.load(ROOT/'extended'/f'{prefix}_FIT.npz'))
    s=json.loads((ROOT/'extended'/f'{prefix}_SUMMARY.json').read_text())
    masks=split_masks(d,s['fixed_protocol'])
    code=(np.minimum(d['ant1'],d['ant2'])+1)*256+np.maximum(d['ant1'],d['ant2'])+1
    rows=[]
    for split in ['test_baselines','test_scans']:
        mask=masks[split]&f['valid_sample_gains'];n=int(mask.sum());sw=float(d['weight'][mask].sum())
        unique,counts=np.unique(code[mask],return_counts=True)
        sums={k:0. for k in ['alpha_complex_median','mean_power_over2']};fallback=0
        for b,count in zip(unique,counts):
            stat=by_baseline.get(int(b),global_stat)
            fallback+=int(count) if int(b) not in by_baseline else 0
            for key in sums:sums[key]+=count*stat[key]
        observed=float(np.sum(d['weight'][mask]*abs(d['vis'][mask]-f['gain_factors'][mask]*f['model'][mask])**2)/sw)
        rows.append({'split':split,'evaluated_samples':n,'sum_weights':sw,'observed_H0_weighted_MSE':observed,
                     'global_central_noise_contribution':2*global_stat['alpha_complex_median']*n/sw,
                     'global_triplet_second_moment_contribution':2*global_stat['mean_power_over2']*n/sw,
                     'baseline_central_noise_contribution':2*sums['alpha_complex_median']/sw,
                     'baseline_triplet_second_moment_contribution':2*sums['mean_power_over2']/sw,
                     'baseline_fallback_sample_fraction':fallback/n})
    out['datasets'].append({'prefix':prefix,'data_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'splits':rows})
(HERE/'POSITIVE_SKY_NOISE_CONTRIBUTION.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(out,indent=2))
