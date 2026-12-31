"""Quintic mixed variations against exact local actions and ordered derivatives."""
from itertools import permutations
from types import SimpleNamespace as NS

import numpy as np

from bhsm.systems import deformation_fields as df, deformation_gravity as gravity
from bhsm.systems import deformation_solve as solve, deformation_spin as spin
from test_systems_fourth_action import local, sample


def test_quintic_action_and_charged_source():
    bg,w,t,trans = sample()
    t.z = 5*w.z
    tests = NS(key=t.key,z=t.z,ix=NS(size=1,m=1),
               **{name:getattr(t,name)[:,None] for name in df.FIELDS})
    fields,charged = solve.sources(bg,tests,trans,[[w]*5])
    a = gravity._jets(bg.y,w,w.key,w.z)
    b = gravity._jets(bg.y,t,t.key,-5*w.z)
    grid = .28*np.exp(2j*np.pi*np.arange(17)/17)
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
            field_check += np.array([g,e,matter])/(x**5*y)
            for i,direction in enumerate(trans.rows):
                owner,side = divmod(i,2)
                args = (bra[owner],direction) if side else (direction,ket[owner])
                charged_check[i] += (-1)**owner*contraction(op,*args)/x**5
    np.testing.assert_allclose(fields[:,0],field_check/grid.size**2,atol=2.e-9,rtol=0.)
    np.testing.assert_allclose(charged,charged_check/grid.size**2,atol=2.e-10,rtol=0.)


def test_quartic_inverse_lapse_contribution_and_factorials():
    # With zero shift and shear the kinetic density is -6 (du/dt)^2/(1+h).
    # A lapse test gives 6 (du/dt)^2/(1+h)^2. Isolate its degree-five term.
    bg,w,t,_ = sample()
    t.z = 5*w.z
    bg.ell = 0.
    for x in (w,t):
        for name in df.FIELDS:
            getattr(x,name).fill(0.)
    w.u[0],w.h[0],t.h[0] = .31,-.27,1.
    tests = NS(**{k:getattr(t,k)[:,None] for k in df.FIELDS})
    expected = 12*(-1j*w.z*w.u[0])**2*w.h[0]**3/bg.gamma
    actual = gravity.residual(bg,[w]*5,tests)
    np.testing.assert_allclose(actual,[expected],rtol=1.e-12,atol=1.e-14)
    distinct = [NS(**vars(w)) for _ in range(5)]
    np.testing.assert_allclose(gravity.residual(bg,distinct,tests),120*actual,rtol=1.e-12)


def test_grouped_spin_mixed_waves():
    # Include noncommuting shears, repeated labels and unequal wave frequencies.
    bg,w,t,_ = sample()
    t.key = (2,-3)
    w.key = (-1,1)
    u = NS(**vars(w))
    u.q = t.q+w.q
    u.z = .23-.4j
    for wave in (w,t,u):
        spin._gradients(bg.y,wave)
    for m in range(3,7):
        args = [w,t,w,u,t,w][:m]
        got = spin.op(bg,args,grouped=True)
        reference = {k:np.zeros_like(x) for k,x in got.items()}
        for ordered in permutations(args):
            for k,x in spin._ordered(bg,ordered).items():
                reference[k] += x
        for k,x in reference.items():
            np.testing.assert_allclose(got[k],x,atol=2.e-12,rtol=2.e-12)
