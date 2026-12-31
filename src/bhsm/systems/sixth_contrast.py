"""Return of the resolved contrast after accounting for the motion of the parent."""
from collections import defaultdict
from functools import lru_cache
from itertools import combinations_with_replacement

import numpy as np
from scipy import linalg as la
from . import fourth_contrast as cx, triad as tr
from .fourth_optical import _splits as splits
from .gap_metric import require

BASES={j:tuple(combinations_with_replacement(tr.LABELS,j)) for j in (1,2,3)}


def coframe(bg,fields,moving,mean_keys=None):
    """Proper densities in common units. Only V2 and V4 enter a sixth-order square."""
    s3,obs=cx.shapes(bg,fields)
    if not moving:
        return s3,obs
    keys=([p for p in fields if len(p) in (2,4) and sum(np.sign(p))==0]
          if mean_keys is None else mean_keys)
    ratio={p:(bg.w@s3[p])/(bg.w@s3[()]) for p in keys}
    def change(x,power):
        if not power:
            return x
        factor={p:power*t+power*(power-1)/2*sum(ratio[a]*ratio[b]
                for a,b in splits(p) if a in ratio and b in ratio) for p,t in ratio.items()}
        out={():x[()]}
        for p in fields:
            out[p]=x[p]+sum(factor[a]*x[b] for a,b in [(p,()),*splits(p)] if a in factor)
        return out
    measure=change(s3,-1.)
    return measure,dict(charge=change(obs["charge"],1.),em=change(obs["em"],2/3),
                         shear=obs["shear"])


def coefficients(bg,fields,moving=True,degree=6):
    """The sixth spatial mean of a squared excess never contains the unknown sixth shape."""
    require(degree in (4,6),"squared contrast through fourth or sixth order")
    w,obs=coframe(bg,fields,moving)
    out={}
    for name,x in obs.items():
        @lru_cache(None)
        def square(p):
            return sum((x[a]*x[b]).reshape(len(bg.w),-1).sum(axis=1) for a,b in splits(p))
        parts={}
        for order,labels in BASES.items():
            if 2*order>degree:
                continue
            for i,p in enumerate(labels):
                for q in labels[i:]:
                    key=tr.reverse(p)+q
                    value=w[()]*square(key)
                    value+=sum(w[a]*square(b) for a,b in splits(key) if len(b)>1)
                    parts[key]=bg.w@value
        out[name]=parts
    return out


def matrix(parts,zs,order,delta):
    """Exact mean on a reference flight interval, or second minus first mean."""
    labels=BASES[order//2]
    M=np.zeros((len(labels),)*2,complex)
    for i,p in enumerate(labels):
        for j in range(i,len(labels)):
            key=tr.reverse(p)+labels[j]
            omega=-2j*np.pi*tr.frequency(zs,key)
            term=parts[key]*np.expm1(omega)/omega
            if delta:
                term*=np.expm1(omega)
            M[i,j]=term
            M[j,i]=term.conjugate()
            if i==j:
                require(abs(term.imag)<1.e-6*max(1.,abs(term)),"real diagonal")
                M[i,i]=term.real
    return M


def lift(M,k):
    """Multiply the Hermitian form on kth products by sum |a_j|^2."""
    keys=BASES[k+1]
    out=np.zeros((len(keys),)*2,complex)
    for j in tr.LABELS:
        slots=[keys.index(tuple(sorted((j,)+p))) for p in BASES[k]]
        out[np.ix_(slots,slots)]+=M
    return out


def products(a,degree):
    return np.array([np.prod(a[np.array(p)-1]) for p in BASES[degree]])


def bounds(M,a,degree):
    """Combine identical angular differences before bounding phases."""
    v=products(a,degree)
    series=defaultdict(complex)
    for i,p in enumerate(BASES[degree]):
        for j,q in enumerate(BASES[degree]):
            powers=tuple(q.count(k)-p.count(k) for k in tr.LABELS)
            series[powers]+=abs(v[i])*M[i,j]*abs(v[j])
    center=series.pop((0,0,0)).real
    width=sum(map(abs,series.values()))
    return np.array([center-width,center+width])


def assess(parts,zs,launch):
    report={}
    arrays={}
    for label,c in parts.items():
        section={}
        for tag in ("average","change"):
            matrices=[matrix(c,zs,n,tag=="change") for n in (2,4,6)]
            for k,M in enumerate(matrices,1):
                arrays[f"{label}_{tag}_{2*k}"]=M
            a,b,d=matrices
            A,B=lift(lift(a,1),2),lift(b,2)
            require(la.eigvalsh(A)[0]>0.,"positive quadratic lift")
            quartic=la.eigvalsh(B,A)*la.norm(launch)**2
            sextic=la.eigvalsh(d,A)*la.norm(launch)**4
            # Sufficient for positivity for all amplitude directions.
            radius=positive_interval(1.,quartic[0],sextic[0])
            limits=np.stack([bounds(M,launch,k) for k,M in enumerate(matrices,1)])
            phase_radius=positive_interval(*limits[:,0])
            runs=[]
            for fraction,phase in ((1/64,[0.,0.,0.]),(1/16,[.4,-.7,1.])):
                snapshots=[]
                for turn in range(3):
                    x=launch*fraction*np.exp(1j*np.array(phase)-2j*np.pi*turn*zs)
                    coeff=[np.vdot(u,M@u).real for u,M in zip(
                           [products(x,k) for k in (1,2,3)],matrices)]
                    snapshots.append(dict(turn=turn,terms=coeff,total=sum(coeff)))
                runs.append(dict(fraction=fraction,phase=phase,snapshots=snapshots))
            section[tag]=dict(quartic_range=quartic[[0,-1]],sextic_range=sextic[[0,-1]],
                   all_directions=radius,fixed_ratios=phase_radius,phase_bounds=limits,runs=runs)
        report[label]=section
    return arrays,report


def positive_interval(a,b,c):
    """Radius in amplitude from zero to the first possible sign change."""
    if a<=0.:
        return 0.
    if c>=0. and (b>=0. or b*b<4*a*c):
        return None
    return np.sqrt(2*a/(np.sqrt(b*b-4*a*c)-b))
