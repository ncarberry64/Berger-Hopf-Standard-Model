"""Covariant checks on the spatial action, tensor basis and shift normalization."""
from types import SimpleNamespace

import numpy as np
from scipy.special import roots_legendre

from bhsm.systems import coupled_geometry as geo


def test_covariant_curl_and_divergence():
    y = np.linspace(.04, .96, 31)
    x, z = np.sqrt(y), np.sqrt(1-y)
    count = 12
    eps = 2.e-6
    field = geo.basis(y, count)
    values = [geo.basis(y+n*eps, count) for n in (-2, -1, 1, 2)]
    derivative = (values[0]-8*values[1]+8*values[2]-values[3])/(12*eps)
    def connection(i, coefficient):
        k = np.zeros((len(x), 1, 3, 3))
        k[:, 0, i, 0] = coefficient
        k[:, 0, 0, i] = -coefficient
        return k@field-field@k
    dr = (2*x*z)[:, None, None, None]*derivative
    d1 = (1j/x)[:, None, None, None]*field+connection(1, z/x)
    d2 = connection(2, -x/z)
    curl = np.stack([d1[:, :, 2]-d2[:, :, 1], d2[:, :, 0]-dr[:, :, 2],
                     dr[:, :, 1]-d1[:, :, 0]], axis=2)
    omega = np.tile(4+2*np.arange(count), 2)
    assert np.max(abs(field.trace(axis1=2, axis2=3))) < 1.e-14
    assert np.max(abs(dr[:, :, 0]+d1[:, :, 1]+d2[:, :, 2])) < 1.e-8
    np.testing.assert_allclose(curl, np.roll(field, count, axis=1)*omega[None, :, None, None],
                               atol=1.e-8, rtol=0.)


def background():
    grid, w = roots_legendre(96)
    y = (1+grid)/2
    p = SimpleNamespace(gamma=.025, mode=SimpleNamespace(a=SimpleNamespace(y=y, w=w/2)), number=8)
    # Synthetic scale, to make derivative terms visible independently of the small physical input.
    u = (2*y-1)**2-1/3
    du = 4*(2*y-1)
    lap = 32*y*(1-y)+4*(1-2*y)*du
    return p, (None, (u, du, lap, None))


def test_independent_fiber_curvature_at_nonconstant_scale():
    p, state = background()
    y, w, gamma = p.mode.a.y, p.mode.a.w, p.gamma
    u, du, lap, _ = state[1]
    g = geo.geometry(p, state, 5)
    s = 1+gamma*u
    b = geo.bending(p, state, geo.basis(y, 6))
    assert abs(g.kin[-1]-b.mass[0, 0]) < 1.e-10
    # Using the circle connection metric adds the second derivative D relative to exp(h).
    # D = diag(a^2,b^2,-a^2-b^2) in the angle average.
    a2, b2 = (1-y)**2/4, (1-y)*(1-5*y)**2/4
    hess = (lap-2*(1-2*y)*du)*a2+2*(1-y)*du*b2+2*y*du*(a2+b2)
    grad = 4*y*(1-y)*(gamma*du)**2
    correction = w@(2*gamma*s*hess-4*grad*a2)/(2*gamma)
    fiber = w@(4*(1-y)**2*s*s*(225*y/16))/(2*gamma)
    assert abs(fiber+correction-b.stiffness[0, 0]) < 1.e-10
    assert np.max(abs(b.stiffness-b.stiffness.T)) < 1.e-10


def test_uniform_kinetic_and_momentum_operators():
    p, state = background()
    uniform = (None, tuple(x*0 for x in state[1][:3])+(0.,))
    g = geo.geometry(p, uniform, 10)
    om = 3+2*np.arange(10)
    assert np.max(abs(g.motion)) < 1.e-11
    np.testing.assert_allclose(-2*p.gamma*g.shift, np.diag(np.tile(om**2-4, 2)), atol=1.e-9)
    m = geo.bending(p, uniform, geo.basis(p.mode.a.y, 8))
    np.testing.assert_allclose(m.mass, np.eye(16)*.625/(4*p.gamma), atol=1.e-11)
    np.testing.assert_allclose(m.stiffness, m.mass*np.tile((4+2*np.arange(8))**2-1, 2), atol=1.e-9)
