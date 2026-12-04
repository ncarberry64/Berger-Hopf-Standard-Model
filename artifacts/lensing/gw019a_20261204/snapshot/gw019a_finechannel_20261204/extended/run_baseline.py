"""Persist the baseline sample, fitted arrays and exact solver protocol."""
from pathlib import Path
import argparse,hashlib,json,time
import numpy as np
from data_adapter import deterministic_subset
from solver import prepare,fit
HERE=Path(__file__).resolve().parent

def clean(value):
    if isinstance(value,np.ndarray):return value.tolist()
    if isinstance(value,np.generic):return value.item()
    if isinstance(value,dict):return {k:clean(v) for k,v in value.items()}
    if isinstance(value,(list,tuple)):return [clean(v) for v in value]
    return value

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--chunks-list');ap.add_argument('--data');ap.add_argument('--prefix',default='BASELINE');ap.add_argument('--samples',type=int,default=300000);ap.add_argument('--lambda-fixed',type=float);ap.add_argument('--outer',type=int,default=10);ap.add_argument('--tolerance',type=float,default=1e-6)
    a=ap.parse_args();started=time.time()
    if a.data:
        data=dict(np.load(a.data));inventory={'source_data_path':str(Path(a.data).resolve()),'subset_samples':len(data['vis'])}
    else:
        paths=json.loads(Path(a.chunks_list).read_text())
        data,inventory=deterministic_subset(paths,max_samples=a.samples)
    data_path=HERE/f'{a.prefix}_DATA.npz';np.savez(data_path,**data)
    (HERE/f'{a.prefix}_DATA_RECEIPT.json').write_text(json.dumps(inventory,indent=2)+'\n')
    protocol={'outer_iterations':a.outer,'convergence_relative_tolerance':a.tolerance}
    if a.lambda_fixed is not None:protocol['selected_lambda']=a.lambda_fixed
    print(json.dumps({'stage':'data_prepared','samples':len(data['vis']),'seconds':time.time()-started}),flush=True)
    context=prepare(data,protocol)
    print(json.dumps({'stage':'design_prepared','atoms':len(context['basis']),'seconds':time.time()-started}),flush=True)
    result=fit(data,protocol,20261204,prepared=context)
    arrays={k:v for k,v in result.items() if isinstance(v,np.ndarray)}
    np.savez(HERE/f'{a.prefix}_FIT.npz',**arrays)
    summary={k:v for k,v in result.items() if not isinstance(v,np.ndarray)}
    summary.update(data_sha256=hashlib.sha256(data_path.read_bytes()).hexdigest(),
                   solver_sha256=hashlib.sha256((HERE/'solver.py').read_bytes()).hexdigest(),
                   sample_inventory=inventory,elapsed_seconds=time.time()-started,
                   source_image_flux={image:float(sum(c for c,b in zip(result['source_amplitudes'],result['basis']) if b['image']==image)) for image in ['A1','A2','B','C']})
    (HERE/f'{a.prefix}_SUMMARY.json').write_text(json.dumps(clean(summary),indent=2)+'\n')
    print(json.dumps(clean({k:summary[k] for k in ['chosen_lambda','lambda_selection','validation_metrics','source_image_flux','elapsed_seconds']}),indent=2),flush=True)

if __name__=='__main__':main()
