"""Multivariate retarded transport for the complete spatial mean.

Only scalar Hamiltonian and brightness jets cross flight tiles on disk.
"""
from math import factorial
from types import SimpleNamespace as NS
import numpy as np

from . import triad as tr, fourth_optical as fo
from .gap_metric import require


def algebra(keys,*,axis=0):
    degree=len(keys[0])
    require(all(len(p)==degree and sum(np.sign(p))==axis for p in keys),"same degree and axis")
    lower=sorted({a for key in keys for a,_ in fo._splits(key)},key=lambda p:(len(p),p))
    nodes=lower+list(keys)
    parts={p:tuple(fo._splits(p)) for p in nodes}
    return NS(out=keys,nodes=nodes,lower=lower,pairs=parts,degree=degree,
              space={p:(int(sum(np.sign(p))),0) for p in nodes})


def columns(s):
    """Use raw primary fields, including all 60 untransformed fifth returns."""
    r=s.r
    d=r.response.d
    out={m:{} for m in range(4)}
    for j,x in enumerate(r.columns*d.scale,1):
        out[1][(j,)]=(x[d.r:d.r+d.m],x[d.q],x[d.r+d.m:])
    def keep(p,w,ix):
        out[sum(np.sign(p))][p]=(w[ix.h],w[ix.q],w[ix.b])
    for p in tr.PAIRS+tr.BEATS:
        keep(p,s.sol[p].wave,s.sol[p].test.ix)
    for i,p in enumerate(tr.TRIPLES):
        keep(p,s.c[f"wave_{i}"],r.first.ix)
    for block in (s.triples,s.mean,s.double,getattr(s,'fifth',{})):
        for p,case in block.items():
            keep(p,case.wave,case.test.ix)
    return out


def bases(s,index):
    result=[]
    for m,group in columns(s).items():
        keys=[p for p in group if p in index.pairs or tr.reverse(p) in index.pairs]
        if not keys:
            continue
        basis=None if m==1 else tr.db.basis((m,0),s.r.orders[0])
        coeffs=tuple(np.column_stack(x) for x in zip(*(group[p] for p in keys)))
        result.append((m,basis,keys,coeffs))
    return result


def motion(r,groups,z,v):
    pos=(abs(z)**2).ravel()
    carrier=(z/abs(z)).ravel()[:,None]
    W={}
    for m,basis,keys,(h,q,b) in groups:
        if m==1:
            H,Q,B=tr.kin.basis(r.response,z)
        else:
            H,B,Q=basis.evaluate(pos)
            phase=carrier**m
            H,B,Q=H*phase,B*phase[...,None],Q*phase[...,None,None]
        lapse=(H@h).T.copy()
        shift=(np.einsum("nki,ni->nk",B,v)@b).T.copy()
        strain=np.einsum("nkij,ka->anij",Q,q,optimize=True).copy(order="C")
        W.update(zip(keys,zip(lapse,strain,shift)))
    return W


def geometry(index,waves,v,*,include_top=False):
    """Build powers Y_j = Q^j v once per submultiset."""
    Y={():[v]}
    L,H,Q,h={},{},{},{}
    for p in index.nodes:
        if len(p)<index.degree or include_top:
            if p in waves:
                h[p],Q[p],b=waves[p]
            else:
                h[p],Q[p],b=(x.conj() for x in waves[tr.reverse(p)])
        else:
            h[p]=b=0.
        y=Y[p]=[None]*(len(p)+1)
        if p in Q:
            y[1]=tr.kin.mv(Q[p],v)
        for a,c in index.pairs[p]:
            for j,x in enumerate(Y[c][1:],2):
                if x is None:
                    continue
                t=tr.kin.mv(Q[a],x)
                if y[j] is None:
                    y[j]=t
                else:
                    y[j]+=t
        norm=sum(((-1)**i/factorial(i))*tr.kin.dot(v,x)
                 for i,x in enumerate(y) if x is not None)
        L[p]=.5*(norm-sum(L[a]*L[c] for a,c in index.pairs[p]))
        H[p]=L[p]+sum(h[a]*L[c] for a,c in index.pairs[p])+h[p]-b
    return H,(L,h,Q,Y)


def stress(index,v,fields,I,i0):
    """Full linear test insertion, including degree seven in exp(-Q).

    Z_j = F c_(j+1) v + Q Z_(j+1), F=I(1+h)/L. Insert the test
    between Z_j and Y_j. The exact trace is -I(1+h)L/2.
    """
    L,h,Q,Y=fields
    zero=()
    d=index.degree
    c=[(-1)**(j+1)/factorial(j+1) for j in range(d+1)]
    Z={zero:[x*i0[:,None]*v for x in c]}
    F={zero:i0}
    inv={zero:i0**.75}
    lapse={}
    for p in index.nodes:
        pairs=index.pairs[p]
        n=len(p)
        lapse[p]=I[p]+i0*L[p]+sum(I[a]*L[b] for a,b in pairs)
        F[p]=I[p]+i0*(h[p]-L[p])+sum(h[a]*I[b]-F[a]*L[b] for a,b in pairs)
        inv[p]=(.75*n*I[p]*inv[zero]+sum((.75*len(a)-len(b))*I[a]*inv[b]
                                        for a,b in pairs))/(n*i0)
        Z[p]=[x*F[p][:,None]*v for x in c[:d+1-n]]
        for a,b in (*pairs,(p,zero)):
            if a in Q:
                for j,u in enumerate(Z[p]):
                    u+=tr.kin.mv(Q[a],Z[b][j+1])
    for p in index.out:
        tensor=np.zeros((len(v),3,3),complex)
        for a,b in ((zero,p),(p,zero),*index.pairs[p]):
            for u,y in zip(Z[a],Y[b],strict=True):
                if y is not None:
                    tensor+=tr.kin.outer(u,y)
        tensor*=.5
        trace=-.5*(lapse[p]+sum(h[a]*lapse[b] for a,b in index.pairs[p]))
        diag=np.diagonal(tensor,axis1=1,axis2=2)
        cross=tensor[:,[0,0,1],[1,2,2]]+tensor[:,[1,2,2],[0,0,1]]
        yield lapse[p],np.column_stack((diag,cross)),inv[p],np.max(abs(trace-diag.sum(axis=1)))


