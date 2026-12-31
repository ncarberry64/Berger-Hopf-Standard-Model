"""Separate common dilation from local shape on a single moving optical surface."""
from types import SimpleNamespace as NS
import numpy as np
from scipy.interpolate import CubicSpline
from scipy.optimize import brentq
from . import shape_return as sr
from .gap_metric import require


def growth(steps,rate=np.sqrt(2.)):
    """SDIRK amplification of a free uniform eigenvector per optical circuit."""
    k=1-1/np.sqrt(2)
    z=rate*2*np.pi/steps
    return ((1+(1-2*k)*z)/(1-k*z)**2)**steps


def mean(x,w):
    return np.mean(x,axis=0)@w


def split(bg,g):
    """Volume ratio, canonical momentum and normal expansion on this slice.

    The shape uses rho=s/a. Its proper measure is dV/a^3. The field and its
    rate change together, so K_hat=a(K-(d log a/dt)/N times the identity).
    """
    w=bg.w
    s0=bg.S
    u=g['s']
    s=s0+u
    N=s*(1+g['f'])
    require(np.min(N)>0 and np.min(s)>0,"positive lapse and scale")
    vol0=w@s0**3
    # Separate the small difference before adding to the order-one volume.
    dV=mean(u*(3*s0*s+u*u),w)
    vol=vol0+dV
    da=np.expm1(np.log1p(dV/vol0)/3)
    a=1+da
    speed=g['st']-(g['b']*g['ds']).sum(axis=-1)
    div=np.trace(g['db'],axis1=-2,axis2=-1)
    theta=(3*speed/s-div)/N
    def avg(x):
        return mean(s**3*x,w)/vol
    lapse=avg(N)
    h=mean(s**2*g['st'],w)/vol
    expansion=avg(theta)/3
    scatter=avg((theta-3*expansion)*(N-lapse))/3
    p=-6*vol*expansion/bg.gamma
    shape=dict(g,s=(u-da*s0)/a,st=(g['st']-h*s)/a,ds=g['ds']/a)
    return shape,NS(a=a,da=da,vol=vol,dV=dV,lapse=lapse,H=h,expansion=expansion,
                    covariance=scatter,identity=h-lapse*expansion-scatter,
                    P=p,Pa=p/a,N=N,theta=theta)


class Profiles(sr.Compare):
    """Apply exactly the earlier local comparison in two different frames."""
    def prepare_pair(self,state):
        g,psi=super()._reconstruct(state)
        shape,metrics=split(self.bg,g)
        moving=self.prepare((shape,psi))
        fixed=self.prepare((g,psi))
        return moving,fixed,metrics

    def _reconstruct(self,state):
        if isinstance(state,tuple):
            return state
        return super()._reconstruct(state)


def compare(test,start,current):
    record=test.measure(start,current)
    out=dict(angle=record["rotation"])
    for name in ("norms","residuals","lower"):
        out[name]={k:v/float(sr._norm(start.signals[k]) if k!="em" else np.hypot(
                      sr._norm(start.signals["electric"]),sr._norm(start.signals["magnetic"])))
                   for k,v in record[name].items()}
    return out


def section_times(times,lapses,marks):
    """Match a shared foliation by elapsed volume-mean normal time."""
    integral=CubicSpline(times,lapses).antiderivative()
    def elapsed(t):
        return integral(t)-integral(times[0])
    return np.array([brentq(lambda t:elapsed(t)-m,times[0],times[-1]) for m in marks])


def interpolate(times,t,read,width=6):
    """Local polynomial through complete simultaneous slices, no phase fitting."""
    require(times[0]<=t<=times[-1],"time inside replay")
    i=np.searchsorted(times,t)
    if times[i]==t:
        return read(i)
    first=np.clip(i-width//2,0,len(times)-width)
    ids=np.arange(first,first+width)
    tx=times[ids]
    coeff=[]
    for r,x in enumerate(tx):
        others=np.delete(tx,r)
        coeff.append(np.prod((t-others)/(x-others)))
    slices=[read(j) for j in ids]
    def combine(fn):
        return sum(w*fn(s) for w,s in zip(coeff,slices))
    fields={m:tuple(combine(lambda s:s.x[m][k]) for k in range(3)) for m in range(4)}
    return NS(t=t,x=fields,log=combine(lambda s:s.log))
