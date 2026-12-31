"""Fifth-order return to the primary spatial harmonic on the saved one-axis history."""
from hashlib import sha256
from pathlib import Path
from io import BytesIO
from itertools import combinations_with_replacement
from types import SimpleNamespace as NS
import json
import argparse
import os
import sys

if __name__=="__main__":
    for v in ("OMP_NUM_THREADS","MKL_NUM_THREADS","OPENBLAS_NUM_THREADS"):
        os.environ[v]="1"
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))

import numpy as np
from scipy import linalg as la
from scripts import bhsm_fourth_action as fa, bhsm_fourth_columns as fc
from bhsm.systems import triad as tr, fourth_mean as fm, fourth_optical as fo
from bhsm.systems.triad_optical import _first_fields
from bhsm.systems.gap_metric import require

BASE="cc8243f8f426e9f939dcdd23d33f55a62a5e8814"
THIRD=tuple(combinations_with_replacement(tr.LABELS,3))
DOUBLE=tuple((-j,)+p for j in tr.LABELS for p in THIRD)
FIFTH=tuple(tr.reverse(k)+p for k in fm.SUMS for p in THIRD)


def path(name):
    return fc.path("mean_16.json").with_name("fifth_"+name)


def sector(r,m):
    key=(m,0)
    basis=tr.db.basis(key,r.orders[0])
    test=tr.df.even_fields(r.bg,basis,0.)
    return NS(test=test,key=key,basis=basis,trans=tr.dm.transitions(r.bg,key,0.,r.orders[1]))


def field(r,t,p,x,y):
    test=tr.copy(t.test)
    test.z=tr.frequency(r.zs,p)
    f=tr.df.synthesize(test,x)
    tr.dm.attach(f,t.trans,y)
    return NS(wave=x,matter=y,field=f,test=test,basis=t.basis,key=t.key,z=test.z)


def attach(r,fields,t,keys,data):
    out={}
    for j,p in enumerate(keys):
        case=field(r,t,p,data[f"wave_{j}"],data[f"matter_{j}"])
        out[p]=case
        fields[p]=case.field
        if p!=tr.reverse(p):
            fields[tr.reverse(p)]=fc.mirror(case.field)
    return out


def load(n,tag):
    source=path(f"{tag}_{n}.npz")
    b=path(f"{tag}_{n}.json").read_bytes().replace(b"\r\n",b"\n")
    doc=json.loads(b)
    require(sha256(source.read_bytes()).hexdigest()==doc["sha256"],"verified coefficients")
    with np.load(source,allow_pickle=False) as cols:
        return dict(cols),sha256(b).hexdigest()


def output(n,tag,digest,data,reports,extra=None):
    buf=BytesIO()
    np.savez_compressed(buf,**data)
    payload=buf.getvalue()
    record=fc.record(n,digest,reports,tag)
    record["checkpoint"]=BASE
    record["sha256"]=sha256(payload).hexdigest()
    if extra is not None:
        record["diagnostics"]=extra
    return {f"{tag}_{n}.npz":payload,f"{tag}_{n}.json":fc.ref.plain(record)}


def solve(r,t,p,mat,vertex,f,charge,load,direct,blocks,k):
    z=tr.frequency(r.zs,p)
    ix=t.test.ix
    op=mat(z)
    sky=slice(ix.h.start,ix.m)
    add=direct+np.einsum("i,ijk->jk",1/(z-k),blocks)
    op[sky,sky]+=.5*(add+add.T)
    rhs=f.sum(axis=0)
    rhs[sky]+=load
    diag=t.trans.diag.copy().astype(complex)
    for slot,sign in zip(t.trans.slices,(-1,1,1,-1)):
        diag[slot]+=sign*z
    use=t.test.keep
    source=rhs-vertex.conj().T@(charge/diag)
    reduced=op-vertex.conj().T@(vertex/diag[:,None])
    reduced=reduced[np.ix_(use,use)]
    s=np.maximum(abs(reduced).max(axis=1),1.)**-.5
    x=np.zeros_like(rhs)
    x[use]=s*la.solve(reduced*np.outer(s,s),-s*source[use])
    y=-(vertex@x+charge)/diag
    res=op@x+vertex.conj().T@y+rhs
    check=dict(key=p,retained=max(abs(res[use])),spin=max(abs(vertex@x+charge+diag*y)),
           residual=la.norm(res[use])/max(1.,la.norm(rhs)),size=la.norm(x),matter=la.norm(y))
    return x,y,check


def processes(r,p,fields,t):
    test=tr.copy(t.test)
    test.z=tr.frequency(r.zs,p)
    terms=[[fields[q] for q in g] for g in fm.groupings(p) if len(g)>1]
    return tr.solve.sources(r.bg,test,t.trans,terms)


def third(n):
    r,fields,sol,a,c,digest=fa.inputs(n)
    t=sector(r,3)
    mat=tr.matrix(t.test,r.bg)
    vertex=tr.dm.vertex(r.bg,t.test,t.trans)
    motion={}
    v,h,q,b=_first_fields(r.grid,r.ws)
    for j in tr.LABELS:
        motion[(j,)]=(h[j-1],q[j-1],b[j-1])
    tr.motions(r.grid,[sol[p] for p in tr.PAIRS])
    for p in tr.PAIRS:
        motion[p]=sol[p].motion
    sky=[fo.source(r.grid,p,motion,r.zs) for p in THIRD]
    loads,direct,blocks,k=tr.kernel(r.grid,t.basis,[s[:3] for s in sky])
    rows=[]
    data={}
    for j,p in enumerate(THIRD):
        f,c=processes(r,p,fields,t)
        x,y,row=solve(r,t,p,mat,vertex,f,c,loads[j],direct,blocks,k)
        row["trace"]=sky[j][3]
        data[f"wave_{j}"],data[f"matter_{j}"]=x,y
        rows.append(row)
        print(n,p,row["residual"],flush=True)
    return output(n,"third",digest,data,rows)


def cli(run,description,cases=None):
    parser=argparse.ArgumentParser(description=description)
    parser.add_argument("n",type=int,choices=[16,24])
    opt=parser.add_mutually_exclusive_group(required=True)
    opt.add_argument("--write",action="store_true")
    opt.add_argument("--check",action="store_true")
    if cases:
        parser.add_argument("--case",choices=cases,default=cases[0])
    args=parser.parse_args()
    files=run(args.n,args.case) if cases else run(args.n)
    for tag,b in files.items():
        target=path(tag)
        if args.write:
            target.write_bytes(b)
        read=target.read_bytes()
        require((read if tag.endswith("npz") else read.replace(b"\r\n",b"\n"))==b,tag)
        print("Wrote" if args.write else "Verified",tag)


if __name__=="__main__":
    cli(third,__doc__)
