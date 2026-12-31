"""Composite optical loads including return via the fourth-order mean."""
from contextlib import ExitStack
from tempfile import TemporaryDirectory
from pathlib import Path
import sys
import os
for var in ("OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","OMP_NUM_THREADS"):
    os.environ[var]="1"
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import numpy as np
from scripts import bhsm_fifth_action as act, bhsm_fifth_third as f
from scripts import bhsm_fourth_optical as old
from bhsm.systems import triad as tr, fourth_mean as fm, fourth_optical as fo


def blocks(grid,folder,stack,cases,name):
    keys=list(cases)
    first=cases[keys[0]]
    ix=first.test.ix
    waves=np.column_stack([cases[p].wave for p in keys])
    shape=(grid.steps,*grid.x.shape)
    vals=old.cached(stack,folder,name,(len(keys),*shape,11))
    for j,t in enumerate(grid.times):
        z,w,v=grid.orbit(t)
        phase=(z/abs(z)).ravel()[:,None]**first.key[0]
        h,b,q=first.basis.evaluate((abs(z)**2).ravel())
        H=phase*(h@waves[ix.h])
        Q=phase[:,None,None,:]*np.einsum("nkij,km->nijm",q,waves[ix.q],optimize=True)
        B=phase*(np.einsum("nki,ni->nk",b,v.reshape(-1,3))@waves[ix.b])
        vals[:,j,...,0]=H.T.reshape(-1,*z.shape)
        vals[:,j,...,1:10]=np.moveaxis(Q,-1,0).reshape(-1,*z.shape,9)
        vals[:,j,...,10]=B.T.reshape(-1,*z.shape)
    return {p:(x[...,0],x[...,1:10].reshape(*shape,3,3),x[...,10])
            for p,x in zip(keys,vals)}


def motion(s,stack,folder):
    result=old.motion(s.r,s.sol,s.c,stack,folder)
    for name in ("triples","mean","double"):
        if hasattr(s,name):
            result.update(blocks(s.r.grid,folder,stack,getattr(s,name),name))
    return result


def local(waves,key):
    return {p:waves[p] if p in waves else tuple(x.conj() for x in waves[tr.reverse(p)])
            for p,_ in fm.splits(key)}


def compute(n):
    s=act.assets(n,2)
    grid=s.r.grid
    rows=[]
    with TemporaryDirectory(prefix="bhsm_") as name,ExitStack() as stack:
        folder=Path(name)
        waves=motion(s,stack,folder)
        raw=old.cached(stack,folder,"drives",(len(f.DOUBLE),grid.steps,*grid.x.shape,8))
        sources=[]
        for j,key in enumerate(f.DOUBLE):
            lapse,b,stress,trace=fo.source(grid,key,local(waves,key),s.r.zs)
            raw[j,...,0]=lapse
            raw[j,...,1]=b
            raw[j,...,2:]=stress
            sources.append((raw[j,...,0],raw[j,...,1],raw[j,...,2:]))
            rows.append(dict(key=key,trace=trace))
            print(n,j,key,trace,flush=True)
        load,direct,blocks,k=tr.kernel(grid,s.t.basis,sources)
    return f.output(n,"optical2",s.digest,dict(load=load,direct=direct,blocks=blocks,k=k),rows)


if __name__=="__main__":
    f.cli(compute,__doc__)
