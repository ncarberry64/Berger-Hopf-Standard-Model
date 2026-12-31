"""Instantaneous charged and Maxwell transport from the released finite history."""
import numpy as np
from numpy.polynomial import legendre as leg
from . import smooth_fields as sf, smooth_local as sl, spin_energy as spin


def derivative(f):
    """Active azimuth derivative of the sampled fields."""
    n=len(f)
    freq=1j*np.fft.fftfreq(n,1./n)
    return np.fft.ifft(freq.reshape((n,)+(1,)*(f.ndim-1))*np.fft.fft(f,axis=0),axis=0).real


def exp4(q):
    e=np.broadcast_to(np.eye(3),q.shape)
    return e+q@(e+q@(.5*e+q@(e/6+q/24)))


def torque(bg):
    """Vary geometry only. The potential contribution is accounted for by the Lorentz torque."""
    import jax
    jax.config.update("jax_enable_x64",True)
    def point(x,d,p,y):
        def H(u):
            s,_,_,f,_,b,db,q,dq,qt,V,A,*_=[
                u[sl.CUT[k]:sl.CUT[k+1]].reshape(sh) for k,sh in enumerate(sl.SHAPES)]
            return spin.spin_energy(y,bg.mu,s,f,b,db,q,dq,qt,V,A,p)
        return -jax.jvp(H,(x,),(d,))[1]
    return jax.jit(jax.vmap(jax.vmap(point),in_axes=(0,0,0,None)))


class Matter:
    def __init__(self,r):
        self.local=sl.Local(r,sf.models(r))
        self.bg=r.bg
        self.torque=torque(self.bg)
        y=self.bg.y
        self.radius=np.sqrt(np.column_stack((y,1-y)))
        self.P=leg.legvander(2*y-1,95).T*self.bg.w
        self.P*=(2*np.arange(96)+1)[:,None]

    def __call__(self,obj):
        base,ket,y=self.local.zero
        x,p=self.local.synthesize(obj.x)
        d=derivative(x)
        d[...,sl.CUT[10]:]=0
        x+=base
        p+=ket
        frame=np.asarray(self.torque(x,d,p,y))
        def get(k):
            return x[...,sl.CUT[k]:sl.CUT[k+1]].reshape(*x.shape[:2],*sl.SHAPES[k])
        f,b,q,A,D,B=map(get,(3,5,7,11,12,13))
        def act(g,v):
            return f[...,None]*np.einsum("...ij,...j->...i",g,v)
        G=exp4(q)
        triad=exp4(-.5*q)
        E=act(G,D)+np.cross(b,B)
        H=act(G,B)-np.cross(b,D)
        r=self.radius
        factor=2*r.prod(axis=1)[:,None]
        P=r*np.cross(D,B)[...,1:]/self.bg.lam
        Q=-factor*r*(D[...,:1]*E[...,1:]+B[...,:1]*H[...,1:])/self.bg.lam
        source=-(D*derivative(E)+B*derivative(H)).sum(axis=-1)/self.bg.lam
        rho=U=K=F=0.
        for j in range(2):
            u=p[:,:,j,0]
            def density(v):
                return ((-1)**j*(u.conj()*v).sum(axis=(-2,-1))).real
            def current(v):
                raw=sf.tr.spin._pauli(r[:,0],r[:,1],u.conj(),v*np.array([1.,-1.]))
                return (-1)**j*act(triad,raw.real)-b*density(v)[...,None]
            rho=rho+density(u)
            U=U+current(u)
            def weighted(i):
                return (-1j*r[None,:,i,None,None]*p[:,:,j,i+2]+np.array([.5,-.5])[:,None]*u
                        -(r[:,i]*A[...,1+i])[...,None,None]*u)
            v=[weighted(i) for i in (0,1)]
            K=K+np.stack([density(w) for w in v],axis=-1)
            F=F+factor*np.stack([current(w)[...,0] for w in v],axis=-1)
        lorentz=r*(rho[...,None]*E+np.cross(U,B))[...,1:]
        zero=np.zeros_like(frame)
        signals=[K,F,np.stack((frame,zero),axis=-1),lorentz,P,Q,np.stack((source,zero),axis=-1)]
        return self.P@np.concatenate(signals,axis=-1).mean(axis=0)


def sample(profiles,cuts,series,degree=7,count=96):
    """Read both angular budgets using the recorded independent moving boundaries."""
    from scipy.interpolate import make_interp_spline as spline
    from scipy.optimize import brentq
    t,N=series[:,:2].T
    x=profiles[:,:count]
    edge=2*cuts[:,:,0]-1
    dx=spline(t,cuts[:,:,0]-cuts[0,:,0],k=degree).derivative()(t)
    sign=np.array([-1.,1.,-1.,1.])[None,:,None]
    areas=.5*leg.legint(x,axis=1,lbnd=-1)
    inside=np.einsum("tci,tid->tcd",leg.legvander(edge,count),areas)*sign
    inside[:,::2]+=x[:,None,0]
    inside=np.concatenate((inside,x[:,None,0]),axis=1)
    face=np.einsum("tci,tid->tcd",leg.legvander(edge,count-1),x)
    outward=np.pad(face*sign,((0,0),(0,1),(0,0)))
    sweep=outward*np.pad(dx,((0,0),(0,1)))[:,:,None]
    T=2*np.pi
    clock=spline(t,N,k=degree).antiderivative()
    end=[brentq(lambda u:clock(u)-clock(0)-a,t[0],t[-1]) for a in [0.,T,2*T]]
    def process(i,source,reaction):
        storage=inside[:,:,i:i+2]
        rates=np.stack((-outward[:,:,i+2:i+4],sweep[:,:,i:i+2],source,reaction),axis=2)
        prim=spline(t,rates,k=degree).antiderivative()
        trace=np.concatenate(((storage-storage[0])[:,:,None],prim(t)-prim(0)),axis=2)
        total=spline(t,N[:,None,None,None]*trace,k=degree).antiderivative()
        change=np.diff(total(end),n=2,axis=0)[0]/T
        impulse=np.diff(spline(t,trace,k=degree)(end),axis=0)
        def budget(a):
            return np.concatenate((a,a[...,:1,:]-a[...,1:,:].sum(axis=-2,keepdims=True)),axis=-2)
        return budget(change),budget(impulse),rates,storage
    return process(0,inside[:,:,4:6],inside[:,:,6:8]),process(8,inside[:,:,12:14],-inside[:,:,6:8])
