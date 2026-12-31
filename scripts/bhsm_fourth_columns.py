"""Recover all eighteen first harmonic responses with their matter columns."""
from io import BytesIO
from hashlib import sha256
from pathlib import Path
import argparse
import os
import sys

if __name__=="__main__":
    for name in ("OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","OMP_NUM_THREADS"):
        os.environ[name]="1"

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import numpy as np
from scipy import linalg as la
from types import SimpleNamespace as NS
from scripts import bhsm_even_response as drv, bhsm_even_loads as ref
from bhsm.systems import triad as tr
from bhsm.systems.gap_metric import require

BASE="25dbb3d9818431106b13eadb3b38c78c65810837"


def path(name):
    return ref.path("ratios.json").with_name("fourth_"+name)


def mirror(field):
    m=tr.df.select(field,None,reverse=True)
    m.ket,m.bra=field.bra,field.ket
    return m


def pairs(r,data,optical=False):
    sol={}
    for key,keys in ((tr.df.O,tr.BEATS),((2,0),tr.PAIRS)):
        basis=tr.db.basis(key,r.orders[0])
        tests=tr.df.even_fields(r.bg,basis,0.)
        trans=tr.dm.transitions(r.bg,key,0.,r.orders[1])
        for p in keys:
            j=ref.PAIRS.index(p)
            z=tr.frequency(r.zs,p)
            tests.z=z
            wave=data[f"wave_{j}"]
            field=tr.df.synthesize(tests,wave)
            tr.dm.attach(field,trans,data[f"matter_{j}"])
            sol[p]=NS(field=field,wave=wave,test=tr.copy(tests),basis=basis,key=key,z=z)
        if optical:
            tr.motions(r.grid,[sol[p] for p in keys])
        for p in keys:
            s=sol[p]
            if p!=tr.reverse(p):
                v=NS(field=mirror(s.field),key=tr.df.neg(key),z=-s.z.conjugate())
                if optical:
                    v.motion=tuple(x.conj() for x in s.motion)
                sol[tr.reverse(p)]=v
    return sol


def rebuild(n):
    raw,r,info,data,a,digest=drv.inputs(n)
    bg,d=r.bg,r.response.d
    flow=ref.Flow(r.grid,r.ws,r.zs)
    sol=pairs(r,data,optical=True)
    mat=tr.matrix(r.first,bg)
    out=dict(zs=r.zs)
    old=raw[f"triad_{n}"]["results"]["cubic"]
    checks=[]
    for j,key in enumerate(tr.TRIPLES):
        z=tr.frequency(r.zs,key)
        ts=tr.copy(r.first)
        ts.z=z
        trans=tr.dm.transitions(bg,tr.df.A,z,0,r.response.p.mode)
        base=NS(tests=ts,trans=trans,matrix=mat(z),interaction=tr.dm.vertex(bg,ts,trans))
        groups=[[r.fields[i] for i in key]]
        for i in sorted(set(key)):
            rest=list(key)
            rest.remove(i)
            groups.append([r.fields[i],sol[tuple(rest)].field])
        parts,charge=tr.solve.sources(bg,ts,trans,groups)
        fields=parts.sum(axis=0)
        f,dip=tr.ret.condense(r,base,fields,charge)
        if key in ref.TRIPLES:
            force=data[f"return_{ref.TRIPLES.index(key)}"].sum(axis=0)
        else:
            flow.completed.clear()
            force=f+tr.kin.project(r.grid,[flow.cubic(key,sol,target=z)])[0][:,1]
        x=tr.timing_series.forced(d,z,force[:,None])[:,0]
        _,wave=tr.ret.recover(r,base,x,fields)
        y=x[:d.n]*d.scale[:d.n]
        checks.append(dict(key=key,size=la.norm(x),spin=la.norm(y),
                           spin_error=max(abs(trans.diag*y+base.interaction@wave+charge)),
                           dipole=abs(tr.timing_feedback.dipole(r.response,x,z)+dip),
                           relative=abs(la.norm(x)/old[j]["response_norm"]-1)))
        require(tuple(old[j]["triple"])==key,"triple order")
        out[f"wave_{j}"]=wave
        out[f"matter_{j}"]=y
        print(n,j+1,key,checks[-1]["relative"],flush=True)
    buf=BytesIO()
    np.savez_compressed(buf,**out)
    body=buf.getvalue()
    doc=record(n,digest,checks,"Cubic field shapes including nonmatching combinations")
    doc["sha256"]=sha256(body).hexdigest()
    return {f"columns_{n}.npz":body,f"columns_{n}.json":ref.plain(doc)}


def record(n,digest,results,status):
    return dict(checkpoint=BASE,n=n,inputs_sha256_lf=digest,results=results,status=status,
                empirical_reference=None,relative_error=None,physical_prediction=False,
                stability_proved=False,formal_promotion=False,formation_selected=False,
                full_nonlinear_solution=False,physical_seed_identified=False,
                encapsulation_proved=False,FULL_BHSM_COMPLETE=False)


def cli(run,description):
    parser=argparse.ArgumentParser(description=description)
    parser.add_argument("n",type=int,choices=(16,24))
    group=parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--check",action="store_true")
    group.add_argument("--write",action="store_true")
    opt=parser.parse_args()
    for name,value in run(opt.n).items():
        target=path(name)
        if opt.write:
            target.write_bytes(value)
        saved=target.read_bytes()
        if name.endswith(".json"):
            saved=saved.replace(b"\r\n",b"\n")
        require(saved==value,name)
        print("Wrote" if opt.write else "Verified",target.name)


if __name__=="__main__":
    cli(rebuild,__doc__)
