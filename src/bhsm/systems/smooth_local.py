"""Local action on evolving radial columns. Separate F and P for F + i dP/dt."""
import numpy as np
from scipy import sparse
from . import triad as tr

SHAPES=((),(3,),(),(),(3,),(3,),(3,3),(3,3),(3,3,3),(3,3),(),(3,),(3,),(3,),(3,))
CUT=np.cumsum([0]+[int(np.prod(x)) for x in SHAPES])


def site(x,psi,y,gamma,ell,lam,mu):
    """Hamiltonian variation density minus gravitational Lagrangian."""
    import jax.numpy as j
    from .spin_energy import spin_energy
    s,ds,st,f,df,b,db,q,dq,qt,V,A,D,B,dV=(
        x[CUT[k]:CUT[k+1]].reshape(shape) for k,shape in enumerate(SHAPES))
    eye=j.eye(3)
    d=j.concatenate((dq,qt[None]))
    metric=eye+q
    inv=eye-q
    power=q
    changes=gradient=d
    for n in range(2,5):
        gradient=(gradient@q+power@d)/n
        power=(power@q)/n
        metric=metric+power
        inv=inv+(-1)**n*power
        changes=changes+gradient
    dm,mt=changes[:3],changes[3]
    conn=.5*j.einsum("kl,ijl->kij",inv,dm+dm.swapaxes(0,1)-dm.transpose(1,2,0))
    product=j.einsum("kil,ljk->ij",conn,conn)
    curvature=s*s*f*(inv*(2*eye+product)).sum()
    curvature-=(s*s*df+2*s*f*ds)@j.einsum("ij,kij->k",inv,conn)
    space=curvature+(inv@ds)@(6*f*ds+4*s*df)-2*ell*f*s**4
    speed=st-b@ds
    drag=db@metric
    rate=inv@(mt-j.einsum("k,kij->ij",b,dm)-drag-drag.T)
    div=j.trace(db)
    shear=.25*(rate*rate.T).sum()-div*div
    kinetic=(s*s*shear+4*s*speed*div-6*speed*speed)/f
    em=.5*f*(D@metric@D+B@metric@B)-b@j.cross(D,B)+dV@D
    return (em/lam-(space+kinetic)/(2*gamma)
            +spin_energy(y,mu,s,f,b,db,q,dq,qt,V,A,psi))


def evaluator(bg):
    """Subtract value and first variation from each force locally."""
    import jax
    jax.config.update("jax_enable_x64",True)
    import jax.numpy as j
    grad=jax.grad(site,argnums=(0,1))
    def point(x,p,y,u,v):
        def force(a,b):
            return grad(a,b,y,bg.gamma,bg.ell,bg.lam,bg.mu)
        full=force(x+u,p+v)
        zero,linear=jax.jvp(force,(x,p),(u,v))
        g,h=[a-b-c for a,b,c in zip(full,zero,linear)]
        return g,.5*j.conj(h)
    return jax.jit(jax.vmap(jax.vmap(point),in_axes=(None,None,None,0,0)))


def rows(a):
    """Physical components and frame derivatives of a ket at fixed azimuth."""
    def angular(r,k):
        q=1j*(np.arange(2)+k)[:,None]
        return (a.rows*q)/r.reshape((-1,)+(1,)*(a.rows.ndim-1))
    return np.stack([a.rows,a.radial,angular(np.sqrt(a.y),a.key[0]),
                     angular(np.sqrt(1-a.y),a.key[1])],axis=-3)


def base(bg):
    x=np.zeros((len(bg.y),CUT[-1]))
    x[:,0]=bg.S
    x[:,1]=bg.Sr
    x[:,CUT[3]]=1
    x[:,CUT[10]]=bg.V
    for k,name in enumerate(("A","D","B"),11):
        x[:,CUT[k]:CUT[k+1]]=getattr(bg,name)
    return x,np.stack([rows(a) for a in bg.ket],axis=1)


def projectors(bg,t,c):
    n=len(bg.y)
    width=t.ix.size
    jets=tr.gravity._jets(bg.y,t,t.key,1.,slice(0,width))
    cols=[w.reshape(n,width,-1) for w in jets.values()]
    cols.extend([getattr(t,k).reshape(n,width,-1) for k in ("V","A","D","B","gradV")])
    full=np.concatenate(cols,axis=2)
    velocity=np.zeros_like(full)
    for k in (2,9):
        axis=slice(CUT[k],CUT[k+1])
        velocity[:,:,axis]=full[:,:,axis]
        full[:,:,axis]=0
    def op(arr):
        return sparse.csr_matrix(np.moveaxis(arr,1,-1).reshape(-1,arr.shape[1]))
    return (op(full),op(velocity),[(op(rows(a)),slot) for a,slot in zip(c.rows,c.slices)])


class Local:
    """Signed Fourier synthesis, simultaneous action variation and projection."""
    def __init__(self,r,models,samples=16):
        bg=r.bg
        self.n=len(bg.y)
        self.samples=samples
        self.signals=np.exp(2j*np.pi*np.arange(samples)[:,None]*np.arange(4)/samples)
        self.ops=[projectors(bg,t.test,t.trans) for t in models]
        self.bg=bg
        self.zero=(*base(bg),bg.y)
        self.eval=evaluator(bg)

    def synthesize(self,state):
        X=[]
        P=np.zeros((self.samples,self.n,2,4,2,2),complex)
        for m,(a,b,spin) in enumerate(self.ops):
            w,v,y=state[m]
            x=(a@w+b@v).reshape(self.n,-1)
            X.append((2 if m else 1)*x)
            e=self.signals[:,m,None,None]
            for i,(op,slot) in enumerate(spin):
                arr=(e.conj()*(op@y[slot].conj()).reshape(1,self.n,-1) if i%2
                     else e*(op@y[slot]).reshape(1,self.n,-1))
                P[:,:,i//2]+=arr.reshape(self.samples,self.n,4,2,2)*(1 if m else .5)
        X=(self.signals@np.array(X).reshape(4,-1)).real.reshape(self.samples,self.n,-1)
        return X,P

    def __call__(self,state):
        x,p=self.synthesize(state)
        g,h=self.eval(*self.zero,x,p)
        def transform(a):
            u=self.signals.conj().T@np.asarray(a).reshape(self.samples,-1)
            return u.reshape(4,self.n,-1)*(self.bg.w/self.samples)[None,:,None]
        G=transform(g)
        H=np.stack((transform(h),transform(np.asarray(h).conj()))).reshape(2,4,self.n,2,-1)
        out=[]
        for m,(a,b,spin) in enumerate(self.ops):
            f=G[m].ravel()
            energy=[]
            for i,(op,_) in enumerate(spin):
                row=H[i%2,m,:,i//2].ravel()
                val=op.T@(row if i%2 else row.conj())
                energy.append(val if i%2 else val.conj())
            out.append(((a.T@f.conj()).conj(),(b.T@f.conj()).conj(),np.concatenate(energy)))
        return out
