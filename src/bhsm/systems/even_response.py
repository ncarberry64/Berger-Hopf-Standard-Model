"""Dynamical mean and double-carrier operators on the stationary surface."""
from types import SimpleNamespace as NS

import numpy as np
from scipy import linalg as la

from . import triad, finite_induction as fi, even_step
from .gap_metric import require


def sector(r,m):
    """Original even basis, including all linear optical poles and gauge masks."""
    key = (m,0)
    basis = triad.db.basis(key,r.orders[0])
    test = triad.df.even_fields(r.bg,basis,0.)
    ix = test.ix
    grid = r.grid
    e = np.broadcast_to(0j,(grid.steps,*grid.x.shape))
    _,direct,blocks,k = triad.kernel(grid,basis,[(e,e,np.broadcast_to(0j,e.shape+(6,)))])
    blocks = .5*(blocks+blocks.swapaxes(1,2))
    zero = triad.dm.transitions(r.bg,key,0.,r.orders[1])
    c = triad.dm.vertex(r.bg,test,zero)
    test.full_vertex, test.symmetric_blocks = c, True
    slope = np.empty(len(zero.diag))
    for slot, sign in zip(zero.slices,(-1.,1.,1.,-1.),strict=True):
        slope[slot] = sign
    mat = triad.matrix(test,r.bg)
    return NS(test=test,ix=ix,basis=basis,key=key,k=k,direct=.5*(direct+direct.T),
              blocks=blocks,zero=zero,c=c,slope=slope,mat=mat,sky=slice(ix.h.start,ix.m))


def matrix(t,z):
    a = t.mat(z)-t.c.conj().T@(t.c/(t.zero.diag+t.slope*z)[:,None])
    a[t.sky,t.sky] += t.direct+np.einsum("i,ijk->jk",1/(z-t.k),t.blocks)
    return a


def response(t,z):
    """Unit constant-scale amplitude. Return the omitted constant-scale equation."""
    a = matrix(t,z)
    keep = np.flatnonzero(t.test.keep)
    require(keep[0]==0,"constant scale")
    use = keep[1:]
    x = np.zeros(len(a),complex)
    x[0] = 1.
    x[use] = -la.solve(a[np.ix_(use,use)],a[use,0])
    return a[0]@x, x

def scale_mode(r,t):
    """Eliminate every other retained coordinate and check all constraint rows."""
    from scipy.optimize import brentq
    bg, g = r.bg, r.grid
    require(t.key==(0,0),"spatial mean")
    values = [response(t,1j*j)[0].real for j in (1.,2.)]
    rate = brentq(lambda s:response(t,1j*s)[0].real,1.,2.,xtol=1.e-14)
    z = 1j*rate
    root,x = response(t,z)
    mat = matrix(t,z)
    y = -(t.c@x)/(t.zero.diag+t.slope*z)
    test = triad.copy(t.test)
    test.z = z
    field = triad.df.synthesize(test,x)
    triad.dm.attach(field,t.zero,y)
    def mass(a,b,i):
        return bg.w@np.sum(a.bra[i].rows.conj()*b.ket[i].rows,axis=(1,2))
    norms = [abs(mass(bg,field,i)+mass(field,bg,i)) for i in (0,1)]
    n = min(8,len(test.lap))
    case = NS(test=test,key=t.key,basis=t.basis,wave=x,z=z)
    dx = triad.momentum.longitudinal(bg,case,n)
    adj = triad.df.select(dx,slice(None),reverse=True,test=True)
    longitudinal = triad.gravity.residual(bg,[field],dx)+triad.maxwell.residual(bg,[field],dx)
    longitudinal += triad.dm.integrate(bg,triad.spin.op(bg,[adj,field]),triad.spin.stationary(bg))
    longitudinal += triad.dm.vertex(bg,dx,t.zero).conj().T@y
    fixture = NS(grid=g,cache={"second":{t.key:np.zeros((g.steps,*g.x.shape))}})
    _,light = triad.momentum.optical(fixture,case,n)
    residual = mat@x
    ix = test.ix
    dvol = 3*(bg.w@(bg.S**2*field.u))/(bg.w@bg.S**3)
    optical_energy = np.sum((t.blocks@x[t.sky])*x[t.sky].conj()*t.k[:,None]/
                            abs(z-t.k[:,None])**2).real
    stiff = t.mat(0.)
    acc = (t.mat(1.)+t.mat(-1.))/2-stiff
    a = np.vdot(x,(stiff-abs(z)**2*acc)@x)
    b = np.vdot(y,t.zero.diag*y)
    mix = 2*np.vdot(y,t.c@x).real
    light_energy = np.vdot(x[t.sky],t.direct@x[t.sky])+optical_energy
    light_energy += 2*np.vdot(x[t.sky],np.sum((t.blocks@x[t.sky])/(z-t.k[:,None]),axis=0)).real
    energy = a+b+mix+light_energy
    # Independent exact response of one diagonal stage to exp(rate*t).
    tr = triad.dm.transitions(bg,t.key,z,r.orders[1])
    fake = NS(test=test,wave=x,matter=y,trans=tr,z=z,charge=0*y,
              optical=0*x[t.sky],loads=np.zeros((3,len(x))))
    checks = []
    for h in (.05,.2):
        step = even_step.EvenBlock(r,fake,t.mat,t.direct,t.blocks,t.k,0,h)
        initial = step.initial(1.)
        nxt = step.stage(initial,0.,0.)
        checks.append(dict(h=h,scale_gain=nxt[0][0].real,
                           error=abs(nxt[0][0]-1/(1-rate*h))))
    return dict(rate=rate,double=np.log(2)/rate,bracket=values,
                delta_sqrt2=rate-np.sqrt(2),volume_slope=dvol.real,volume_imag=abs(dvol.imag),
                nonuniform=la.norm(x[1:ix.u.stop]),shear=la.norm(x[ix.q]),
                maxwell=la.norm(x[ix.m:]),matter=la.norm(y),sky=max(abs(case.induced/g.i0[None]).flat),
                paired_norm=norms,retained=max(abs(residual[test.keep])),
                omitted=max(abs(residual[~test.keep])),longitudinal=max(abs(longitudinal+light)),
                energy=abs(energy),relative_energy=abs(energy)/abs(stiff[0,0]),
                step=checks,mu=bg.mu,ell=bg.ell,gamma=bg.gamma,
                scale_range=[min(bg.S),max(bg.S)],inertia=acc[0,0].real,stiffness=stiff[0,0].real)
