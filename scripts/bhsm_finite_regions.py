"""Compare finite signed currents, flow and pressure with an independent retarded calculation."""
from pathlib import Path
import argparse
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from scripts import bhsm_parent_replay as rep, bhsm_sixth_base as b
from bhsm.systems import finite_regions as fr, parent_frame as pf, parent_audit as pa
from bhsm.systems import smooth_fields as sf, triad as tr
import numpy as np


def measure(folder,tag,n):
    order,flight,steps,duration,fraction,phase=rep.REGIONAL[tag]
    s=b.act.assets(n,2)
    b.require((folder/tag/"done").read_text("ascii")==s.digest,"completed release")
    r=s.r
    view=pf.Profiles(r)
    syscheck=pa.Audit(r,sf.models(r))
    sky=sf.smooth_sky.Transport(r,tr.kin.Orbits(r.response,order,flight))
    rays=fr.Rays(r,sky)
    caps=fr.Regions(r.bg)
    records=[]
    cuts=[]
    controls=[]
    audits=[]
    states={}
    source=b.sha256(s.digest.encode())
    if tag in ("refined24","time24"):
        fourth=b.old.load(n,"mean",b.f.fa.inputs(n)[-1])[2]
        source.update((fourth+b.f.load(n,"double")[1]).encode())
    for j in range(duration*steps+3):
        obj=rep.read(folder,tag,j)
        b.require(abs(obj.t-j*2*np.pi/steps)<1.e-13,"uniform optical samples")
        source.update(obj.log.tobytes())
        for m,x in obj.x.items():
            for key,u in zip(("w","v","y"),x):
                source.update(u.tobytes())
                if j%steps==0:
                    states[f"trip{j//steps}_{key}{m}"]=u
        g,psi=view._reconstruct(obj.x)
        _,h=pf.split(r.bg,g)
        local=fr.local(r.bg,g,psi)
        optical,inv=rays(obj,h.a)
        cuts.append(caps.sample(local,optical))
        controls.append(caps.sample(local,optical,25))
        total=optical[0]
        floor=np.exp(np.min(obj.log[0].real-2*abs(obj.log[1:]).sum(axis=0)))
        records.append([obj.t,h.lapse,h.da,h.P,h.identity,r.bg.w@local[:,1],inv,total[0],
                        total[5],total[6],floor,*obj.omitted[:3].real,abs(obj.omitted[3]),obj.error])
        if j%steps==0:
            audit=syscheck.measure(r,sky,h,obj.x,obj.log)
            b.require(abs(audit["light_energy"]*h.a-total[0])<1.e-9,"optical energy")
            audits.append(audit)
            print(j,records[-1][:10],audit["relative_constraints"],flush=True)
    samples=np.array(cuts)
    series=np.array(records)
    t,N=series[:,:2].T
    def summarize(values):
        return fr.means(t,N,np.array(values))
    end,first,delta=summarize(samples)
    rows=[dict(first=x,change=y) for x,y in zip(first,delta)]
    info=dict(order=n,parameters=rep.REGIONAL[tag],stage_tolerance=2.e-11,normal_sections=end,
              raw_history_sha256=source.hexdigest(),input_sha256=s.digest,audit=audits,
              checks=dict(inventory_span=np.ptp(series[:,6]),min_floor=min(series[:,10]),
                          charge=max(abs(series[:,5])),max_stage=np.max(abs(series[:,11:]),axis=0),
                          coarser_time_change=fr.means(t,N,samples,2)[2],
                          coarser_profile_change=summarize(controls)[2]),
              fields=["time","lapse","scale_minus_one","momentum","scale_identity","signed_charge",
                      "inventory","passing_energy_scaled","Jphi","Jpsi","sky_floor",
                      "stage_lapse","stage_J1","stage_J2","stage_dipole","step_error"],
              caps=["narrow high","narrow low","wide high","wide low"],
              measures=["cut","signed_charge","current","energy","directed_flow","pressure","rotation"],
              retained_spatial_modes=[0,1,2,3],preparation=("quartic" if tag in ("refined24","time24") else "cubic")+", smooth over negative half circuit",
              stability_proved=False,mean_constraints_exact=False,physical_prediction=False)
    data=dict(series=series,cuts=samples,comparison=np.array(controls),**states)
    return source.hexdigest(),data,rows,info


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder",type=Path)
    which=parser.add_mutually_exclusive_group()
    which.add_argument("--refine",action="store_true")
    which.add_argument("--time",action="store_true")
    opt=parser.add_mutually_exclusive_group(required=True)
    opt.add_argument("--write",action="store_true")
    opt.add_argument("--check",action="store_true")
    args=parser.parse_args()
    tag,name=("time24","finite_time") if args.time else (
        ("refined24","finite_refined") if args.refine else ("regional24","finite_regions"))
    b.save(name,*measure(args.folder,tag,24),args.write,24)
