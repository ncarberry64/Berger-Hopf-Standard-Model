"""Test return on the reference, on the volume-matched parent and by individual clocks."""
from pathlib import Path
import argparse
import json
import sys
import os
for name in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS"):
    os.environ[name]="1"
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))

import numpy as np
from scipy import linalg as la

from scripts import bhsm_parent_replay as rep
from bhsm.systems import differential_clocks, parent_frame as pf, parent_audit as pa
from bhsm.systems import smooth_fields as sf, triad as tr, triad_optical as to
from bhsm.systems.gap_metric import require

f=rep.f
CASES=rep.CASES


def prepare():
    raw,r,info,even,a,digest=f.fc.drv.inputs(16)
    return r,even,a,digest


def resolution(r,t,even,order,flight):
    """Three global second-order rows, evaluated on exactly the same linear fields."""
    g=tr.kin.Orbits(r.response,order,flight)
    flow=to.Flow(g,r.ws,r.zs)
    slots=np.flatnonzero(~t.test.keep)-t.sky.start
    v=np.stack([g.orbit(tau)[2] for tau in g.times])
    pos=np.stack([abs(g.orbit(tau)[0]) for tau in g.times])
    probes=slots[1:]-t.basis.count
    # The inactive rotation tests have constant coefficients in optical time.
    shifts=t.basis.evaluate(pos.ravel()**2)[1][:,probes]
    tests=-np.einsum("nki,ni->kn",shifts,v.reshape(-1,3)).reshape(2,*pos.shape).conj()
    high,low=[],[]
    for i,p in enumerate(tr.BEATS):
        lapse,bright,*_=flow.second(p)
        low.append([g.average(lapse),*[g.average(b*bright) for b in tests]])
        high.append(even[f"optical_{i}"][slots])
    return np.array(low),np.array(high)


def beat(r,a,t,coeff):
    result=0.
    for p,col in zip(tr.BEATS,coeff):
        w=a[-p[0]-1].conj()*a[p[1]-1]*np.exp(-1j*t*tr.frequency(r.zs,p))
        result+=(1 if p==tr.reverse(p) else 2)*(w*col).real
    return result


def shape_distance(frame):
    # Magnitude-only lower bound after independent norm removal.
    return {k:np.sqrt(max(0.,(d*d-(frame["norms"][k]-1)**2)/frame["norms"][k]))
            for k,d in frame["lower"].items()}


