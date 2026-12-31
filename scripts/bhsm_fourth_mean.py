"""Solve the fourth-order mean on the original constrained optical slicing."""
from pathlib import Path
from hashlib import sha256
from io import BytesIO
import json
import os
import sys

if __name__=="__main__":
    for var in ("OMP_NUM_THREADS","MKL_NUM_THREADS","OPENBLAS_NUM_THREADS"):
        os.environ[var]="1"

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import numpy as np
from scipy import linalg as la
from scripts import bhsm_fourth_columns as fc
from bhsm.systems import fourth_mean as fm, triad as tr
from bhsm.systems.gap_metric import require

from scripts import bhsm_fourth_action as fa
from bhsm.systems import fourth_contrast as cx, even_feedback as ef
from types import SimpleNamespace as NS


def load(n,which,digest):
    text=fc.path(f"{which}_{n}.json").read_bytes().replace(b"\r\n",b"\n")
    record=json.loads(text)
    path=fc.path(f"{which}_{n}.npz")
    require(record["inputs_sha256_lf"]==digest and record["sha256"]==sha256(path.read_bytes()).hexdigest(),
            "input chain")
    with np.load(path,allow_pickle=False) as pack:
        return dict(pack), record["results"], sha256(text).hexdigest()


def frame(r,sol):
    test=tr.copy(sol[(-1,1)].test)
    test.z=0.
    trans=tr.dm.transitions(r.bg,tr.df.O,0.,r.orders[1])
    slope=np.empty(len(trans.diag))
    for s,k in zip(trans.slices,(-1.,1.,1.,-1.),strict=True):
        slope[s]=k
    c=tr.dm.vertex(r.bg,test,trans)
    t=NS(test=test,zero=trans,mat=tr.matrix(test,r.bg),slope=slope,c=c)
    t.left=ef.matter_rows(r,t)[0]
    return t


def solve(r,t,action,sky,j,key):
    z=tr.frequency(r.zs,key)
    op=t.mat(z)
    ix=t.test.ix
    slot=slice(ix.h.start,ix.m)
    op[slot,slot]+=sky["direct"]+np.einsum("k,kij->ij",1/(z-sky["k"]),sky["blocks"])
    d=t.zero.diag+t.slope*z
    f=action[f"loads_{j}"].sum(axis=0)
    f[slot]+=sky["load"][j]
    charge=action[f"charge_{j}"]
    # Solve every retained row. Neither stationary spin direction is removed.
    g=op-t.c.conj().T@(t.c/d[:,None])
    h=f-t.c.conj().T@(charge/d)
    use=t.test.keep
    mat=g[np.ix_(use,use)]
    scale=np.maximum(abs(mat).max(axis=1),1.)**-.5
    x=np.zeros_like(f)
    x[use]=scale*la.solve(mat*np.outer(scale,scale),-scale*h[use])
    y=-(t.c@x+charge)/d
    residual=op@x+t.c.conj().T@y+f
    raw_scale=abs(op)@abs(x)+abs(t.c).T@abs(y)+abs(f)
    test=tr.copy(t.test)
    test.z=z
    field=tr.df.synthesize(test,x)
    norms=t.left@y
    # Independent mean drive from the uneliminated signed matter sources.
    projected=-(t.left@(charge*t.slope))/z
    checks=dict(retained=max(abs(residual[use])),omitted=abs(residual[~use]),
                scaled=max(abs(residual[use])/np.maximum(1.,raw_scale[use])),
                maxwell=max(abs(residual[ix.m:])),matter=max(abs(d*y+t.c@x+charge)),
                mean_from_source=tr.timing_series.pair(projected))
    return NS(key=key,z=z,x=x,y=y,u=field.u,mean=norms,projected=projected,
              omitted=residual[~use],checks=checks)


def aggregate(r,rows,a,fields,sol):
    old=[NS(key=p,vol=cx.volume(r.bg,fields,p,sol[p].field.u)) for p in tr.BEATS]
    for x in rows:
        x.vol=cx.volume(r.bg,fields,x.key,x.u)
    def at(time):
        totals={name:fm.total(rows,r.zs,a,time,name)
                for name in ("mean","projected","vol","omitted","defect","inventory")}
        phys=np.zeros_like(rows[0].u)
        for row in rows:
            p=row.key
            c=ef.product(a,p)*np.exp(-1j*row.z*time)
            phys+=(1 if p==tr.reverse(p) else 2)*(c*row.u).real
        totals["scale_rms"]=np.sqrt(r.bg.w@abs(phys)**2)
        totals["volume_second"]=fm.total(old,r.zs,a,time,"vol")
        totals["t"]=time
        return totals
    return [at(t) for t in (0.,2.,4.,8.)]


def compute(n):
    r,fields,sol,a,columns,digest=fa.inputs(n)
    action,scores,da=load(n,"action",digest)
    sky,opt,ds=load(n,"optical",digest)
    t=frame(r,sol)
    rows=[]
    archive={}
    checks=[]
    pair=tr.timing_series.pair
    for j,key in enumerate(fm.QUARTETS):
        terms=scores["terms"][j]
        require(tuple(terms["key"])==tuple(opt[j]["key"])==key,"quartets")
        row=solve(r,t,action,sky,j,key)
        row.inventory=complex(*opt[j]["inventory"])/r.grid.average(r.grid.i0**.75)
        v=np.asarray(terms["interference"])@[1.,1j]
        independent=np.asarray(terms["mean"])@[1.,1j]
        row.defect=row.mean+v.sum(axis=0)
        size=abs(v).sum(axis=0)+abs(row.mean)
        row.checks.update(key=key,mean=pair(row.mean),relative=abs(row.defect)/size,
                          transfer_error=abs(row.mean-independent)/size,
                          source_error=abs(row.projected-independent)/size,
                          number_error=pair(row.defect),residual=pair(row.omitted),
                          max_metric=la.norm(row.x[:t.test.ix.m]),
                          em_size=la.norm(row.x[t.test.ix.m:]),matter_size=la.norm(row.y))
        archive[f"wave_{j}"]=row.x
        archive[f"matter_{j}"]=row.y
        checks.append(row.checks)
        rows.append(row)
    times=aggregate(r,rows,a,fields,sol)
    for x in rows:
        x.checks["volume"]=pair(x.vol)
    contrast=cx.assess(cx.integrals(r.bg,fields),r.zs,a)
    summary=dict(terms=checks,launch=a,snapshots=times,contrasts=contrast,
                 action_sha256_lf=da,optical_sha256_lf=ds)
    buf=BytesIO()
    np.savez_compressed(buf,**archive)
    body=buf.getvalue()
    doc=fc.record(n,digest,summary,"Spatial mean on the retarded branch through fourth order")
    doc["sha256"]=sha256(body).hexdigest()
    for k in ("retained","matter","maxwell","scaled","relative","transfer_error","source_error","omitted"):
        print(k,np.max([v[k] for v in checks],axis=0))
    print(times[0])
    return {f"mean_{n}.npz":body,f"mean_{n}.json":fc.ref.plain(doc)}


if __name__=="__main__":
    fc.cli(compute,__doc__)
