"""Fourth-order retarded optical loads on the mean basis."""
from pathlib import Path
from hashlib import sha256
from io import BytesIO
import os
import sys

if __name__=="__main__":
    for var in ("OMP_NUM_THREADS","MKL_NUM_THREADS","OPENBLAS_NUM_THREADS"):
        os.environ[var]="1"

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import numpy as np
from scripts import bhsm_fourth_columns as fc
from bhsm.systems import fourth_mean as fm, triad as tr

from scripts import bhsm_fourth_action as fa
from bhsm.systems import fourth_optical as fo
from tempfile import TemporaryDirectory
from contextlib import ExitStack


def cached(stack,folder,name,shape):
    value=np.memmap(folder/(name+".bin"),dtype=np.complex128,mode="w+",shape=shape)
    stack.callback(value._mmap.close)
    return value


def motion(r,sol,c,stack,folder):
    # Store waves in phase-major order on private local scratch. This avoids
    # retaining the orbit tensors for 33 independent modes in physical RAM.
    grid=r.grid
    shape=(grid.steps,*grid.x.shape)
    d,ix=r.response.d,r.first.ix
    all_keys=[(i,) for i in tr.LABELS]+list(tr.TRIPLES)
    result={}
    def take(keys,sector):
        x=cached(stack,folder,sector,(len(keys),*shape,11))
        for i,p in enumerate(keys):
            result[p]=(x[i,...,0],x[i,...,1:10].reshape(*shape,3,3),x[i,...,10])
    take(all_keys,"odd")
    take(fc.ref.PAIRS,"even")
    u=r.columns*d.scale
    first=[u[:,d.r:d.r+d.m],u[:,d.q],u[:,d.r+d.m:]]
    cubic=np.array([c[f"wave_{i}"] for i in range(len(tr.TRIPLES))])
    coeffs=[np.vstack((initial,cubic[:,q])).T for initial,q in zip(first,(ix.h,ix.q,ix.b))]
    for j,t in enumerate(grid.times):
        z,w,v=grid.orbit(t)
        h,q,b=tr.kin.basis(r.response,z)
        def save(keys,h,q,b,coef):
            vel=v.reshape(-1,3)
            H=h@coef[0]
            Q=np.einsum("nkij,km->nijm",q,coef[1],optimize=True)
            B=np.einsum("nki,ni->nk",b,vel)@coef[2]
            for i,p in enumerate(keys):
                x,y,s=result[p]
                x[j]=H[:,i].reshape(z.shape)
                y[j]=Q[...,i].reshape(*z.shape,3,3)
                s[j]=B[:,i].reshape(z.shape)
        save(all_keys,h,q,b,coeffs)
        for keys in (tr.BEATS,tr.PAIRS):
            case=sol[keys[0]]
            ix=case.test.ix
            phase=(z/abs(z)).ravel()[:,None]**case.key[0]
            h,b,q=case.basis.evaluate((abs(z)**2).ravel())
            waves=np.column_stack([sol[p].wave for p in keys])
            save(keys,h*phase,q*phase[:,:,None,None],b*phase[:,:,None],
                 [waves[ix.h],waves[ix.q],waves[ix.b]])
    return result


def inventory(grid,key,lower,top):
    """Coefficient of <I^(3/4)> with angular and action weights."""
    values=dict(lower)
    values[key]=top
    parts={}
    for p in sorted(values,key=len):
        parts[p]=[values[p]]
        for k in range(2,len(p)+1):
            parts[p].append(sum(values[a]*parts[b][k-2] for a,b in fm.splits(p)
                                if len(b)>=k-1))
    factor=1.
    total=0.
    for i,u in enumerate(parts[key],1):
        factor*=(1.75-i)/i
        total+=factor*grid.average(grid.i0**(.75-i)*u)
    return total


def loads(r,sol,c,stack,folder,keys):
    grid=r.grid
    waves=motion(r,sol,c,stack,folder)
    shape=(grid.steps,*grid.x.shape)
    raw=cached(stack,folder,"drives",(len(keys),*shape,8))
    sources=[]
    checks=[]
    for j,key in enumerate(keys):
        local={}
        for p,_ in fm.splits(key):
            local[p]=waves[p] if p in waves else tuple(x.conj() for x in waves[tr.reverse(p)])
        lower={}
        lapse,bright,stress,trace=fo.source(grid,key,local,r.zs,lower=lower)
        raw[j,...,0]=lapse
        raw[j,...,1]=bright
        raw[j,...,2:]=stress
        inv=inventory(grid,key,lower,bright)
        checks.append(dict(key=key,trace=trace,relative_trace=trace/max(abs(lapse).max(),1.e-30),
                           inventory=tr.timing_series.pair(inv),
                           peak=abs(bright/grid.i0).max()))
        sources.append((raw[j,...,0],raw[j,...,1],raw[j,...,2:]))
        print(r.n,j+1,key,"inventory",abs(inv),flush=True)
        del local,lower,lapse,bright,stress
    load,direct,blocks,k=tr.kernel(grid,sol[(-1,1)].basis,sources)
    return dict(load=load,direct=.5*(direct+direct.T),
                blocks=.5*(blocks+blocks.swapaxes(1,2)),k=k),checks


def compute(n):
    r,fields,sol,a,c,digest=fa.inputs(n)
    keys=fm.QUARTETS
    with TemporaryDirectory(prefix="bhsm_fourth_") as folder, ExitStack() as stack:
        archive,checks=loads(r,sol,c,stack,Path(folder),keys)
    buf=BytesIO()
    np.savez_compressed(buf,**archive)
    body=buf.getvalue()
    doc=fc.record(n,digest,checks,"Fourth-order optical loads at the composite frequencies")
    doc["sha256"]=sha256(body).hexdigest()
    return {f"optical_{n}.npz":body,f"optical_{n}.json":fc.ref.plain(doc)}


if __name__=="__main__":
    fc.cli(compute,__doc__)
