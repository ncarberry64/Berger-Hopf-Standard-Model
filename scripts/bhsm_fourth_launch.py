"""Independent launch control with the old canonical optical preparation."""
from pathlib import Path
from hashlib import sha256
import json
import os
import sys

if __name__=="__main__":
    for var in ("OMP_NUM_THREADS","MKL_NUM_THREADS","OPENBLAS_NUM_THREADS"):
        os.environ[var]="1"

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import numpy as np
from scripts import bhsm_fourth_columns as fc
from bhsm.systems.gap_metric import require

from scripts import bhsm_fourth_action as fa
from bhsm.systems import fourth_launch as fl


def compute(n):
    r,fields,sol,a,c,digest=fa.inputs(n)
    src=fc.ref.path(f"loads_{n}.npz")
    with np.load(src,allow_pickle=False) as data:
        m=fl.prepare(r,fields,c,data,a,32 if n==16 else 44)
    require(m.error<1.e-9,"reconstructed fields")
    cases=[]
    for dt in (.125,.0625,.03125,.015625):
        point=fl.trial(m,dt)
        cases.append(point)
        print(n,dt,point["product_defect"],point["late_defects"],flush=True)
    old=fc.ref.path(f"response_{n}.json").read_bytes().replace(b"\r\n",b"\n")
    prior=[]
    for case in json.loads(old)["results"]["finite"]:
        if case["projection"]=="matter" and case["dt"]==.125:
            start=case["points"][0]
            last=next(p for p in case["points"] if p["t"]==2)
            change=np.subtract(last["retained_numbers"],start["retained_numbers"])
            prior.append(dict(fraction=case["scale"],scaled=change/case["scale"]**4))
    summary=dict(cases=cases,launch=a,prior=prior,prior_sha256_lf=sha256(old).hexdigest(),
                 reconstruction=m.error,orders=["old projection","mean only","mean and six cubic shapes"])
    doc=fc.record(n,digest,summary,"Switch-on diagnostic through fourth order, singular initial adjustment")
    return {f"launch_{n}.json":fc.ref.plain(doc)}


if __name__=="__main__":
    fc.cli(compute,__doc__)
