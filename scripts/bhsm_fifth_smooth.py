"""Smooth preparation, autonomous evolution and coherent return on one axis."""
from pathlib import Path
import os
import sys
for name in ("OMP_NUM_THREADS","MKL_NUM_THREADS","OPENBLAS_NUM_THREADS"):
    os.environ[name]="1"
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from types import SimpleNamespace as NS
import numpy as np
from scipy import linalg as la
from scripts import bhsm_fifth_third as f, bhsm_fifth_action as act
from bhsm.systems import smooth_fields as sf, shape_return as sr, triad as tr


def inputs(n):
    s=act.assets(n,2)
    r=s.r
    ts=sf.models(r)
    sf.operators(r,ts)
    local=sf.smooth_local.Local(r,ts)
    with np.load(f.fc.ref.path(f"loads_{n}.npz")) as pack:
        even=dict(pack)
    left=la.pinv((r.columns[:,:r.response.d.n]*r.response.d.scale[:r.response.d.n]).T)
    return NS(s=s,r=r,ts=ts,local=local,even=even,compare=sr.Compare(r),left=left)


def grid(model,order,steps):
    r=model.r
    s=model.s
    sky=sf.smooth_sky.Transport(r,tr.kin.Orbits(r.response,order,steps))
    cols=sf.history(r,model.ts,sky,model.even,s.c,s.triples)
    return sky,cols


def observe(sky,u):
    """Optical brightness relative to the undisturbed parent, on its original ray measure."""
    grid=sky.grid
    b=sky.values(u)
    signal=np.expm1(b)
    I=grid.i0
    w=grid.weights
    def moment(x):
        return ((x.mean(axis=(0,1)))*w).sum()
    inv=moment(I**.75*np.expm1(.75*b))/(w*I**.75).sum()
    angle=np.fft.rfft(signal,axis=0,norm="forward")
    mag=np.ones(len(angle))
    mag[1:-1]=np.sqrt(2)
    coeff=angle*mag[:,None,None,None]*np.sqrt(w/grid.steps)*I
    bound=u[0].real-2*abs(u[1:]).sum(axis=0)
    return coeff,dict(floor=np.exp(bound.min()),sky_min=np.exp(b.min()),peak=np.exp(b.max()),
                      inventory=inv,angular=moment(I*signal*grid.x),
                      cyclic=moment(I*signal*grid.y),sky_energy=moment(I*signal))


