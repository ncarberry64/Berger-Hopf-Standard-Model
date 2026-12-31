"""Direct instantaneous action and angular quadratures on a moving slice."""
from types import SimpleNamespace as NS
import numpy as np
from numpy.polynomial import legendre as lg
from . import smooth_local as sl, smooth_sky, timing_kinetic as kin


def local_direction(q,v):
    """Unit normal tetrad direction, energy multiplier and angular Jacobian."""
    e,u=np.linalg.eigh(q)
    co=(u*np.exp(-e/2)[...,None,:])@u.swapaxes(-1,-2)
    y=kin.mv(co,v)
    length=np.sqrt(kin.dot(y,y))
    return y/length[...,None],length,np.exp(-.5*e.sum(axis=-1))/length**3


def ambient(r,y):
    k=np.arange(len(r.bg.w))
    coeff=(2*k+1)*(lg.legvander(2*r.bg.y-1,len(k)-1).T@(r.bg.w*(r.bg.S-1)))
    return 1+lg.legval(2*y-1,coeff)


def optics(r,sky,state,u,ratio,probes):
    """Work with fixed canonical directions, integrate with physical angles.

    Compare a^4 I_obs with the original directional intensity at the same
    physical direction, using the moving volume divided by a^3.
    """
    g=sky.grid
    W={m:row[0] for m,row in state.items()}
    h,q,b=sky.motion(W)
    v=sky.v
    pos=np.stack([abs(g.orbit(t)[0]) for t in g.times])
    S=ambient(r,pos**2)
    scale=[]
    for m,(basis,_,_) in sky.tests.items():
        scale.append((basis@W[m][:basis.shape[1]]).reshape(sky.shape))
    scale=S+sky.values(np.stack(scale))
    # The full shape and coordinate sky live on the very same angular nodes.
    log=sky.values(u)
    dl=np.expm1(log)
    intensity=g.i0*(1+dl)
    shape=sky.values(q)
    L=np.empty_like(log)
    local=np.empty_like(log)
    jac=np.empty_like(log)
    flux=r.response.state[3]
    bath=1.5/r.bg.gamma
    for i in range(sky.samples):
        normal,L[i],jac[i]=local_direction(shape[i],v)
        ref=bath-flux.signed(pos*normal[...,1],np.sqrt(1-pos**2)*normal[...,2])
        rho=scale[i]/ratio
        local[i]=intensity[i]*(L[i]/rho)**4-ref/S**4
    def mean(x):
        return g.average(x.mean(axis=0))
    dI=dl*g.i0
    lapse=mean(dI+intensity*(L-1))
    # Rigid rotations are tested in precisely the omitted m=0 basis.
    angles=-(sky.tests[0][1][:,probes].conj().T@
             ((g.weights/g.steps)*dI.mean(axis=0)).ravel())
    proper_norm=np.sqrt(mean(local**2*jac*(scale/ratio)**3))
    inventory=mean(g.i0**.75*np.expm1(.75*log))/np.sum(g.i0**.75*g.weights)
    lower=np.exp(np.min(u[0].real-2*abs(u[1:]).sum(axis=0)))
    return NS(norm=proper_norm,floor=lower,inventory=inventory,
              absolute=np.sum(g.weights*g.i0),shift=angles,lapse=lapse,
              local_energy=mean(intensity*L/scale),
              jacobian=mean(jac),trace=np.max(abs(np.trace(shape,axis1=-2,axis2=-1))))


class Audit:
    """Direct unconstrained variation, including the three masked mean rows."""
    def __init__(self,r,ts):
        import jax
        jax.config.update("jax_enable_x64",True)
        self.local=sl.Local(r,ts)
        self.bg=bg=r.bg
        self.test=test=ts[0].test
        self.slots=np.flatnonzero(~test.keep)
        assert len(self.slots)==3 and self.slots[0]==test.ix.h.start
        self.probes=self.slots[1:]-test.ix.b.start
        self.rows=self.local.ops[0][0][:,self.slots]
        def derivative(x,p,y):
            return jax.grad(sl.site)(x,p,y,bg.gamma,bg.ell,bg.lam,bg.mu)
        self.evaluate=jax.jit(jax.vmap(jax.vmap(derivative),in_axes=(0,0,None)))
        x,p,y=self.local.zero
        def stack(v):
            return np.broadcast_to(v,(self.local.samples,*v.shape))
        self.start=np.asarray(self.evaluate(stack(x),stack(p),y))
        self.base=self.test_rows(self.start)
        self.zero_force=-np.sum(self.start[0,:,:5]*x[:,:5]*bg.w[:,None])
        self.signed=self.local.ops[0][0][:,test.ix.h.start]
        self.weights=bg.w

    def test_rows(self,g):
        return (self.rows.conj().T@(self.bg.w[:,None]*g.mean(axis=0)).ravel()).real

    def measure(self,r,sky,frame,state,u):
        x,p=self.local.synthesize(state)
        start,b,y=self.local.zero
        X=x+start
        G=np.asarray(self.evaluate(X,p+b,y))
        dG=G-self.start
        # Under a common dilation, s, ds and st all have weight one.
        def total(z):
            return (z.mean(axis=0)*self.weights).sum()
        P=-total(X[:,:,0]*G[:,:,4])
        force=-total((x[:,:,:5]*G[:,:,:5]+start[:,:5]*dG[:,:,:5]).sum(axis=-1))
        C=self.test_rows(dG)
        op=optics(r,sky,state,u,frame.a,self.probes)
        C+=np.r_[op.lapse,op.shift.real]
        alpha=total(X[:,:,0]**2/X[:,:,5]**2)
        beta=-total(X[:,:,0]*G[:,:,4]/X[:,:,5])
        # C(k) evaluated at a trial rate shift with all other fields fixed.
        # Its maximum tests whether any real rate can close this one row.
        maximum=C[0]+self.bg.gamma*beta**2/(12*alpha)
        return dict(canonical_P=P,P_check=P-frame.P,force=force,
                    raw_background=self.base[0]+op.absolute,
                    raw_background_force=self.zero_force,relative_constraints=C,
                    maximum=maximum,rate_linear=beta,rate_square=-3*alpha/self.bg.gamma,
                    proper_intensity=op.norm,light_energy=op.local_energy,
                    inventory=op.inventory,angular_jacobian=op.jacobian,
                    floor=op.floor,trace=op.trace)
