"""Substitute time-varying inputs in the uncondensed even-sector equations."""
from types import SimpleNamespace as NS
from unittest.mock import patch

import numpy as np
import pytest

from bhsm.systems import even_step


@pytest.mark.parametrize("carrier", [0,-2])
def test_even_stage(carrier):
    rng = np.random.default_rng(1234)
    n, r, dt = 7, 8, .45
    def draw(*shape):
        return rng.normal(size=shape)+1j*rng.normal(size=shape)
    def symmetric(size):
        a = rng.normal(size=(size,size))
        return .05*(a+a.T)
    static = 12*np.eye(n)+symmetric(n)
    first, second = symmetric(n),symmetric(n)
    def mat(z):
        return static+first*z+second*z*z
    direct = symmetric(3)
    poles = np.array([-2,0,2])
    blocks = np.stack([symmetric(3) for k in poles])
    Z = carrier+.013+.057j
    sky = slice(1,4)
    use = np.arange(n)!=2
    tests = NS(ix=NS(h=NS(start=1),m=4),keep=use)
    vertex = .25*draw(r,n)
    slopes = np.repeat([-1.,1.,1.,-1.],2)
    diag = 7+np.arange(r)
    trans = NS(diag=diag+Z*slopes,slices=[slice(i,i+2) for i in range(0,r,2)])
    case = NS(z=Z,test=tests,trans=trans,wave=draw(n),matter=draw(r),optical=draw(3))
    case.wave[~use] = 0
    # Manufacture a monochromatic solution with nonzero direct optical load.
    x,y = case.wave,case.matter
    case.charge = -vertex@x-trans.diag*y
    load = -mat(Z)@x-vertex.conj().T@y
    load[sky] -= direct@x[sky]+((blocks@x[sky])/(Z-poles)[:,None]).sum(axis=0)
    raw = load.copy()
    raw[sky] -= case.optical
    case.loads = raw[None]
    with patch.object(even_step.dm,"vertex",return_value=vertex):
        solver = even_step.EvenBlock(NS(bg=None),case,mat,direct,blocks,poles,carrier,dt)
    assert solver.check()<1.e-11

    amplitude, extra = .3+.27j, draw(3)
    x0,v0,y0,m0 = draw(n),draw(n),draw(r),draw(3,3)
    x0[~use],v0[~use] = 0.,0.
    x,v,y,m = solver.stage((x0,v0,y0,m0),amplitude,extra)
    def D(a,a0):
        return carrier*a+1j*(a-a0)/dt
    assert np.all(x[~use]==0.) and np.all(v[~use]==0.)
    assert np.max(abs(D(x,x0)-v))<1.e-12
    assert np.max(abs(diag*y+slopes*D(y,y0)+vertex@x+case.charge*amplitude))<1.e-11
    assert np.max(abs(D(m,m0)-poles[:,None]*m-blocks@x[sky]))<1.e-11
    residual = static@x+first@v+second@D(v,v0)+vertex.conj().T@y+amplitude*load
    residual[sky] += direct@x[sky]+m.sum(axis=0)+extra
    assert np.max(abs(residual[use]))<1.e-11
