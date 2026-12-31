"""Does a stationary adjacent-circuit shear reading also balance charge and Maxwell?"""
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

def range_box(pair,lo,hi):
    A=np.asarray(pair)@[1.,1j]
    d=A.diagonal().real
    lower=np.minimum(lo**2*d,hi**2*d).sum(axis=1)
    upper=np.maximum(lo**2*d,hi**2*d).sum(axis=1)
    size=np.einsum("ni,ij,nj->n",hi,2*abs(np.triu(A,1)),hi)
    return np.stack([lower-size,upper+size],axis=1)


def ratios(table,a,box,n):
    x,y,u,v=box
    q=np.array(np.meshgrid(np.arange(n),np.arange(n))).reshape(2,-1).T
    def points(i):
        return np.column_stack([np.ones(len(q)),[x,u]+(q+i)*np.array([y-x,v-u])/n])*a
    lo,hi=points(0),points(1)
    def square(z):
        return np.array([z[:,i]*z[:,j] for i in range(3) for j in range(i,3)]).T
    lo2,hi2=map(square,(lo,hi))
    out={}
    for group in table:
        for which,val in table[group].items():
            g=range_box(val["quadratic"],lo,hi)
            h=range_box(val["quartic"],lo2,hi2)
            out[group,which]=(g,h)
    return out


def certify(table,a,box,n):
    out=ratios(table,a,box,n)
    sg,sj=out["shear","difference"]
    require(np.min(sg[:,0])>0 and np.max(sj[:,1])<0,"shear brackets")
    maximum=sg[:,1]/(-sj[:,1])
    bounds={}
    for k in ("charge","em"):
        g,j=out[k,"difference"]
        require(np.min(g[:,0])>0,"growth at small scale")
        bounds[k]=np.min(1+maximum*np.minimum(j[:,0],0.)/g[:,0])
    return dict(per_axis=n,box=box,remaining=bounds)


def compute(n):
    text=fc.path(f"mean_{n}.json").read_bytes().replace(b"\r\n",b"\n")
    src=json.loads(text)["results"]
    table=src["contrasts"]
    a=np.array(src["launch"])
    out=ratios(table,a,[1.,1.,1.,1.],1)
    point={}
    for (k,which),(g,j) in out.items():
        require(g.min()>0 and j.max()<0,"definite signs")
        point[k+"_"+which]=np.sqrt(-g[0]/j[0])
    orbit=fc.ref.old.inputs()["triad_analysis"]["results"][-1]["modes"]["charged"]["refined"]
    extents=np.array([orbit["sampled_min"],orbit["sampled_max"]])/a
    ratios_ref=extents[:,1:]/extents[::-1,:1]
    box=[.68,1.04,.55,1.21]
    require(np.all(ratios_ref[0]>box[::2]) and np.all(ratios_ref[1]<box[1::2]),"sample enclosure")
    tests=[certify(table,a,box,k) for k in (60,120)]
    print(n,tests)
    summary=dict(point=point,tests=tests,ratios_sampled=ratios_ref,
                 lower_radius=min(v["difference"]["relative_radius"] for v in table.values()))
    doc=fc.record(n,sha256(text).hexdigest(),summary,"Triangle bounds on the stored fourth-degree contrast matrices")
    return {f"bound_{n}.json":fc.ref.plain(doc)}


if __name__=="__main__":
    fc.cli(compute,__doc__)
