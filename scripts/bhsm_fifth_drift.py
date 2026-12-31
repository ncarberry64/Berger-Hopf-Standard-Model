"""Phase-resolved weak comparison. No phase averaging or synchronizing resets."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import numpy as np
from scipy.integrate import solve_ivp
from scripts import bhsm_fifth_third as f
from bhsm.systems import triad as tr


def integrate(coeff,s,phase,degree,step):
    def products(a):
        signed=np.r_[0j,a,a[::-1].conj()]
        return (np.prod(signed[coeff["triples"]],axis=1),np.prod(signed[coeff["fifth"]],axis=1))
    z=coeff["zs"]
    a=s*coeff["launch"]*np.exp(1j*np.array(phase))
    cubic,fifth=products(a)
    start=a+cubic@coeff["projection3"]+fifth@coeff["projection5"]
    def field(t,b):
        u,v=products(b)
        return -1j*z*b+(u@coeff["rate3"] if degree>=3 else 0)+(v@coeff["rate5"] if degree>=5 else 0)
    times=np.linspace(0,6*np.pi,3*128+1)
    sol=solve_ivp(field,(0,times[-1]),start,t_eval=times,rtol=1.e-12,atol=1.e-16,
                  max_step=step,method="DOP853")
    f.require(sol.success,"regular weak trajectory")
    b=sol.y.T
    scaled=abs(b)/coeff["launch"]
    ratios=scaled[:,1:]/scaled[:,:1]
    return b,dict(initial=abs(start),gain=abs(b[128::128]/start)-1,
          slip=np.angle((b[128::128]/start)*np.exp(1j*times[128::128,None]*tr.CENTERS)),
          ratios_min=ratios.min(axis=0),ratios_max=ratios.max(axis=0))


def compute(n):
    coeff,digest=f.load(n,"return")
    rows=[]
    pack={}
    for j,(s,phi) in enumerate(((1/64,[0.,0.,0.]),(1/16,[.4,-.7,1.]))):
        info=dict(fraction=s,phase=phi)
        for degree in (1,3,5):
            a,_=integrate(coeff,s,phi,degree,np.pi/32)
            b,result=integrate(coeff,s,phi,degree,np.pi/64)
            result["repeat"]=np.max(abs(a-b)/abs(b))
            info[str(degree)]=result
            pack[f"b_{j}_{degree}"]=b
        rows.append(info)
        print(j,info["5"])
    return f.output(n,"drift",digest,pack,rows)


if __name__=="__main__":
    f.cli(compute,__doc__)
