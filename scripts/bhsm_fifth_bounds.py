"""All-phase rate bounds in the inherited box of varying amplitude ratios."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from scripts import bhsm_fifth_return as ret, bhsm_fifth_third as f
from bhsm.systems import triad as tr
import numpy as np


def lower(keys,v,a,target,lo,hi):
    # (r2,r3) rescale the second and third magnitudes relative to the first.
    # Combine opposite phase vectors BEFORE taking absolute values.
    modes={}
    for p,row in zip(keys,v):
        phase=tuple(p.count(j)-p.count(-j)-(target==j-1) for j in (1,2))
        val=row[target]*np.prod([a[abs(i)-1] for i in p])/a[target]
        if phase<(0,0):
            phase=tuple(-j for j in phase)
            val=val.conjugate()
        exp=tuple(p.count(j)+p.count(-j)-(target==j-1) for j in (2,3))
        c=modes.setdefault(phase,{})
        c[exp]=c.get(exp,0.)+val
    bound=0.
    for key,poly in modes.items():
        center=err=0.
        for exp,c in poly.items():
            x,y=np.where(np.array(exp)<0,hi,lo),np.where(np.array(exp)<0,lo,hi)
            left=np.prod(x**exp,axis=1)
            right=np.prod(y**exp,axis=1)
            center+=c*(left+right)/2
            err+=(abs(c) if key!=(0,0) else abs(c.real))*(right-left)/2
        bound+=(center.real if key==(0,0) else -abs(center))-err
    return bound


def test(data,box,n):
    lo=np.array(box[::2])
    width=(np.array(box[1::2])-lo)/n
    lo=lo+width*np.indices((n,n)).reshape(2,-1).T
    hi=lo+width
    a=data["launch"]
    results=[]
    for target,rate in enumerate(data["zs"].imag):
        c=lower(tr.TRIPLES,data["rate3"],a,target,lo,hi)
        q=lower(f.FIFTH,data["rate5"],a,target,lo,hi)
        mean=lower(f.FIFTH,data["mean5"],a,target,lo,hi)
        def floor(s):
            b=s**2
            k=np.clip(-.5*c/np.maximum(q,1.e-30),0.,b)
            return np.min(rate+np.minimum(b*(c+b*q),k*(c+k*q)))
        results.append(dict(cubic=c.min(),quintic=q.min(),mean=mean.min(),
                    weak=floor(1/64),moderate=floor(1/16),unit=floor(1.),
                    unrestricted=np.min(rate-.25*np.minimum(c,0.)**2/q) if q.min()>0 else None))
    return dict(box=box,n=n,results=results)


def compute(n):
    data,digest=f.load(n,"return")
    rows=[test(data,[1.,1.,1.,1.],1)]
    for resolution in (40,100):
        rows.append(test(data,[.68,1.04,.55,1.21],resolution))
    print(rows)
    doc=f.fc.record(n,digest,rows,"One-axis fifth-order rate bounds on the charged coordinates")
    doc["checkpoint"]=f.BASE
    return {f"bounds_{n}.json":f.fc.ref.plain(doc)}


if __name__=="__main__":
    f.cli(compute,__doc__)