def transport(grid,zs,index,H,I):
    """Every ordered split appears once, including the cubic with cubic terms."""
    g=index.space
    for k,p in enumerate(index.nodes):
        freq=tr.frequency(zs,p)
        require(freq.imag>0,"retarded branch")
        hp=grid.jet(H[p][0],g[p])
        source=grid.direct(hp,g[p])
        for a,b in index.pairs[p]:
            # Keep the bilinear temporary arrays small on the dense flight grid.
            if grid.steps<100:
                source+=grid.advect(I[a],g[a],H[b],g[b])
            else:
                for start in range(0,grid.steps,2):
                    block=slice(start,start+2)
                    source[block]+=grid.advect(I[a][:,block],g[a],H[b][:,block],g[b])
        w=grid.invert(source,g[p],freq)
        if len(p)<index.degree:
            H[p][1:]=hp[1:]
            I[p][:]=grid.jet(w,g[p])
        else:
            I[p][0]=w
        if k%50==0:
            print("Transport",k,len(index.nodes),flush=True)


def _planes(task,steps):
    """Each result is reduced in flight order. Keep at most two full working tiles."""
    if steps<100:
        yield from map(task,range(steps))
    else:
        from concurrent.futures import ThreadPoolExecutor
        with ThreadPoolExecutor(max_workers=2) as pool:
            yield from pool.map(task,range(steps))


def project(grid,basis,index,I,shapes):
    """Project the complete, unreduced flight grid onto all mean tests."""
    ns,nb=basis.count,len(basis.omega)
    n=len(index.out)
    d=ns+nb+len(basis.kappa)
    load=np.zeros((d,n),complex)
    inv=np.zeros(n,complex)
    peak,trace=np.zeros(n),np.zeros(n)
    wt=grid.weights.ravel()/grid.steps
    def one(j):
        tau=grid.times[j]
        v,field=shapes(j)
        bright={p:x[0,j].reshape(-1) for p,x in I.items()}
        rows=list(stress(index,v,field,bright,grid.i0.ravel()))
        f,_,tests=tr.optics._columns(grid,basis,tau)
        e,tensor,inventory,err=zip(*rows)
        t=np.stack(tensor,axis=-1)
        charge=np.column_stack(e)
        rays=np.column_stack([bright[p] for p in index.out])
        partial=np.empty_like(load)
        partial[:ns]=f[:,:ns].conj().T@(wt[:,None]*charge)
        partial[ns:ns+nb]=f[:,ns:ns+nb].conj().T@(wt[:,None]*rays)
        partial[ns+nb:]=np.einsum("nki,nim,n->km",tests.conj(),t,wt,optimize=True)
        return partial,wt@np.column_stack(inventory),np.max(abs(charge),axis=0),err
    for j,(partial,delta,magnitude,err) in enumerate(_planes(one,grid.steps)):
        load+=partial
        inv+=delta
        peak=np.maximum(peak,magnitude)
        trace=np.maximum(trace,err)
        if j%10==0:
            print("Projection",j,grid.steps,flush=True)
    return load.T,inv/np.sum(grid.weights*grid.i0**.75),trace/np.maximum(peak,1.e-40)


def compute(s,grid,keys,allocate):
    index=algebra(keys)
    groups=bases(s,index)
    def tile(j):
        z,_,v=grid.orbit(grid.times[j])
        v=v.reshape(-1,3)
        H,fields=geometry(index,motion(s.r,groups,z,v),v)
        return v,H,fields
    def shapes(j):
        v,_,fields=tile(j)
        return v,fields
    def cache(name):
        data={}
        for group,width in ((index.lower,4),(index.out,1)):
            shape=(len(group),width,grid.steps,*grid.x.shape)
            data.update(zip(group,allocate(name+str(width),shape)))
        return data
    H=cache("H")
    def prepare(j):
        tileH=tile(j)[1]
        for p,h in tileH.items():
            H[p][0,j]=h.reshape(grid.x.shape)
        return j
    for j in _planes(prepare,grid.steps):
        if j%10==0:
            print("Hamiltonian",j,grid.steps,flush=True)
    I=cache("I")
    transport(grid,s.r.zs,index,H,I)
    return project(grid,s.sol[(-1,1)].basis,index,I,shapes)