def run(model,pair,steps=32,fraction=1/64,phase=(0.,0.,0.),duration=2,prep=1/8,tol=2.e-11,regular=False):
    sky,cols=pair
    amp=model.s.a*fraction*np.exp(1j*np.array(phase))
    ref=sf.Reference(cols,amp)
    dt=2*np.pi/steps
    count=round(prep*steps)
    width=count*dt
    method=sf.Evolution(model.ts,sky,model.local,dt)
    q=ref.at(-width)
    state=method.start(q)
    records=[]
    series=[]
    issues=None
    peak=0.
    it=0
    lower=1.
    audit=[]
    report=dict(fraction=fraction,phase=phase,steps=steps,prep=count,dt=dt,
                orbit_order=sky.grid.x.shape[0],flight=sky.grid.steps,tol=tol,
                circuits=duration,records=records)
    if regular:
        report["endpoint_derivatives"]=7
        report["preparation"]=[]
    for j in range(-count,round(duration*steps)+1):
        try:
            if j!=-count:
                state,q,i,e=method.advance(state,ref,(j-1)*dt,width or dt,tol,regular)
                it=max(it,i)
                peak=max(peak,e)
            if regular and j<=0:
                h0=np.concatenate([sf.full(q,state)[m][0][t.test.ix.h] for m,t in enumerate(model.ts)])
                report["preparation"].append([j,la.norm(h0),la.norm(h0-prior)/dt if j!=-count else 0.])
                prior=h0
            if j<0:
                continue
            if j>0 and sky.grid.x.shape[0]>=17:
                audit.append([abs(step.omitted).tolist() for step in method.steps[:2]])
            x=sf.full(q,state)
            log=sf.sky_state(q,state)
            optical,obs=observe(sky,log)
            lower=min(lower,obs["floor"])
            now=model.compare.prepare(x)
            z=model.left@x[1][2]
            h=np.concatenate([x[m][0][t.test.ix.h] for m,t in enumerate(model.ts)])
            if j==0:
                start=now
                original=optical
                before=h
                z0=z
            row=model.compare.measure(start,now)
            angle=row["rotation"]
            align=np.exp(1j*angle*np.arange(len(original)))[:,None,None,None]
            row["norms"]["sky"]=la.norm(optical)
            row["residuals"]["sky"]=la.norm(original-align*optical)
            row["lower"]["sky"]=la.norm(abs(original)-abs(optical))
            if j==0:
                norms=row["norms"]
            rel={k:v/max(norms[k],1.e-30) for k,v in row["lower"].items()}
            score=max(rel[k] for k in ("em","shear","charge","sky","spin_plus","spin_minus"))
            series.append((j,score,rel["sky"],rel["charge"],rel["em"],rel["shear"],
                           *row["numbers"],obs["inventory"],row["volume"],obs["floor"],
                           la.norm(h-before)/dt,la.norm(state[5][model.ts[1].test.ix.h])))
            before=h
            if j<=2 or j%steps==0 or j==round(steps*duration):
                row.update(obs,step=j,time=j*dt,score=score,
                           common_scale=x[0][0][0].real,carrier_magnitude=abs(z),
                           phase_change=np.angle((z/z0)*np.exp(1j*model.r.k*j*dt)),
                           lapse_increment=series[-1][-2],lapse_correction=series[-1][-1])
                records.append(row)
                print(sky.grid.x.shape[0],steps,fraction,j,score,obs["floor"],
                      row["common_scale"],row["numbers"],flush=True)
        except (ValueError,FloatingPointError) as exc:
            issues=dict(step=j,reason=str(exc))
            print(issues,flush=True)
            break
    if audit:
        report["omitted"]=[np.max([row[m] for row in audit],axis=0) for m in (0,1)]
    a=np.array(series)
    report.update(failure=issues,defect=peak,iterations=it,floor=lower,
        columns=["step","score","sky","charge","em","shear","N1","N2","inventory","volume",
                 "floor","lapse_increment","primary_lapse_correction"])
    if len(a):
        report.update(drifts=np.max(abs(a[:,6:10]-a[0,6:10]),axis=0))
        if len(a)>steps//2:
            index=steps//2+np.argmin(a[steps//2:,1])
            report["best"]=a[index]
    return a,report

def compute(n,mode):
    model=inputs(n)
    data={}
    rows=[]
    if mode=="smooth":
        settings=(9,20)
        cases=[{},dict(steps=64),dict(steps=128,duration=1/8),dict(steps=64,prep=1/4,duration=1/8),
               dict(steps=64,prep=0.,duration=1/8)]
    elif mode=="refine":
        settings=(13,28)
        cases=[dict(steps=64)]
    elif mode=="mixed":
        settings=(17,36)
        cases=[dict(steps=32,prep=.5,regular=True,fraction=1/16,phase=(.4,-.7,1.))]
    elif mode=="long":
        settings=(21,44)
        cases=[dict(steps=32,prep=.5,regular=True,duration=3)]
    elif mode=="fine":
        settings=(17,36)
        cases=[dict(steps=64,prep=.5,regular=True)]
    elif mode=="regular":
        settings=(17,36)
        cases=[dict(steps=32,prep=.5,regular=True)]
    elif mode=="handoff":
        settings=(9,20)
        cases=[dict(steps=k,prep=.5,regular=True,duration=1/8) for k in (32,64,128)]
    elif mode=="audit":
        settings=(17,36)
        cases=[dict(steps=32)]
    elif mode=="phase":
        settings=(9,20)
        cases=[dict(steps=32,fraction=1/16,phase=(.4,-.7,1.)),
               dict(steps=32,fraction=1/16),dict(steps=32,fraction=1.,duration=2)]
    pair=grid(model,*settings)
    for i,kw in enumerate(cases):
        data[f"series_{i}"],report=run(model,pair,**kw)
        rows.append(report)
    return f.output(n,mode,model.s.digest,data,rows)


if __name__=="__main__":
    f.cli(compute,__doc__,("smooth","refine","audit","phase","handoff","regular","fine","long","mixed"))
