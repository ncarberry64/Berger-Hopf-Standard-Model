"""Batch fifth-order optical products on a common retarded trajectory."""
from types import SimpleNamespace as NS
import numpy as np
from . import sixth_optical as so, triad as tr


def restricted(index):
    """Only fundamental times linear response to the fourth-order spatial mean."""
    lower=[p for p in index.lower if (len(p)==1 and p[0]>0) or (len(p)==4 and index.space[p]==(0,0))]
    nodes=lower+list(index.out)
    allowed=set(lower)
    pairs={p:tuple((a,b) for a,b in index.pairs[p] if a in allowed and b in allowed) for p in nodes}
    return NS(lower=lower,nodes=nodes,degree=5,space=index.space,out=index.out,pairs=pairs)


def propagate(s,g,index,allocate,*,include_top=False):
    """Share lower derivatives across every output. Project symmetric stress only once."""
    groups=so.bases(s,index)
    def tile(j):
        z,_,v=g.orbit(g.times[j])
        v=v.reshape(-1,3)
        H,fields=so.geometry(index,so.motion(s.r,groups,z,v),v,include_top=include_top)
        return z,v,H,fields
    def cache(name):
        data={}
        for group,width in ((index.lower,4),(index.out,1)):
            shape=(len(group),width,g.steps,*g.x.shape)
            data.update(zip(group,allocate(name+str(width),shape)))
        return data
    H=cache("H")
    for j in range(g.steps):
        for p,h in tile(j)[2].items():
            H[p][0,j]=h.reshape(g.x.shape)
        if j%20==0:
            print("Hamiltonian",j,g.steps,flush=True)
    I=cache("I")
    so.transport(g,s.r.zs,index,H,I)
    return I,tile


def solve(s,g,index,allocate):
    I,tile=propagate(s,g,index,allocate)
    d=g.response.d
    out=np.zeros((len(d.g),len(index.out)),complex)
    wt=g.weights.ravel()/g.steps
    error=np.zeros(len(index.out))
    peak=np.zeros_like(error)
    for j in range(g.steps):
        z,v,_,fields=tile(j)
        bright={p:x[0,j].reshape(-1) for p,x in I.items()}
        e,stress,_,err=zip(*so.stress(index,v,fields,bright,g.i0.ravel()))
        f,t,b=tr.kin.basis(g.response,z)
        tensor=np.concatenate((np.diagonal(t,axis1=-2,axis2=-1),
                               t[:,:,[0,0,1],[1,2,2]]),axis=-1)
        sky=np.column_stack(e)
        rays=np.column_stack([bright[p] for p in index.out])
        out[d.r:d.r+d.m]+=f.conj().T@(wt[:,None]*sky)
        out[d.q]+=np.einsum("nki,nij,n->kj",tensor.conj(),np.stack(stress,axis=-1),wt,optimize=True)
        out[d.r+d.m:]-=np.einsum("nki,ni->nk",b,v).conj().T@(wt[:,None]*rays)
        error=np.maximum(error,err)
        peak=np.maximum(peak,np.max(abs(sky),axis=0))
        if j%20==0:
            print("Forces",j,g.steps,flush=True)
    return (out*d.scale[:,None]).T,error/np.maximum(peak,1.e-30)
