"""All local quintic sources including the response to the changing mean."""
from pathlib import Path
import sys
import os
for var in ("OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","OMP_NUM_THREADS"):
    os.environ[var]="1"
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))

from concurrent.futures import ProcessPoolExecutor
from types import SimpleNamespace as NS
import numpy as np
from scripts import bhsm_fifth_third as f
from bhsm.systems import triad as tr, fourth_mean as fm

from scripts import bhsm_fifth_action as act


def action(key):
    s=act.state
    test=tr.copy(s.t.test)
    test.z=tr.frequency(s.r.zs,key)
    groups=[[s.fields[q] for q in g] for g in fm.groupings(key) if len(g)>1]
    mean=[[s.fields[a],s.fields[b]] for a,b in fm.splits(key) if len(a)==1 and a[0]>0]
    if s.r.n==24:
        from bhsm.systems import sixth_local
        frame=NS(test=test,zero=s.t.trans)
        return (*sixth_local.drives(s.r,frame,s.fields,key),
                *tr.solve.sources(s.r.bg,test,s.t.trans,mean))
    return (*tr.solve.sources(s.r.bg,test,s.t.trans,groups),
            *tr.solve.sources(s.r.bg,test,s.t.trans,mean))


def compute(n):
    digest=act.assets(n,1).digest
    data={}
    rows=[]
    with ProcessPoolExecutor(max_workers=4,initializer=act.initialize,initargs=(n,1)) as pool:
        for j,(key,(x,y,u,v)) in enumerate(zip(f.FIFTH,pool.map(action,f.FIFTH),strict=True)):
            for name,val in zip(("loads","charge","mean_loads","mean_charge"),(x,y,u,v)):
                data[f"{name}_{j}"]=val
            rows.append(dict(key=key,field=np.linalg.norm(x),matter=np.linalg.norm(y)))
            print(n,j+1,key,rows[-1]["matter"],flush=True)
    return f.output(n,"action1",digest,data,rows)


if __name__=="__main__":
    f.cli(compute,__doc__)
