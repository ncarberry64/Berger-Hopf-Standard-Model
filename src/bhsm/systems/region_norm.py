"""Strict growth of a mode norm in the stored autonomous quintic system."""
from fractions import Fraction as F
from collections import defaultdict
from math import prod
import numpy as np
from . import sixth_direction as sd
from .gap_metric import require


def forms(data,normalized,rate=F(1,10000),variation=F(1,100)):
    """Use exact rational values of each stored binary float, including the launch."""
    a=tuple(F(float(x)) for x in data["launch"])
    w=[1 if normalized else r*r for r in a]
    result=[]
    diag={}
    for j,z in enumerate(data["zs"]):
        powers=tuple(2*int(t==j) for t in range(3))
        diag[powers]=w[j]*((1-variation)*F(float(z.imag))-rate)
    result.append(diag)
    for tag,k in (("triples",3),("fifth",5)):
        totals=defaultdict(lambda:[F(0),F(0),F(0)])
        for p,row in zip(data[tag],data["rate"+str(k)],strict=True):
            for i,v in enumerate(row):
                ids=[int(t) for t in p]+[-i-1]
                powers=tuple(ids.count(j)+ids.count(-j) for j in (1,2,3))
                phase=tuple(ids.count(j)-ids.count(-j) for j in (1,2,3))
                require(sum(phase)==0,"spatial phase covariance")
                mult=w[i]*prod(a[abs(t)-1] for t in p)/a[i]
                re,im=mult*F(float(v.real)),mult*F(float(v.imag))
                if phase<(0,0,0):
                    phase=tuple(-t for t in phase)
                    im=-im
                if phase==(0,0,0):
                    im=F(0)
                r=totals[powers,phase]
                r[0]+=re
                r[1]+=im
                r[2]+=variation*(abs(re)+abs(im))
        lower=defaultdict(F)
        for (powers,phase),(x,y,err) in totals.items():
            lower[powers]+=(x if phase==(0,0,0) else -abs(x)-abs(y))-err
        result.append(dict(lower))
    return result


def flow(data,b):
    """Independent evaluation in the original three complex coordinates."""
    signed=np.r_[0j,b,b[::-1].conj()]
    rhs=-1j*data["zs"]*b
    for tag,deg in (("triples",3),("fifth",5)):
        rhs+=np.prod(signed[data[tag]],axis=1)@data["rate"+str(deg)]
    return rhs


def radial(data,b):
    return (b.conj()*flow(data,b)).real


def evaluate(data):
    from scipy.optimize import brentq
    tests={}
    for normalized,cap in ((True,F(1,10)),(False,F(1,5))):
        low=forms(data,normalized)
        tests["normalized" if normalized else "original"]=dict(
            cap=str(cap),faces=[sd.cover(low,i,cap) for i in range(3)])
    # A zero radial derivative at an isolated-mode starting vector can
    # immediately drive the other coordinates.
    a=data["launch"]
    def trial(x):
        p=a*np.array([0.,x,0.])
        rhs=flow(data,p)
        return dict(strength=x,rate=rhs[1].real/p[1].real,
                    transverse=abs(rhs[[0,2]])/a[[0,2]])
    root=brentq(lambda x:trial(x)["rate"],.2,.5,xtol=1.e-14)
    cases=[trial(x) for x in (.2,root,.5)]
    require(cases[0]["rate"]>0>cases[-1]["rate"] and min(cases[1]["transverse"])>0,
            "radial zero is not a stationary single-mode solution")
    return dict(tests=tests,isolated_minus_three=cases)
