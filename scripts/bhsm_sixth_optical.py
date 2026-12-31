"""Check the sextic optical load at fixed lower fields and linear operator."""
from pathlib import Path
from contextlib import ExitStack
from tempfile import TemporaryDirectory
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from scripts import bhsm_sixth_base as b, bhsm_fourth_optical as old
from bhsm.systems import sixth_optical as so
import numpy as np


GRIDS={21:44,25:52,29:60,37:72,50:72,58:84}
RESOLUTIONS={**GRIDS,62:104}


def run(s,grid,keys):
    with TemporaryDirectory(prefix="bhsm_sixth_") as name,ExitStack() as stack:
        def allocate(tag,shape):
            return old.cached(stack,Path(name),tag,shape)
        return so.compute(s,grid,keys,allocate)


def main():
    a=b.arguments(__doc__,RESOLUTIONS)
    s=b.inputs(a.primary)
    n=a.order
    g=b.tr.kin.Orbits(s.r.response,n,RESOLUTIONS[n])
    load,inv,trace=run(s,g,b.KEYS)
    print("Max trace defect",max(trace))
    rows=[dict(key=p,trace=t,inventory=b.tr.timing_series.pair(v))
          for p,v,t in zip(b.KEYS,inv,trace)]
    b.save(f"optical{n}",s.digest,dict(load=load,inventory=inv,trace=trace),
           rows,dict(order=n,flight=g.steps,terms=len(rows)),a.write,s.r.n)


if __name__=="__main__":
    main()
