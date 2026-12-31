"""Local field drives for the double response and quintic return."""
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

def assets(n,target,extra=False):
    r,fields,sol,a,c,digest=f.fa.inputs(n)
    t=f.sector(r,3)
    data,third=f.load(n,"third")
    triples=f.attach(r,fields,t,f.THIRD,data)
    more={}
    if target==1 or extra:
        from scripts import bhsm_fourth_mean as fourth
        mean,_,mhash=fourth.load(n,"mean",digest)
        double,dhash=f.load(n,"double")
        meanfields=f.attach(r,fields,f.sector(r,0),fm.QUARTETS,mean)
        doubles=f.attach(r,fields,f.sector(r,2),f.DOUBLE,double)
        more=dict(mean=meanfields,double=doubles)
        third+=mhash+dhash
    digest=f.sha256((digest+third).encode()).hexdigest()
    return NS(r=r,fields=fields,sol=sol,c=c,a=a,digest=digest,triples=triples,
              target=target,t=f.sector(r,2) if target==2 else NS(test=r.first,
                    trans=tr.dm.transitions(r.bg,tr.df.A,0.,0,r.response.p.mode)),**more)


def initialize(n,target):
    global state
    state=assets(n,target)


def action(key):
    return f.processes(state.r,key,state.fields,state.t)


def compute(n,target=2,workers=3):
    keys=f.DOUBLE if target==2 else f.FIFTH
    digest=assets(n,target).digest
    archive={}
    rows=[]
    with ProcessPoolExecutor(max_workers=workers,initializer=initialize,initargs=(n,target)) as pool:
        for j,(p,(x,y)) in enumerate(zip(keys,pool.map(action,keys),strict=True)):
            archive[f"loads_{j}"]=x
            archive[f"charge_{j}"]=y
            rows.append(dict(key=p,field=np.linalg.norm(x),matter=np.linalg.norm(y)))
            print(n,target,j+1,p,rows[-1]["matter"],flush=True)
    return f.output(n,f"action{target}",digest,archive,rows)


if __name__=="__main__":
    f.cli(compute,__doc__)
