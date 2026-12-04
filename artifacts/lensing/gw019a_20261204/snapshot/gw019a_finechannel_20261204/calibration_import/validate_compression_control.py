"""Reproduce legacy quantization only as an independent import control.

No compressed/quantized visibility is exported to the science stream.
"""
from calibrate_idi import *
cal=Calibration();ref=load_reference();report={}
for num in range(1,19):
    p=HERE.parent/'raw'/f'gw019a_1_1.IDI{num}'
    if not p.exists():continue
    h=fits.open(p,memmap=True);d=h['UV_DATA'].data
    ix=np.flatnonzero((d['SOURCE_ID']==1)&(d['BASELINE']//256!=d['BASELINE']%256))
    ix=ix[np.linspace(0,len(ix)-1,min(len(ix),6000),dtype=int)]
    c=cal.apply(d[ix],simulate_input_compression=True)
    m,de=compare(c,ref);ok,ri,pred,pw,rv,rw=de
    full=ref[0][0].data.data[ri].reshape(-1,8,4,3)
    step=np.max(abs(full[...,:2]),axis=(1,2,3))/32760
    use=(pw>0)&(rw>0)
    # Bound final quantization of real and imaginary components independently.
    err=np.maximum(abs(pred.real-rv.real),abs(pred.imag-rv.imag))
    bound=3*step[:,None,None]+3e-5*abs(rv)+1e-7
    m['within_final_quantization_and_numerical_bound_fraction']=float(np.mean((err<=bound)[use])) if use.any() else None
    m['absolute_component_error_quantiles_Jy']=np.quantile(err[use],[.5,.9,.99,.999]).tolist() if use.any() else []
    m['final_compressed_step_quantiles_Jy']=np.quantile(step,[.5,.9,.99]).tolist() if len(step) else []
    report[p.name]=m
    print(num,'cells',m['matched_good_cells'],'RMS',m['relative_complex_rms'],'withinbound',m['within_final_quantization_and_numerical_bound_fraction'],flush=True)
    h.close()
(HERE/'COMPRESSION_CONTROL_VALIDATION.json').write_text(json.dumps(report,indent=2));ref[0].close()
