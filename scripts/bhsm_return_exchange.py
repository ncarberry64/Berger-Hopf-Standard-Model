"""Separate transient inward transfers from persistent gain on a single surface."""
from pathlib import Path
import sys
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from scripts import bhsm_torque_budget as primary
from bhsm.systems import return_exchange as re
b=primary.b
TARGET=primary.TARGET.with_name("return_exchange.json")


def run():
    hashes={}
    def load(name):
        raw=TARGET.with_name(name+".json").read_bytes().replace(b"\r\n",b"\n")
        hashes[name]=b.sha256(raw).hexdigest()
        doc=b.json.loads(raw)
        b.require(doc["checkpoint"]==primary.BASE,name)
        if "sha256" not in doc:
            return doc
        path=TARGET.with_name(name+".npz")
        b.require(b.sha256(path.read_bytes()).hexdigest()==doc["sha256"],name)
        with np.load(path,allow_pickle=False) as x:
            return dict(x)
    fields=load("field_exchange")
    charged=load("charged_exchange")
    budget=load("torque_budget")
    results={}
    for n,k in ((16,50),(24,62)):
        out={}
        x,_,h=b.read(f"torque{k}",n)
        b.require(budget["hashes"][f"torque{k}"]==h,"same sky")
        for count in (56,72):
            p,z,N,a=re.reconstruct(x["profiles"],fields,charged,n,count)
            A=a*np.exp(1j*np.array([.4,-.7,1]))/16
            rates,c=re.proper_series(p,z,N,A)
            C,I=re.tb.change(re.sp.complete(p),z,N,a)
            signal=(np.expm1(4*np.pi*rates)@c).real
            b.require(np.max(abs(signal-I.sum(axis=0)))<1.e-17,"proper impulses")
            mean=(np.expm1(2*np.pi*rates)**2/rates@c).real/(2*np.pi)
            b.require(np.max(abs(mean-C.sum(axis=0)))<1.e-17,"proper means")
            ref=budget["results"][str(n)]["resolutions"][str(count)]["regions"]
            b.require(abs(mean[-1]-ref["narrow"]["change"][0])<1.e-15,"same passing sense")
            paths,dur=re.turning_points(rates,c,4096)
            coarse,other=re.turning_points(rates,c,1024)
            for nm,u in paths.items():
                b.require(u["reversals"]==coarse[nm]["reversals"],"resolved reversals")
                b.require(abs(u["positive"]-coarse[nm]["positive"])<1.e-15,"gross inflow")
            b.require(max(abs(v-other[key]) for key,v in dur.items())<1.e-9,"joint intervals")
            proofs=re.phase_tests(p,z,N,a,n==24 and count==72)
            out[str(count)]=dict(paths=paths,durations=dur,change=mean,impulse=signal,proofs=proofs)
            print(n,count,mean,flush=True)
        results[str(n)]=out
    return b.f.fc.ref.plain(dict(checkpoint=primary.BASE,hashes=hashes,results=results,
         order=re.TRACKS,degree=4,assumptions=["core fluxes include the moving-edge sweep",
        "positive is along each stationary passing or matter rotation",
        "reference / 16 with phases (0.4, -0.7, 1) through normal age 4 pi",
        "bracketed sign changes at two samplings, no guarantee against missed double crossings"],
        stability_proved=False,physical_prediction=False,FULL_BHSM_COMPLETE=False))


if __name__=="__main__":
    args=b.arguments(__doc__)
    raw=run()
    if args.write:
        TARGET.write_bytes(raw)
    b.require(TARGET.read_bytes().replace(b"\r\n",b"\n")==raw,"cycle")
    print("Verified",TARGET.name)
