"""Independent fourth-order charged numbers and geometric/Maxwell source columns."""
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


def inputs(n):
    raw,r,info,data,a,digest=fc.drv.inputs(n)
    b=fc.path(f"columns_{n}.json").read_bytes().replace(b"\r\n",b"\n")
    doc=json.loads(b)
    src=fc.path(f"columns_{n}.npz")
    require(doc["inputs_sha256_lf"]==digest and doc["sha256"]==sha256(src.read_bytes()).hexdigest(),
            "cubic input chain")
    with np.load(src,allow_pickle=False) as saved:
        columns=dict(saved)
    require(max(abs(columns["zs"]-r.zs))<1.e-13,"modes")
    sol=fc.pairs(r,data)
    fields=fm.add_cubic(r,columns,sol)
    return r,fields,sol,a,columns,sha256(b).hexdigest()


def measure(r,fields,a):
    ops={}
    rows=[fm.numbers(r.bg,p,fields,ops,r.zs) for p in fm.QUARTETS]
    pair=tr.timing_series.pair
    terms=[dict(key=u.key,z=pair(u.z),drive=pair(u.drive),interference=pair(u.other),
                mean=pair(u.mean),defect=pair(u.defect),relative=u.relative,
                derivative_defect=abs(u.z*u.defect)) for u in rows]
    snapshots=[]
    for phase in (0.,.5*np.pi,np.pi):
        launch=a*np.exp(1j*np.array([0.,0.,phase/2]))
        for time in (0.,2.,4.,8.):
            parts={k:fm.total(rows,r.zs,launch,time,k) for k in ("mean","other","drive","defect")}
            snapshots.append(dict(phase=phase,t=time,**parts))
    return dict(terms=terms,launch=a,snapshots=snapshots,
                peak_relative=np.max([u.relative for u in rows],axis=0))


def compute(n):
    r,fields,sol,a,columns,digest=inputs(n)
    summary=measure(r,fields,a)
    print("Number defects",summary["peak_relative"],flush=True)
    test=tr.copy(sol[(-1,1)].test)
    trn=tr.dm.transitions(r.bg,tr.df.O,0.,r.orders[1])
    archive={}
    for j,p in enumerate(fm.QUARTETS):
        test.z=tr.frequency(r.zs,p)
        trn.diag=tr.dm.transitions(r.bg,tr.df.O,test.z,r.orders[1]).diag
        groups=[[fields[q] for q in g] for g in fm.groupings(p) if len(g)>1]
        f,c=tr.solve.sources(r.bg,test,trn,groups)
        archive[f"loads_{j}"]=f
        archive[f"charge_{j}"]=c
        print(n,j+1,p,la.norm(f),la.norm(c),flush=True)
    buf=BytesIO()
    np.savez_compressed(buf,**archive)
    body=buf.getvalue()
    doc=fc.record(n,digest,summary,"All mean products, independent population transfer and local sources")
    doc["sha256"]=sha256(body).hexdigest()
    return {f"action_{n}.npz":body,f"action_{n}.json":fc.ref.plain(doc)}


if __name__=="__main__":
    fc.cli(compute,__doc__)
