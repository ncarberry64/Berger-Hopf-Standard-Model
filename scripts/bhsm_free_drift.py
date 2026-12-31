"""Free projected phase slip and mode growth on complete finite time slices."""
from pathlib import Path
import argparse
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from scripts import bhsm_parent_replay as rep, bhsm_sixth_base as b
from bhsm.systems import region_norm as rn, finite_regions as fr, parent_frame as pf
from scipy import linalg as la
import numpy as np


def summary(B,data,steps):
    a=data["launch"]
    scale=abs(B)/a
    X=np.linalg.norm(B,axis=1)
    tau=np.arange(len(B))*2*np.pi/steps
    slow=(B/B[0])*np.exp(1j*tau[:,None]*b.tr.CENTERS)
    phases=np.unwrap(np.angle(slow),axis=0)
    slip=phases@np.array([-1.,-1.,2.])
    rates=np.array([rn.radial(data,y).sum()/(abs(y)**2).sum() for y in B])
    b.require(max(abs(np.diff(phases,axis=0)).ravel())<.1,"resolved demodulated phases")
    return dict(peak_strength=np.max(scale,axis=0),minimum_strength=np.min(scale,axis=0),
        norm_gain=X[-1]/X[0]-1,norm_step_min=min(np.diff(X)/X[:-1]),
        norm_mean_log_rate=np.log(X[-1]/X[0])/tau[-1],model_log_rate_range=[min(rates),max(rates)],
        final_phase_offsets=phases[-1],relative_phase_change=slip[-1],
        relative_phase_range=[min(slip),max(slip)],mode_gain=abs(B[-1]/B[0])-1)


def calculate(folder):
    traces={}
    rows=[]
    hashes={}
    for n in (16,24):
        data,h=b.f.load(n,"return")
        drift,k=b.f.load(n,"drift")
        hashes[f"rate{n}"],hashes[f"drift{n}"]=h,k
        r=b.f.fa.inputs(n)[0]
        d=r.response.d
        left=la.pinv((r.columns[:,:d.n]*d.scale[:d.n]).T)
        b.require(np.max(abs(left@(r.columns[:,:d.n]*d.scale[:d.n]).T-np.eye(3)))<1.e-10,
                  "projected basis")
        solved=drift["b_1_5"][:257]
        traces[f"model{n}"]=solved
        rows.append(dict(tag=f"model{n}",**summary(solved,data,128)))
        if n==16:
            path=rep.path("mixed_16.json")
            raw=path.read_bytes().replace(b"\r\n",b"\n")
            hashes["mixed"]=b.sha256(raw).hexdigest()
            b.require(b.sha256(path.with_suffix(".npz").read_bytes()).hexdigest()==
                      b.json.loads(raw)["sha256"],"previous finite run")
            with np.load(path.with_suffix(".npz"),allow_pickle=False) as x:
                B=np.stack([left@x[f"trip{j}_y1"] for j in range(3)])
                view=pf.Profiles(r)
                caps=fr.Regions(r.bg)
                charges=[]
                for j in range(3):
                    state={m:tuple(x[f"trip{j}_{k}{m}"] for k in ("w","v","y")) for m in range(4)}
                    g,psi=view._reconstruct(state)
                    local=fr.local(r.bg,g,psi)
                    charges.append(caps.sample(local,np.zeros((32,7)))[:,:3])
                traces["marks16"]=np.stack(charges)
            traces["mixed"]=B
            rows.append(dict(tag="mixed",**summary(B,data,1)))
            continue
        for tag,archive in (("regional24","finite_regions"),("refined24","finite_refined"),
                            ("time24","finite_time")):
            x,doc,raw=b.read(archive,24)
            hashes[tag]=raw
            steps=rep.REGIONAL[tag][2]
            b.require(doc["diagnostics"]["parameters"][2:]==[steps,2,1/16,[.4,-.7,1.]],"same launch")
            Y=np.stack([rep.read(folder,tag,k).x[1][2] for k in range(2*steps+1)])
            for k in range(3):
                b.require(np.array_equal(Y[steps*k],x[f"trip{k}_y1"]),"same complete slices")
            B=np.stack([left@y for y in Y])
            traces[tag]=B
            traces["marks_"+tag]=x["cuts"][[0,steps,2*steps],:,:3]
            err=abs(B-solved[::128//steps])/abs(solved[::128//steps])
            rows.append(dict(tag=tag,maximum_relative_difference=np.max(err,axis=0),
                             **summary(B,data,steps)))
    info=dict(phase="2 arg b3 - arg b1 - arg b2, net change in radians",elapsed="4 pi optical time",
              launch="reference/16 with phases 0.4, -0.7, 1",hashes=hashes,
              marks=["latitude","signed charge","current"],full_nonlinear_solution=False)
    return b.sha256("".join(hashes.values()).encode()).hexdigest(),traces,rows,info


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder",type=Path)
    opt=parser.add_mutually_exclusive_group(required=True)
    opt.add_argument("--write",action="store_true")
    opt.add_argument("--check",action="store_true")
    args=parser.parse_args()
    b.save("free_drift",*calculate(args.folder),args.write,24)
