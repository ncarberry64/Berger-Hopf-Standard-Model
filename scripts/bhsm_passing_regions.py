"""Profile the occupied sky at both resolutions on the same four-degree history."""
from pathlib import Path
from contextlib import ExitStack
from tempfile import TemporaryDirectory
from types import SimpleNamespace as NS
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from scripts import bhsm_sixth_base as b, bhsm_fourth_optical as old
from bhsm.systems import passing_regions as pr


def inputs(n):
    r,fields,sol,a,c,digest=b.f.fa.inputs(n)
    mean,_,mh=b.old.load(n,"mean",digest)
    means=b.f.attach(r,fields,b.f.sector(r,0),pr.tc.fm.QUARTETS,mean)
    return NS(r=r,fields=fields,sol=sol,a=a,c=c,mean=means,triples={},double={},
              digest=b.sha256((digest+mh).encode()).hexdigest())


def calculate(s,g):
    with TemporaryDirectory(prefix="bhsm_passing_") as name,ExitStack() as stack:
        def allocate(tag,shape):
            return old.cached(stack,Path(name),tag,shape)
        return pr.integrate(s,g,allocate)


def main():
    a=b.arguments(__doc__,{50:72,62:104,70:116})
    s=inputs(a.primary)
    g=b.tr.kin.Orbits(s.r.response,a.order,{50:72,62:104,70:116}[a.order])
    data=calculate(s,g)
    print(data["profiles"][0,0],data["inventory"][0],flush=True)
    b.save("passing"+str(a.order),s.digest,data,[dict(key=p) for p in pr.KEYS],
           dict(angular=a.order,flight=g.steps,degree=4,linear_grid=s.r.orders[2:]),a.write,a.primary)


if __name__=="__main__":
    main()
