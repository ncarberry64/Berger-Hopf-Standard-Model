"""Rebuild the individual even harmonics and cubic forces from the archived action."""
from io import BytesIO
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
from scripts import bhsm_finite_induction as old, bhsm_triad as original
from bhsm.systems import triad, timing_series as series, triad_stability, even_loads
from bhsm.systems.triad_optical import Flow
from bhsm.systems.gap_metric import require

BASE="046ff8d395e545e8ec4bfbae3b6fcdd2980aee49"
PAIRS=triad.BEATS+triad.PAIRS
TRIPLES=tuple(p for p in triad.TRIPLES if triad.frequency(triad.CENTERS,p) in triad.CENTERS)


def path(tag):
    return original.path(16).with_name(f"even_{tag}")


def plain(data):
    return (json.dumps(original.clean(triad_stability._plain(data)),
                       indent=2,sort_keys=True,allow_nan=False)+"\n").encode()


def verify(r,archive,forces):
    d = r.response.d
    w = np.column_stack(r.ws)
    left = la.pinv(w[:d.n])
    shear = la.pinv(d.scale[d.q,None]*w[d.q])
    rows = []
    for key in TRIPLES:
        z = triad.frequency(r.zs,key)
        f = np.column_stack(list(forces[key].values()))
        x = series.forced(d,z,f)
        target = list(triad.CENTERS).index(triad.frequency(triad.CENTERS,key))
        ref = archive["cubic"][triad.TRIPLES.index(key)]
        require(tuple(ref["triple"])==key,"archive order")
        slopes = -1j*(z-r.zs)[:,None]
        parts = dict(charged=slopes*(left@x[:d.n]),
                     shear=slopes*(shear@(d.scale[d.q,None]*x[d.q])))
        checks = {}
        for name,a in parts.items():
            expected = np.asarray(ref["rates"][name])@[1.,1j]
            checks[name] = la.norm(a.sum(axis=1)-expected)/la.norm(expected)
            checks[name+"_target"] = abs(a[target].sum()-expected[target])/abs(expected[target])
        checks["norm"] = abs(la.norm(f.sum(axis=1))/ref["force_norm"]-1)
        checks["solve"] = np.max(abs(z*(d.g@x)-d.h@x-f))
        rows.append(dict(key=key,labels=list(forces[key]),checks=checks,target=target,
                         **{k:series.pair(v[target]) for k,v in parts.items()}))
    return rows


def materialize(n):
    raw = old.inputs()
    r = triad.start(raw,n,original.SETTINGS[n])
    flow = Flow(r.grid,r.ws,r.zs)
    sol,audit = triad.second(r,flow)
    data = dict(zs=r.zs,n=np.array(n))
    for i,p in enumerate(PAIRS):
        for field in ("wave","matter","charge","optical","loads"):
            data[f"{field}_{i}"] = getattr(sol[p],field)
    forces = even_loads.split(r,flow,sol,TRIPLES)
    rows = verify(r,raw[f"triad_{n}"]["results"],forces)
    for i,p in enumerate(TRIPLES):
        f = forces[p]
        require(list(f)==[0]+sorted(set(p)), "ordered cubic contributions")
        data[f"return_{i}"] = np.array(list(f.values()))
    buf = BytesIO()
    np.savez_compressed(buf,**data)
    packed = buf.getvalue()
    record = dict(checkpoint=BASE,n=n,inputs_sha256_lf=old.prev.INPUTS,
                  status="Constrained quadratic fields and forces returning to matched carriers",
                  empirical_reference=None,relative_error=None,physical_prediction=False,
                  stability_proved=False,formation_selected=False,formal_promotion=False,
                  full_nonlinear_solution=False,encapsulation_proved=False,physical_seed_identified=False,
                  FULL_BHSM_COMPLETE=False,results=dict(quadratic=audit,returns=rows),
                  npz_sha256=sha256(packed).hexdigest())
    print(n,{k:max(t["checks"][k] for t in rows) for k in rows[0]["checks"]},flush=True)
    return packed,plain(record)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("n",type=int,choices=original.SETTINGS)
    group=parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--check",action="store_true")
    group.add_argument("--write",action="store_true")
    args=parser.parse_args()
    for ext,b in zip(("npz","json"),materialize(args.n)):
        p=path(f"loads_{args.n}."+ext)
        if args.write:
            p.write_bytes(b)
        saved=p.read_bytes()
        require((saved if ext=="npz" else saved.replace(b"\r\n",b"\n"))==b,"even force archive")
        print("Wrote" if args.write else "Verified",p.name)
