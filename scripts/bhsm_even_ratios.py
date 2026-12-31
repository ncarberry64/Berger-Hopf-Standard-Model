"""Required changes of the magnitude ratios even with freely slipping phases."""
from hashlib import sha256
from pathlib import Path
import argparse
import json
import os
import sys

if __name__=="__main__":
    for name in ("OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","OMP_NUM_THREADS"):
        os.environ[name]="1"

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))

import numpy as np
from scipy import linalg as la

from scripts import bhsm_even_loads as ref
from bhsm.systems import triad
from bhsm.systems.gap_metric import require


def separate(rows,rate,a):
    """Normalized log growth of 1 minus 3 at variable positive ratios."""
    terms=np.zeros(3)
    c1=c3=0j
    for row in rows:
        i = row["target"]
        if i==1:
            continue
        key = list(row["key"])
        coef = sum(np.array(row["charged"])@[1.,1j])
        term = coef*np.prod([a[abs(j)-1] for j in key])/a[i]/rate[i]
        if key==[-2,3,3]:
            c1 = term
        elif key==[-3,1,2]:
            c3 = term
        else:
            key.remove(i+1)
            require(key[0]==-key[1],"intensity pair")
            terms[key[1]-1] += (1 if i==0 else -1)*term.real
    return terms, c1, c3


def bound(rows,rate,a):
    (A,B,C),u,h = separate(rows,rate,a)
    require(A<0 and B>0 and C>0 and abs(u)>0,"signs for bound")
    lo = (abs(h)+np.sqrt(abs(h)**2-4*A*B))/(2*B)
    hi = C/abs(u)
    return dict(offset=A,v2=B,w2=C,first=[u.real,u.imag],third=[h.real,h.imag],
                low=lo,high=hi)


def old_orbit(raw):
    n = 24
    st = ref.triad_stability
    c,r = triad.extract(raw[f"triad_{n}"]["results"]["cubic"],"charged")
    with np.load(ref.path(f"loads_{n}.npz")) as data:
        z = data["zs"]
    lin = -1j*(z-triad.CENTERS)
    launch = raw["triad_analysis"]["results"][-1]["modes"]["charged"]["refined"]
    a = np.array(launch["initial"])
    p = np.log(a)
    direction = np.sign(st.quotient(np.r_[p,0.],lin,c,r)[0][-1])
    error,_,period,amp = st._cycle(p,lin,c,r,direction)
    v = (amp[1]/amp[0])/(a[1]/a[0])
    return dict(gap=max(abs(error)),period=period,minimum=min(v),maximum=max(v),
                min_amplitudes=amp.min(axis=1),max_amplitudes=amp.max(axis=1))


def run():
    raw = ref.old.inputs()
    a = np.array(raw["triad_analysis"]["results"][-1]["modes"]["charged"]["refined"]["initial"])
    tests = []
    for n in (16,24):
        src = ref.path(f"loads_{n}.json").read_bytes().replace(b"\r\n",b"\n")
        info = json.loads(src)
        rows = info["results"]["returns"]
        with np.load(ref.path(f"loads_{n}.npz")) as data:
            rate = data["zs"].imag
        bounds = bound(rows,rate,a)
        tests.append(dict(n=n,inputs_sha256_lf=sha256(src).hexdigest(),**bounds))
    orbit = old_orbit(raw)
    return ref.plain(dict(checkpoint=ref.BASE,launch=a,results=tests,old_orbit=orbit,
         status="Necessary condition in the three charged cubic coordinates only.",
         physical_prediction=False,empirical_reference=None,relative_error=None,
         full_nonlinear_solution=False,formal_promotion=False,stability_proved=False,
         encapsulation_proved=False,formation_selected=False,FULL_BHSM_COMPLETE=False))


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    opts=parser.add_mutually_exclusive_group(required=True)
    opts.add_argument("--check",action="store_true")
    opts.add_argument("--write",action="store_true")
    args=parser.parse_args()
    result = run()
    path = ref.path("ratios.json")
    if args.write:
        path.write_bytes(result)
    require(path.read_bytes().replace(b"\r\n",b"\n")==result,"ratio check")
    print("Wrote" if args.write else "Verified",path.name)
