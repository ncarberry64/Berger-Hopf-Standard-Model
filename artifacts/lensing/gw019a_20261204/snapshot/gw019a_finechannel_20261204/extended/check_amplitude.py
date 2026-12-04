"""Independent synthetic amplitude corruption check for the sensitivity family."""
from pathlib import Path
import json
import numpy as np
from check_solver import synthetic_data
from solver import prepare,fit,apply_fit
HERE=Path(__file__).resolve().parent

def main():
    data,truth,phase=synthetic_data()
    # Fixed per-antenna amplitudes have geometric mean one, matching the chosen
    # absolute-flux gauge. This control is deliberately in the model family.
    logamp=np.array([-.18,-.12,-.08,-.03,.02,.08,.13,.18]);assert abs(logamp.sum())<1e-12
    factors=np.exp(logamp[data['ant1']]+logamp[data['ant2']])
    data['vis']*=factors
    protocol={'selected_lambda':0.,'outer_iterations':20,'phase_iterations':70,'gain_family':'restrained_amplitude_phase',
      'amplitude_bounds':[.5,2.],'amplitude_prior_strength':0.,'amplitude_prior_reference_flux_jy':.5}
    context=prepare(data,protocol);result=fit(data,protocol,prepared=context)
    before=fit(data,dict(protocol,gain_family='phase_only'),prepared=context)
    flux={image:sum(c for c,b in zip(result['source_amplitudes'],result['basis']) if b['image']==image) for image in ['A1','A2','B','C']}
    truth_flux={image:sum(c for c,b in zip(truth,result['basis']) if b['image']==image) for image in flux}
    errors={k:abs(flux[k]/truth_flux[k]-1) for k in flux}
    repeated=fit(data,protocol,prepared=context)
    repeat_error=float(np.max(abs(repeated['gain_factors']-result['gain_factors'])))
    applied=apply_fit(data,result)
    application_error=float(np.max(abs(applied['gain_factors']-result['gain_factors'])))
    passed=max(errors.values())<.03 and repeat_error<1e-12 and application_error<1e-12 and result['validation_metrics']['test_baselines']['weighted_mse']<before['validation_metrics']['test_baselines']['weighted_mse']*.1
    report={'checks_passed':passed,'scope':'Synthetic exact-basis amplitude/phase corruption; not validation on actual data',
      'relative_image_flux_errors':errors,'repeat_error':repeat_error,'native_application_error':application_error,
      'amplitude_metrics':result['validation_metrics'],'phase_only_metrics':before['validation_metrics'],
      'amplitude_diagnostics':result['amplitude_diagnostics']}
    (HERE/'AMPLITUDE_SYNTHETIC_CHECK.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2));assert passed

if __name__=='__main__':main()
