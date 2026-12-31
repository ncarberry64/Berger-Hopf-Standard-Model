"""Reconstruct the saved one-axis evolution without fixing its scale."""
from pathlib import Path
import argparse
import os
import sys
import json
from types import SimpleNamespace as NS
for name in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS"):
    os.environ[name]="1"
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import numpy as np
from scripts import bhsm_fifth_smooth as old, bhsm_fifth_third as f
from bhsm.systems import smooth_fields as sf

BASE="f51bde7be7d136d7c6f20726d760588f42c994ca"
CASES={
    "long":(21,44,32,3,1/64,(0.,0.,0.)),
    "fine":(17,36,64,3,1/64,(0.,0.,0.)),
    "time":(21,44,64,3,1/64,(0.,0.,0.)),
    "plus":(17,36,32,3,1/64,(0.,0.,0.)),
    "minus":(17,36,32,3,1/64,(0.,0.,0.)),
    "quartic":(21,44,32,3,1/64,(0.,0.,0.)),
    "angular":(25,52,32,2,1/64,(0.,0.,0.)),
    "mixed":(17,36,32,2,1/16,(.4,-.7,1.)),
}
REGIONAL={
    "regional24":(21,44,32,2,1/16,(.4,-.7,1.)),
    "refined24":(25,52,32,2,1/16,(.4,-.7,1.)),
    "time24":(25,52,64,2,1/16,(.4,-.7,1.)),
}


def path(name):
    return f.path("long_16.json").with_name("parent_"+name)



def displace(method,ref,state,epsilon):
    """Perturb only the initial data by a complete linear growing eigenvector."""
    from bhsm.systems import even_response as er
    from scipy.optimize import brentq
    t=method.ts[0]
    operator=NS(**vars(t),zero=t.trans)
    rate=brentq(lambda r:er.response(operator,1j*r)[0].real,1.,2.,xtol=1.e-14)
    z=1j*rate
    w=epsilon*er.response(operator,z)[1]
    matter=-(t.c@w)/(t.trans.diag+t.slope*z)
    poles=(t.blocks@w[t.sky])/(z-t.k)[:,None]
    out=list(state)
    for i,u in enumerate((w,z*w,matter,poles)):
        out[i]=out[i]+u
    out[4]=method.local(sf.full(ref,out))[0][1]
    sky=method.sky
    waves={m:np.zeros_like(col[0]) for m,col in ref.x.items()}
    waves[0]=w
    force=1j*sky.drive(sky.motion(waves))[0]
    out[-2]=out[-2].copy()
    out[-2][0]+=sky.grid.invert(force,(0,0),z).real
    print("Free initial displacement",epsilon,"rate",rate,flush=True)
    return tuple(out)


def history(model,order,flight,quartic):
    if quartic:
        from scripts import bhsm_fourth_mean as fourth
        from bhsm.systems import fourth_mean as fm
        s=model.s
        sky=sf.smooth_sky.Transport(model.r,sf.tr.kin.Orbits(model.r.response,order,flight))
        digest=f.fa.inputs(model.r.n)[-1]
        mean,_,_=fourth.load(model.r.n,"mean",digest)
        double,_=f.load(model.r.n,"double")
        for t in (model.ts[0],model.ts[2]):
            t.key=t.test.key
        extra=f.attach(model.r,{},model.ts[0],fm.QUARTETS,mean)
        extra.update(f.attach(model.r,{},model.ts[2],f.DOUBLE,double))
        cols=sf.history(model.r,model.ts,sky,model.even,s.c,s.triples,fourth=extra)
        return sky,cols
    return old.grid(model,order,flight)


def replay(tag,folder):
    order,flight,steps,duration,fraction,phase=(CASES|REGIONAL)[tag]
    model=old.inputs(24 if tag in REGIONAL else 16)
    print(tag,"operators",model.r.orders,flush=True)
    sky,cols=history(model,order,flight,tag in ("quartic","angular","refined24","time24"))
    amp=model.s.a*fraction*np.exp(1j*np.array(phase))
    ref=sf.Reference(cols,amp)
    del cols
    dt=2*np.pi/steps
    count=steps//2
    width=count*dt
    method=sf.Evolution(model.ts,sky,model.local,dt)
    q=ref.at(-width)
    state=method.start(q)
    target=folder/tag
    target.mkdir(exist_ok=True,parents=True)
    scales=[]
    # Retain extra slices on the far side of the last proper-time comparison.
    for j in range(-count,steps*duration+3):
        if j!=-count:
            state,q,i,e=method.advance(state,ref,(j-1)*dt,width,2.e-11,True)
        if j<0:
            if j%4==0:
                print(tag,"prepare",j,flush=True)
            continue
        if j==0 and tag in ("plus","minus"):
            state=displace(method,q,state,(1. if tag=="plus" else -1.)*2.**-51)
        x=sf.full(q,state)
        log=sf.sky_state(q,state)
        data={f"{name}{m}":a for m,u in x.items() for name,a in zip(("w","v","y"),u)}
        data.update(t=j*dt,log=log,iterations=i,error=e,
                    omitted=np.concatenate([k.omitted for k in method.steps[:2]]))
        scales.append(data["w0"][0].real)
        np.savez(target/f"slice_{j}.npz",**data)
        if j%8==0:
            print(tag,j,scales[-1],i,e,flush=True)
    if tag in ("long","fine","mixed"):
        record=json.loads(f.path(tag+"_16.json").read_bytes())["results"][0]
        error=max(abs(scales[row["step"]]-row["common_scale"]) for row in record["records"])
        print("Check previous scale marks",error,flush=True)
    (target/"done").write_text(model.s.digest,encoding="ascii")


def read(folder,tag,j):
    with np.load(folder/tag/f"slice_{j}.npz",allow_pickle=False) as data:
        state={m:tuple(data[f"{name}{m}"] for name in ("w","v","y")) for m in range(4)}
        return NS(t=float(data["t"]),x=state,log=data["log"],omitted=data["omitted"],
                  error=float(data["error"]),iterations=int(data["iterations"]))


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case",choices=CASES|REGIONAL)
    parser.add_argument("folder",type=Path)
    args=parser.parse_args()
    replay(args.case,args.folder)
