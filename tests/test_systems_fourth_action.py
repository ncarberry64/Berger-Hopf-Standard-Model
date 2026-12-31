"""Quartic gradient checks against the unexpanded local actions."""
from types import SimpleNamespace as NS

import numpy as np
from scipy.linalg import expm, expm_frechet

from bhsm.systems import deformation_fields as df, deformation_gravity as gravity
from bhsm.systems import deformation_solve as solve, deformation_spin as spin


def sample():
    """A synthetic neutral harmonic at a single ordinary latitude."""
    rng = np.random.default_rng(874)

    def draw(*shape):
        return rng.normal(scale=.32, size=(1,*shape))

    bg = NS(y=np.array([.43]), w=np.ones(1), S=np.array([1.04]), Sr=draw(),
            ell=1.49, gamma=.1, lam=.3, mu=.4, D=draw(3), B=draw(3), A=draw(3), V=draw())

    def column(k, test=False):
        size = (1,) if test else ()
        return NS(y=bg.y,key=(k,0),rows=draw(*size,2,2),radial=draw(*size,2,2))

    def field():
        x = NS(key=(0,0),z=.3+.11j)
        for name in df.FIELDS:
            if name in ("q","qr"):
                a = draw(3,3)
                a = (a+a.swapaxes(1,2))/2-np.eye(3)*np.trace(a[0])/3
            else:
                a = draw() if name in ("u","ur","h","hr","V") else draw(3)
            setattr(x,name,a)
        return x

    signal,test = field(),field()
    test.z = 4*signal.z
    for x in (bg,signal):
        x.ket = [column(k) for k in (1,2)]
        x.bra = x.ket
    rows = [column(k,True) for k in (1,1,2,2)]
    return bg,signal,test,NS(rows=rows,diag=np.empty(4))


def local(bg, jets, d, mag, potential):
    """Exact gravitational and Maxwell actions and signed-column operator."""
    u,du,ut,h,dh,b,db,q,dq,qt = jets
    s,f = bg.S[0]+u,1+h
    ds = du+[bg.Sr[0],0,0]
    m,mt = expm_frechet(q,qt)
    inv = np.linalg.inv(m)
    dm = np.array([expm_frechet(q,x,compute_expm=False) for x in dq])
    conn = .5*np.einsum("kl,ijl->kij",inv,dm+dm.transpose(1,0,2)-dm.transpose(1,2,0))
    winv = f*s**2*inv
    derivative = np.einsum("i,jk->ijk",s**2*dh+2*s*f*ds,inv)-f*s**2*(inv@dm@inv)
    spatial = 2*np.trace(winv)-np.sum(derivative*conn)-np.einsum("ij,kil,ljk",winv,conn,conn)
    spatial += 6*f*(ds@inv@ds)+4*s*(ds@inv@dh)-2*bg.ell*f*s**4
    lie = db@m+m@db.T+np.einsum("i,ijk->jk",b,dm)
    k = (inv@(mt-lie)+2*(ut-b@ds)/s*np.eye(3))/(2*s*f)
    kinetic = f*s**4*(np.trace(k@k)-np.trace(k)**2)
    grav = -(spatial+kinetic)/(2*bg.gamma)
    # The other Maxwell terms are polynomial of degree at most three.
    maxwell = .5*f*(d@m@d+mag@m@mag)/bg.lam

    frame = expm(.5*q)
    inv = np.linalg.inv(frame)

    def rotation(v):
        return frame@expm_frechet(-.5*q,-.5*v,compute_expm=False)

    theta = np.stack([rotation(x) for x in dq])
    omega = rotation(qt)-np.einsum("i,ijk->jk",b,theta)+frame@db.T@inv
    eps = np.cross(np.eye(3)[:,None],np.eye(3))
    triad = f*inv
    op = dict(stress=triad, orbit=-b, current=-triad@potential, mass=bg.mu*f*s,
              chi=.5*np.trace(triad)+.25*np.einsum("ai,abc,ibc",triad,eps,theta),
              spin=-.5*b+.25*np.einsum("abc,bc->a",eps,omega))
    # rho is at most quadratic in the fields and cannot enter these rows.
    return grav,maxwell,op


def test_quartic_action_and_charged_source():
    bg,w,t,trans = sample()
    tests = NS(key=t.key,z=t.z,ix=NS(size=1,m=1),
               **{name:getattr(t,name)[:,None] for name in df.FIELDS})
    fields,charged = solve.sources(bg,tests,trans,[[w]*4])
    a = gravity._jets(bg.y,w,w.key,w.z)
    b = gravity._jets(bg.y,t,t.key,-4*w.z)
    grid = .22*np.exp(2j*np.pi*np.arange(13)/13)
    field_check = np.zeros(3,complex)
    charged_check = np.zeros(4,complex)

    def contraction(op,left,right):
        den = spin.bilinear(left,right)
        return sum(np.sum(val*den[key]) for key,val in op.items())

    for x in grid:
        # Use separate coefficients for the formal bra and ket perturbations.
        ket = [NS(y=bg.y,key=p.key,rows=p.rows+x*q.rows,radial=p.radial+x*q.radial)
               for p,q in zip(bg.ket,w.ket)]
        bra = [NS(y=bg.y,key=p.key,rows=p.rows+x.conjugate()*q.rows,
                  radial=p.radial+x.conjugate()*q.radial) for p,q in zip(bg.bra,w.bra)]
        for y in grid:
            jets = [x*a[k][0]+y*b[k][0] for k in a]
            vectors = [getattr(bg,k)[0]+x*getattr(w,k)[0]+y*getattr(t,k)[0]
                       for k in ("D","B","A")]
            g,e,op = local(bg,jets,*vectors)
            matter = sum((-1)**j*contraction(op,bra[j],ket[j]) for j in range(2))
            field_check += np.array([g,e,matter])/(x**4*y)
            for i,direction in enumerate(trans.rows):
                owner,side = divmod(i,2)
                args = (bra[owner],direction) if side else (direction,ket[owner])
                charged_check[i] += (-1)**owner*contraction(op,*args)/x**4
    np.testing.assert_allclose(fields[:,0],field_check/grid.size**2,atol=2.e-9,rtol=0.)
    np.testing.assert_allclose(charged,charged_check/grid.size**2,atol=2.e-10,rtol=0.)

def test_cubic_inverse_lapse_contribution_and_factorials():
    # With zero shift and shear the kinetic density is -6 (du/dt)^2/(1+h).
    # A lapse test gives 6 (du/dt)^2/(1+h)^2. Isolate its degree-four term.
    bg,w,t,_ = sample()
    bg.ell = 0.
    for x in (w,t):
        for name in df.FIELDS:
            getattr(x,name).fill(0.)
    w.u[0],w.h[0],t.h[0] = .31,-.27,1.
    tests = NS(**{k:getattr(t,k)[:,None] for k in df.FIELDS})
    expected = -9*(-1j*w.z*w.u[0])**2*w.h[0]**2/bg.gamma
    actual = gravity.residual(bg,[w]*4,tests)
    np.testing.assert_allclose(actual,[expected],rtol=1.e-12,atol=1.e-14)
    distinct = [NS(**vars(w)) for _ in range(4)]
    np.testing.assert_allclose(gravity.residual(bg,distinct,tests),24*actual,rtol=1.e-12)
