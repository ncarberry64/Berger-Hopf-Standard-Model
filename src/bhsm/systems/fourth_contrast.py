"""Changes in local contrast on the same moving proper-volume slice."""
from math import factorial

import numpy as np
from scipy import linalg as la
from . import fourth_mean as fm, triad as tr, deformation_marker as marker
from .gap_metric import require


def scalars(bg,fields):
    """Power series for s² and s³ through cubic order."""
    x={p:f.u for p,f in fields.items()}
    s2={():bg.S**2}
    s3={():bg.S**3}
    for p in sorted(fields,key=len):
        s2[p]=2*bg.S*x[p]+sum(x[a]*x[b] for a,b in fm.splits(p))
        s3[p]=bg.S*s2[p]+bg.S**2*x[p]+sum(s2[a]*x[b] for a,b in fm.splits(p))
    return s2,s3


def volume(bg,fields,p,u):
    """Fractional integrated volume coefficient, including the true mean."""
    s=bg.S
    u2=sum(fields[a].u*fields[b].u for a,b in fm.splits(p))
    u3=sum(fields[a].u*fields[q].u*fields[v].u
           for a,b in fm.splits(p) for q,v in fm.splits(b))
    return (bg.w@(3*s*s*u+3*s*u2+u3))/(bg.w@s**3)


def shapes(bg,fields):
    s2,s3=scalars(bg,fields)
    rho={():marker._charge(bg,bg)/s3[()]}
    # D and B are canonical flux densities. Convert them to orthonormal
    # components in the symmetric coframe exp(Q/2) before taking differences.
    flux=lambda f:np.stack([f.D,f.B],axis=-1)
    em={():flux(bg)/s2[()][:,None,None]}
    powers={():[flux(bg)]}
    for p in sorted(fields,key=len):
        f=fields[p]
        value=marker._charge(f,bg)+marker._charge(bg,f)-s3[p]*rho[()]
        value+=sum(marker._charge(fields[a],fields[b])-s3[a]*rho[b] for a,b in fm.splits(p))
        rho[p]=value/s3[()]
        v=powers[p]=[flux(f)]
        for k in range(1,len(p)+1):
            v.append(sum(fields[a].q@powers[b][k-1] for a,b in [(p,()),*fm.splits(p)]
                         if len(b)>=k-1))
        x=sum(t/(2**k*factorial(k)) for k,t in enumerate(v))
        x-=sum(s2[a][:,None,None]*em[b] for a,b in [(p,()),*fm.splits(p)])
        em[p]=x/s2[()][:,None,None]
    return s3,dict(charge=rho,shear={p:f.q for p,f in fields.items()},em=em)


def integrals(bg,fields):
    s3,obs=shapes(bg,fields)
    keys=(*tr.BEATS,*fm.QUARTETS)
    out={}
    for name,x in obs.items():
        def square(p):
            return sum((x[a]*x[b]).reshape(len(bg.w),-1).sum(axis=1)
                       for a,b in fm.splits(p))
        out[name]={}
        for p in keys:
            val=s3[()]*square(p)
            val+=sum(s3[a]*square(b) for a,b in fm.splits(p) if len(b)>=2)
            out[name][p]=bg.w@val
    return out


def matrix(parts,zs,order,turn):
    """Average on one optical circuit, or the change to the next circuit."""
    labels=((1,),(2,),(3,)) if order==2 else fm.SUMS
    x=np.zeros((len(labels),len(labels)),complex)
    for i,neg in enumerate(labels):
        for j in range(i,len(labels)):
            p=tr.reverse(neg)+labels[j]
            omega=-2j*np.pi*tr.frequency(zs,p)
            value=parts[p]*(np.expm1(omega)/omega)
            if turn:
                value*=np.expm1(omega)
            if i==j:
                require(abs(value.imag)<1.e-7*max(1.,abs(value)),"self partner")
                x[i,i]=value.real
            else:
                x[i,j],x[j,i]=value,value.conjugate()
    return x


def lifted(M):
    """U^* lift(M) U = (a^* M a) ||a||² for U_ij=a_i a_j."""
    lift=np.zeros((6,6),complex)
    for k in tr.LABELS:
        indices=[fm.SUMS.index(tuple(sorted((k,j)))) for j in tr.LABELS]
        lift[np.ix_(indices,indices)]+=M
    return lift


def assess(parts,zs,launch):
    output={}
    for name,coeff in parts.items():
        record={}
        for title,delta in (("average",False),("difference",True)):
            g=matrix(coeff,zs,2,delta)
            j=matrix(coeff,zs,4,delta)
            require(la.eigvalsh(g)[0]>0,"quadratic contrast")
            eig=la.eigvalsh(j,lifted(g))
            rr=1/np.sqrt(-eig[0]) if eig[0]<0 else None
            a=launch
            u=np.array([a[i-1]*a[k-1] for i,k in fm.SUMS])
            v,w=np.vdot(a,g@a).real,np.vdot(u,j@u).real
            record[title]=dict(quadratic=tr.timing_series.pair(g),
                quartic=tr.timing_series.pair(j),min_quadratic=la.eigvalsh(g)[0],
                range=[eig[0],eig[-1]],radius=rr,
                relative_radius=None if rr is None else rr/la.norm(launch),
                reference=[v,w],root=np.sqrt(-v/w) if w<0 else None)
        output[name]=record
    return output