def assess(tag,folder,common):
    r,even,a,digest=common
    order,flight,steps,marks,fraction,phase=CASES[tag]
    a=a*fraction*np.exp(1j*np.array(phase))
    view=pf.Profiles(r)
    clocks=differential_clocks.Clocks(view)
    labels=["k","size","H","P","lapse","expansion","covariance","identity","N1","N2",
            "C1","J1","J2","dipole","floor","error"]
    read=lambda j:rep.read(folder,tag,j)
    series=[]
    checks=[]
    for j in range(steps*marks+(2 if steps==64 else 3)):
        obj=read(j)
        frame,old,h=view.prepare_pair(obj.x)
        clocks.step(obj.t,obj.x,h.a)
        require(abs(obj.t-j*2*np.pi/steps)<1.e-13,"unchanged time grid")
        if not j:
            start=frame
            origin=old
            labels+=list(frame.signals)+["em"]
        rel=pf.compare(view,start,frame)
        floor=np.exp(np.min(obj.log[0].real-2*abs(obj.log[1:]).sum(axis=0)))
        series.append([j,h.da,h.H,h.P,h.lapse,h.expansion,h.covariance,h.identity,*frame.numbers,
                       *obj.omitted[:3].real,abs(obj.omitted[3]),floor,obj.error,
                       *[rel["lower"][key] for key in labels[16:]]])
        if j%steps==0:
            scale=obj.x[0][0][0].real
            checks.append(dict(t=obj.t,scale=scale,volume=h.vol,H=h.H,P=h.P,
                fixed=pf.compare(view,origin,old),moving=rel,pattern=shape_distance(rel),
                projected_scale=scale/pf.growth(steps)**(j//steps),
                offsets=clocks.history[-1]["offset"],drift=clocks.history[-1]["drift"]))
            print(tag,j,scale,rel["lower"]["charge"],rel["lower"]["shear"],flush=True)
    data=np.array(series)
    times=data[:,0]*2*np.pi/steps
    ts=sf.models(r)
    low,high=resolution(r,ts[0],even,order,flight)
    sky=sf.smooth_sky.Transport(r,tr.kin.Orbits(r.response,order,flight))
    audit=pa.Audit(r,ts)
    targets=2*np.pi*np.arange(marks+1)
    matched=pf.section_times(times,data[:,4],targets)
    probe_times=[clocks.match(t) for t in targets]
    archive={"series":data,"clock_points":clocks.points}
    for label in probe_times[0]:
        archive["normal_"+label]=np.stack([x[label] for x in probe_times])
    for j,(mark,time) in enumerate(zip(targets,matched)):
        row=checks[j]
        obj=read(j*steps)
        audit_metrics=audit.measure(r,sky,pf.split(r.bg,view._reconstruct(obj.x)[0])[1],obj.x,obj.log)
        row["audit"]=audit_metrics
        row["raw_minus_stage"]=audit_metrics["relative_constraints"]-obj.omitted[:3].real
        row["quadrature_difference"]=beat(r,a,mark,low-high)
        row["remaining"]=audit_metrics["relative_constraints"]-row["quadrature_difference"]
        section=pf.interpolate(times,time,read)
        moving,fixed,h=view.prepare_pair(section.x)
        narrow=pf.interpolate(times,time,read,4)
        control=view.prepare_pair(narrow.x)[0]
        row.update(section_time=time,proper=pf.compare(view,start,moving),
                   interpolation_check=pf.compare(view,moving,control)["residuals"],
                   proper_fixed=pf.compare(view,origin,fixed))
        for m,fields in obj.x.items():
            for name,x in zip(("w","v","y"),fields):
                archive[f"trip{j}_{name}{m}"]=x
        if j:
            row["light_norm_gain"]=audit_metrics["proper_intensity"]/checks[0]["audit"]["proper_intensity"]-1
            row["probe_time_range"]=[min(probe_times[j]["time"]),max(probe_times[j]["time"])]
            for key in ("delta_charge","delta_em","shear"):
                test=probe_times[j][key]
                ref=probe_times[0][key]
                row["probes_"+key]=la.norm(test-ref)/la.norm(ref)
    earlier=rep.f.path(tag+"_16.json")
    replay=None
    if earlier.exists():
        saved=json.loads(earlier.read_bytes())["results"][0]
        replay=max(abs(data[row["step"],1]-row["common_scale"]) for row in saved["records"])
        require(replay<1.e-12,"scale comparison with previous marks")
    stop=steps*marks+1
    d=data[:stop]
    signal=d[steps:,[labels.index(k) for k in ("charge","shear","em")]].max(axis=1)
    facts=dict(tag=tag,parameters=CASES[tag],Ndrift=abs(d[:,8:10]-d[0,8:10]).max(axis=0),
         analytic=pf.growth(steps),continuous=np.exp(2*np.pi*np.sqrt(2)),
         min_score=signal.min(),min_step=steps+signal.argmin(),
         floor=d[:,14].min(),max_clock_identity=abs(d[:,7]).max(),
         max_independent=abs(d[:,10:14]).max(axis=0),steps_error=d[:,15].max(),
         scale_replay=replay,columns=labels,checkpoint=rep.BASE)
    return archive,checks,facts


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder",type=Path)
    parser.add_argument("cases",nargs="+",choices=CASES)
    flag=parser.add_mutually_exclusive_group(required=True)
    flag.add_argument("--write",action="store_true")
    flag.add_argument("--check",action="store_true")
    args=parser.parse_args()
    common=prepare()
    for tag in args.cases:
        pack,marks,details=assess(tag,args.folder,common)
        f.BASE=rep.BASE
        files=f.output(16,tag,common[-1],pack,marks,details)
        for name,body in files.items():
            out=rep.path(name)
            if args.write:
                out.write_bytes(body)
            saved=out.read_bytes()
            require((saved if name.endswith(".npz") else saved.replace(b"\r\n",b"\n"))==body,name)
            print("Wrote" if args.write else "Checked",out.name,flush=True)


if __name__=="__main__":
    main()
