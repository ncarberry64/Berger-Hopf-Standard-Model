"""Compare integrated shape contrasts over equal intervals of mean normal time."""
import numpy as np
from . import sixth_contrast as sc, triad as tr
from .fourth_optical import _splits as splits


def lapse(bg,fields):
    """Expand <(1+h)s^4>/<s^3> to fourth order, using all signed shapes."""
    subset={p:f for p,f in fields.items() if len(p)<=4}
    _,cube=sc.cx.scalars(bg,subset)
    scale={():bg.S,**{p:f.u for p,f in subset.items()}}
    vol={p:bg.w@v for p,v in cube.items() if sum(np.sign(p))==0}
    fourth={():bg.S**4}
    for p in subset:
        fourth[p]=sum(scale[a]*cube[b] for a,b in [(p,()),((),p),*splits(p)])
    rate={():bg.w@fourth[()]/vol[()]}
    for p in sorted(vol,key=len):
        if p:
            top=fourth[p]+sum(fields[a].h*fourth[b] for a,b in [(p,()),*splits(p)])
            rate[p]=(bg.w@top-sum(vol[a]*rate[b] for a,b in [(p,()),*splits(p)]
                                if a in vol))/vol[()]
    return rate


def complete(parts):
    return {**{tr.reverse(p):v.conjugate() for p,v in parts.items()},**parts}


def primitive(parts,zs,rate,tau):
    """Integrate N C dt with its upper limit at a fixed normal age tau.

    Write B_j for the integral of N_j up to t=tau/N0. Through degree
    six the moving endpoint contributes -C2 B2 - C4 B2 - C2 B4
    + C2' B2^2/(2 N0). The N2(t) C2(t) terms cancel.
    """
    c=complete(parts)
    n=rate[()]
    t=tau/n
    z={p:-1j*tr.frequency(zs,p) for p in c}
    integral={p:np.expm1(w*t)/w for p,w in z.items()}
    B={p:u*integral[p] for p,u in rate.items() if p}
    end={p:c[p]*np.exp(z[p]*t) for p in c}
    result={}
    for p,v in parts.items():
        total=v*n*integral[p]
        for a,b in splits(p):
            if a not in B:
                continue
            total+=rate[a]*c[b]*integral[p]-B[a]*end[b]
            if len(p)==6 and len(a)==2:
                total+=sum(B[a]*B[g]*z[h]*end[h]/(2*n) for g,h in splits(b) if g in B)
        result[p]=total
    return result


def matrices(parts,zs,rate):
    T=2*np.pi
    first=primitive(parts,zs,rate,T)
    both=primitive(parts,zs,rate,2*T)
    out={}
    for tag in ("average","change"):
        for k,basis in sc.BASES.items():
            if 2*k>max(map(len,parts)):
                continue
            M=np.zeros((len(basis),len(basis)),complex)
            for i,p in enumerate(basis):
                for j in range(i,len(basis)):
                    key=tr.reverse(p)+basis[j]
                    val=(first[key] if tag=="average" else both[key]-2*first[key])/T
                    M[i,j]=val.real if i==j else val
                    M[j,i]=M[i,j].conjugate()
            out[tag+"_"+str(2*k)]=M
    return out
