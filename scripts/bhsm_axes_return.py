"""Solve the mixed fourth-degree means of the three matched two-axis families."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys
import numpy as np
from types import SimpleNamespace as NS
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from scripts import bhsm_fourth_mean as fm, bhsm_fourth_optical as opt
from bhsm.systems import axes_return as ar
from bhsm.systems.gap_metric import require

tr = ar.tr
BASE = "12c47e787c702e24431fd52c8ad36af84d7faf57"
ROOT = fm.fc.path("mean_16.json").parent
CUT = .900052642116


def attach(r,sol,waves,key,x,y):
    t = tr.copy(sol[(-1,1)].test)
    t.z = tr.frequency(r.zs,key)
    field = tr.df.synthesize(t,x)
    tr.dm.attach(field,tr.dm.transitions(r.bg,tr.df.O,t.z,r.orders[1]),y)
    waves[key] = field


def compute(n,i):
    r,fields,sol,a,_,digest = fm.fa.inputs(n)
    archive,_,mh = fm.load(n,"mean",digest)
    mixed = json.loads((ROOT/"mixed_bends.json").read_bytes())["results"][str(n)]
    mh2 = sha256(json.dumps(mixed,sort_keys=True).encode()).hexdigest()
    w,m,k,d = ar.prepare(r,sol,i,mixed)
    print(n,i,"cubic",d,flush=True)
    act,sky,raw,lower = ar.quartic_drive(r,sol,w,m,k)
    t = fm.frame(r,sol)
    v = fm.solve(r,t,act,sky,0,k)
    pop = ar.fm.numbers(r.bg,k,w,{},r.zs)
    attach(r,sol,w,k,v.x,v.y)
    case = NS(test=t.test,basis=sol[(-1,1)].basis,key=tr.df.O,wave=v.x,z=v.z)
    ar.mb.induced(r,[case])
    light = raw[1]+case.induced
    whole = ar.whole(r.bg,w,k,r.grid,light)
    inv = opt.inventory(r.grid,k,lower,light)/r.grid.average(r.grid.i0**.75)
    checks = dict(cubic=d,mean=v.checks,trace=raw[3],numbers=abs(v.mean+pop.other.sum(axis=0)),
                  inventory=abs(inv),whole=whole)
    print(n,i,"fourth",checks,flush=True)
    del m,raw,lower,light
    p,q,u = (-i,i),(-i-3,i+3),(-i,-i,i,i)
    j = ar.fm.QUARTETS.index(u)
    single = {key:fields[key] for key,_ in ar.fm.splits(u)}
    attach(r,sol,single,u,archive[f"wave_{j}"],archive[f"matter_{j}"])
    lapse = ar.tc.sp.lapse(r.bg,{t:x for t,x in single.items() if len(t)<=2})
    lapse = {():lapse[()],p:lapse[p],q:lapse[p].conjugate()}
    report = {}
    for label,b in (("narrow",CUT),("wide",2*CUT-1)):
        mix = ar.measure(r.bg,r.zs,w,(p,q,k),b)
        own = ar.measure(r.bg,r.zs,single,(p,u),b)
        require(np.max(abs(own[p]-mix[p]))<1.e-8,"same isolated coefficient")
        terms = {**mix,u:own[u]}
        initial = a[i-1]/16
        coef = ar.delta(terms,r.zs,lapse)
        rows = np.array([coef[z]*initial**len(z) for z in (p,q,u,k)])
        print(n,i,label,rows[:,[0,6,5,11]],flush=True)
        report[label] = dict(terms=rows, coefficients=np.array([terms[z].real for z in (p,q,u,k)]),
                             max_imaginary=max(abs(terms[z].imag).max()*initial**len(z) for z in terms))
    return fm.fc.ref.plain(dict(checkpoint=BASE,primary=n,label=i,mixed_sha256=mh2,mean_sha256=mh,
        amplitudes=a/16,frequency=tr.timing_series.pair(r.zs),lapse=[lapse[()].real,lapse[p].real],
        columns=["upper K","edge","frame","Lorentz","residual","current",
                 "lower K","edge","frame","Lorentz","residual","current","charge","EM","shear"],
        rows=["A2","B2","A4","A2 B2"], B4="A4 with regions exchanged",
        results=report,checks=checks,physical_prediction=False,stability_proved=False,
        full_nonlinear_solution=False,FULL_BHSM_COMPLETE=False))


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("n",type=int,choices=(16,24))
    parser.add_argument("mode",type=int,choices=(1,2,3))
    op = parser.add_mutually_exclusive_group(required=True)
    op.add_argument("--write",action="store_true")
    op.add_argument("--check",action="store_true")
    args = parser.parse_args()
    target = ROOT/f"axes_return_{args.n}_{args.mode}.json"
    raw = compute(args.n,args.mode)
    if args.write:
        target.write_bytes(raw)
    require(target.read_bytes().replace(b"\r\n",b"\n")==raw,"two-axis return")
    print("Verified",target.name)
