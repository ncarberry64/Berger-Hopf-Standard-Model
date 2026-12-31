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


from scripts import bhsm_fifth_optical as opt
from bhsm.systems import even_loads as el, triad_optical
from concurrent.futures import ThreadPoolExecutor
from types import SimpleNamespace as NS


def calculate(s,keys,workers):
    grid=s.r.grid
    flow=triad_optical.Flow(grid,s.r.ws,s.r.zs)
    rows=[]
    loads=[]
    means=[]
    with TemporaryDirectory(prefix="bhsm_") as name,ExitStack() as stack:
        waves=opt.motion(s,stack,Path(name))
        def one(key):
            fields=opt.local(waves,key)
            raw=fo.source(grid,key,fields,s.r.zs)
            total=fo.primary_load(grid,raw)
            z=tr.frequency(s.r.zs,key)
            source=[]
            for a,b in fm.splits(key):
                if len(a)==1 and a[0]>0:
                    pair=NS(key=tr.df.O,z=tr.frequency(s.r.zs,b),motion=fields[b])
                    source.append(el._mixed(flow,a[0],pair,z))
            mean=sum(col[:,1] for col in tr.kin.project(grid,source))
            row=dict(key=key,relative_trace=raw[3]/max(abs(raw[0]).max(),1.e-30),
                     total=np.linalg.norm(total),mean=np.linalg.norm(mean))
            return total,mean,row
        with ThreadPoolExecutor(max_workers=workers) as pool:
            for j,(x,y,row) in enumerate(pool.map(one,keys)):
                print(s.r.n,j+1,row["key"],row["relative_trace"],flush=True)
                loads.append(x)
                means.append(y)
                rows.append(row)
    return dict(load=np.array(loads),mean=np.array(means)),rows


def batched(s,keys):
    from bhsm.systems import primary_transport as pt
    index=pt.so.algebra(keys,axis=1)
    def run(group):
        with TemporaryDirectory(prefix="bhsm_primary_") as name,ExitStack() as stack:
            def allocate(tag,shape):
                return old.cached(stack,Path(name),tag,shape)
            return pt.solve(s,s.r.grid,group,allocate)
    load,error=run(index)
    mean,err=run(pt.restricted(index))
    rows=[dict(key=p,relative_trace=t,mean_trace=e,total=np.linalg.norm(x),mean=np.linalg.norm(y))
          for p,t,e,x,y in zip(keys,error,err,load,mean,strict=True)]
    return dict(load=load,mean=mean),rows


def compute(n):
    s=act.assets(n,1)
    data,rows=calculate(s,f.FIFTH,2) if n==16 else batched(s,f.FIFTH)
    return f.output(n,"optical1",s.digest,data,rows)


if __name__=="__main__":
    f.cli(compute,__doc__)
