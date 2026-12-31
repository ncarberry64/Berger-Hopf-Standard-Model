"""Measure angular impulses on the independent freely released trajectory."""
from pathlib import Path
import argparse
import sys
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from scripts import bhsm_sixth_base as b, bhsm_parent_replay as rep
from bhsm.systems import smooth_sky as ss, live_exchange as live, torque_budget as tb


def get_profiles(folder,arch,d,evaluator=None):
    s=b.act.assets(24,2)
    info=d["diagnostics"]
    k,m,steps=info["parameters"][:3]
    n=24
    b.require((folder/"time24"/"done").read_text("ascii")==s.digest==info["input_sha256"],"release")
    if evaluator is None:
        grid=b.tr.kin.Orbits(s.r.response,k,m)
        sky=ss.Transport(s.r,grid)
        frame=live.Frame(s.r,sky)
    else:
        frame=evaluator(s.r)
    source=b.sha256(s.digest.encode())
    fourth=b.old.load(n,"mean",b.f.fa.inputs(n)[-1])[2]
    source.update((fourth+b.f.load(n,"double")[1]).encode())
    profiles=[]
    for j in range(2*steps+3):
        obj=rep.read(folder,"time24",j)
        b.require(abs(obj.t-arch["series"][j,0])<1.e-13,"time")
        source.update(obj.log.tobytes())
        for m,x in obj.x.items():
            for key,u in zip(("w","v","y"),x):
                source.update(u.tobytes())
        profiles.append(frame(obj))
        if j%20==0:
            print("Live stress",j,flush=True)
    b.require(source.hexdigest()==info["raw_history_sha256"],"all raw slices")
    return np.array(profiles)


def calculate(folder):
    arch,d,digest=b.read("finite_time",24)
    p=get_profiles(folder,arch,d)
    cols=dict(profiles=p)
    rows=[]
    for count in (20,25,28,32,36,40,44):
        for degree in ((3,5,7,9) if count==32 else (7,)):
            C,A,R,S=live.sample(arch["series"],arch["cuts"],p,count,degree)
            rows.append(dict(count=count,degree=degree,change=C,impulses=A))
            if count==32 and degree==7:
                cols.update(rates=R,storage=S)
            print(count,degree,-C[0,:,0]+C[1,:,1],C[4,:,0],flush=True)
    info=dict(source="time24",parent="0717e8fd",grid=[25,52],cuts=["high","low","outer_high","outer_low","whole"],
           raw_history=d["diagnostics"]["raw_history_sha256"],terms=tb.NAMES,
           components=tb.COMPONENTS[:2],fields=["J_phi","J_psi","F_phi","F_psi","T_phi"],
           order="cut, term, axis",physical_prediction=False,stability_proved=False)
    return digest,cols,rows,info


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder",type=Path)
    a=p.add_mutually_exclusive_group(required=True)
    a.add_argument("--write",action="store_true")
    a.add_argument("--check",action="store_true")
    args=p.parse_args()
    b.save("live_exchange",*calculate(args.folder),args.write,24)
