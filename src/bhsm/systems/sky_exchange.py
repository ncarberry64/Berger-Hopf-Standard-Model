"""Stress flux and angular torque of the collisionless distribution on moving caps."""
from math import factorial
import numpy as np
from numpy.polynomial import legendre as leg
from . import passing_regions as pr
from .gap_metric import require

tc,pt,sp,tr=pr.tc,pr.pt,pr.sp,pr.tr
KEYS=pr.KEYS
FIELDS=("J_phi","J_psi","F_phi","F_psi","T_phi","lapse","shift","strain",
        "optical_energy","energy_flux","power")


def shifts(s,groups,z):
    """Radial shift in the unperturbed unit frame. No division by the ray velocity."""
    lat=(abs(z)**2).ravel()
    phase=(z/abs(z)).ravel()
    out={}
    for m,basis,keys,(_,_,b) in groups:
        if m==1:
            B=tr.kin.basis(s.r.response,z)[2][...,0]
        else:
            B=basis.evaluate(lat)[1][...,0]*phase[:,None]**m
        out.update(zip(keys,(B@b).T))
    return sp.complete(out)


def products(index,v,H,geom,I,radial,zs):
    """Radial flux per unit canonical moment and torque split by differentiated field."""
    L,h,Q,Y=geom
    a0=()
    F={a0:I[a0]}
    R={a0:v[:,0]}
    U={a0:I[a0]*v[:,0]}
    for p in index.nodes:
        F[p]=I[p]+I[a0]*(h[p]-L[p])+sum(I[a]*h[b]-F[a]*L[b] for a,b in index.pairs[p])
        R[p]=sum((-1)**j*x[:,0]/factorial(j) for j,x in enumerate(Y[p]) if x is not None)
        U[p]=F[p]*R[a0]+F[a0]*R[p]-I[a0]*radial[p]+sum(
            F[a]*R[b]-I[a]*radial[b] for a,b in index.pairs[p])
    D={}
    for p in index.lower:
        m=-1j*index.space[p][0]
        hp=h[p]+sum(h[a]*L[b] for a,b in index.pairs[p])
        lapse=m*h[p]+sum((-1j*index.space[a][0])*h[a]*L[b] for a,b in index.pairs[p])
        shear=m*L[p]+sum((-1j*index.space[b][0])*h[a]*L[b] for a,b in index.pairs[p])
        D[p]=np.column_stack((m*H[p],lapse,m*(H[p]-hp-L[p]),shear))
    w={p:-1j*tr.frequency(zs,p) for p in index.nodes}
    for p in tc.KEYS:
        torque=np.zeros((len(v),4),complex)
        E=I[p]+I[a0]*H[p]
        flux=U[p]+U[a0]*H[p]
        work=w[p]*I[a0]*H[p]
        for a,b in index.pairs[p]:
            if index.space[b][0]:
                torque+=I[a][:,None]*D[b]
            E+=I[a]*H[b]
            flux+=U[a]*H[b]
            work+=w[b]*I[a]*H[b]
        yield p,U[p],torque,E,flux,work


def integrate(s,g,allocate,count=88):
    """Project before slicing. Include the full linear response on the top fields."""
    idx=pt.so.algebra(tc.fm.QUARTETS)
    groups=pt.so.bases(s,idx)
    sky,tile=pt.propagate(s,g,idx,allocate,include_top=True)
    wt=g.weights.ravel()/g.steps
    X=np.column_stack((g.x.ravel(),g.y.ravel()))
    out=np.zeros((count,len(KEYS),len(FIELDS)),complex)
    for j in range(g.steps):
        z,v,H,geom=tile(j)
        radial=shifts(s,groups,z)
        y=abs(z.ravel())**2
        P=leg.legvander(2*y-1,count-1)
        I={p:w[0,j].ravel() for p,w in sky.items()}
        I[()]=g.i0.ravel()
        A=np.zeros((len(y),*out.shape[1:]),complex)
        A[:,:,0:2]=np.column_stack([I[p] for p in KEYS])[:,:,None]*X[:,None,:]
        d=2*np.sqrt(y*(1-y))
        A[:,0,2:4]=X*(I[()]*d*v[:,0])[:,None]
        A[:,0,8]=I[()]
        A[:,0,9]=I[()]*d*v[:,0]
        for i,(p,u,t,e,f,w) in enumerate(products(idx,v,H,geom,I,radial,s.r.zs),1):
            require(p==KEYS[i],"column order")
            A[:,i,2:4]=(d*u)[:,None]*X
            A[:,i,4:8]=t
            A[:,i,8],A[:,i,9],A[:,i,10]=e,d*f,w
        out+=((P.T*wt)@A.reshape(len(y),-1)).reshape(out.shape)
        if j%20==0:
            print("Angular stress",j,g.steps,flush=True)
    out*=(2*np.arange(count)+1)[:,None,None]
    return out
