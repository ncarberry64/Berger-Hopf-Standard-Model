"""Pauli algebra, compactification, Green matching and polarization controls."""
from math import cos, pi, sin, sqrt

import numpy as np
import pytest
from scipy.integrate import quad
from scipy.linalg import solve_banded

from bhsm.systems import knot_current as kc
from bhsm.systems import knot_return as kr

PAULI = np.array([[[0, 1], [1, 0]], [[0, -1j], [1j, 0]], [[1, 0], [0, -1]]])


def sigma(v):
    return np.einsum("i,ijk->jk", v, PAULI)


@pytest.mark.parametrize("s,h", [(1, 1), (1, -1), (-1, 1), (-1, -1)])
def test_bilinear_by_direct_spinor_differentiation(s, h):
    core = .75
    def spinor(point):
        r = np.linalg.norm(point)
        p, _ = kc.envelope(r)
        f, _ = kc.angle(r, core)
        U = cos(f)*np.eye(2)+1j*h*sin(f)*sigma(point/r)
        return sqrt(p)*U[:, (1-s)//2]
    A = np.array([.1, -.25, .32])
    for r in [.035, .29, .64, .81]:
        er = np.array([.6, 0., .8])
        theta, azimuth = np.array([.8, 0., -.6]), np.array([0, 1., 0])
        point = r*er
        z = spinor(point)
        step = 2e-6
        pi_z = np.array([-1j*(spinor(point+step*u)-spinor(point-step*u))/(2*step)-v*z
                         for u, v in zip(np.eye(3), A)])
        lower = np.einsum("ijk,ik->j", PAULI, pi_z)
        direct = np.real(np.einsum("j,ijk,k->i", z.conj(), PAULI, lower))
        p, _ = kc.envelope(r)
        gr, gt = np.ravel(kr.forcing(np.array([r]), core))
        want = p*(s*h*(.8*gr*er+.6*gt*theta)-A)+.6*s*kc.driver(r, core)*azimuth/r
        assert direct == pytest.approx(want, rel=1e-7, abs=2e-8)


def test_topological_source_pushforward():
    # Direct radial integration after angular averaging. The two measures give
    # different means of a function constant along the Hopf fibers.
    eta = lambda r: 1-16*r*r/(3*(1+r*r)**2)
    for func, key in [(lambda r: 4*r*r/(pi*(1+r*r)**2), "electric_density_over_charge"),
                      (lambda r: 16*r*r/(pi*(1+r*r)**3), "unit_Hopf_measure")]:
        from fractions import Fraction
        expected = [float(Fraction(v)) for v in kc.source_moments()[key]]
        got = [quad(lambda r: func(r)*eta(r)**j, 0, np.inf)[0] for j in (0, 1)]
        assert got == pytest.approx(expected, abs=1e-9)


@pytest.mark.parametrize("core", [.25, .5, .75])
def test_winding_and_boundary_moment(core):
    def integrand(x):
        f, df = kc.angle(x, core)
        return 2*df*sin(f)**2/pi
    assert quad(integrand, 0, core)[0] == pytest.approx(1.)
    assert quad(lambda x: 4*pi*x*x*kc.envelope(x)[0], 0, 1)[0] == pytest.approx(1.)
    moment = 8*pi*quad(lambda x: x*x*kc.driver(x, core), 0, 1, points=[core])[0]/3
    assert moment == pytest.approx(kc.bare(core))
    assert 1/3 < kc.dressed(core, 0.) < 1
    assert kc.dressed(core, 1.) < moment


@pytest.mark.parametrize("core,gain", [(.25, .1), (.5, 1.), (.75, .01)])
def test_dipole_against_direct_green_integral(core, gain):
    # Independent solution y = gain K (S-p y). The free inverse kernel is
    # min(x,t)^2/(3 max(x,t)). Use midpoint quadrature with cumulative sums.
    n = 4800
    x = (np.arange(n)+.5)/n
    p = np.array([kc.envelope(r)[0] for r in x])
    S = np.array([kc.driver(r, core) for r in x])
    y = np.zeros(n)
    for i in range(20):
        v = S-p*y
        y = gain*(np.cumsum(v*x*x)/x+x*x*(np.cumsum((v/x)[::-1])[::-1]-v/x))/(3*n)
    boundary = 8*pi*np.mean((S-p*y)*x*x)/3
    assert kc.dressed(core, gain) == pytest.approx(boundary, rel=3e-8)


def test_poloidal_response_independent_grid():
    # Discretize -(y'/p)' + [2/(p x²)+gain]y on the open interval.
    gain, core, n = .1, .5, 8192
    x = np.arange(1, n)/n
    inv = 1/(kc.P0*(1-((np.arange(n)+.5)/n)**2)**4)
    diag = n*n*(inv[:-1]+inv[1:])+2/(kc.P0*(1-x*x)**4*x*x)+gain
    off = -(n*n)*inv[1:-1]
    gr, gt = kr.forcing(x, core)
    slope = np.diff(np.r_[0., x*gt, 0.])
    rhs = gain*(gr+n*(slope[:-1]+slope[1:])/2)
    matrix = np.vstack([np.r_[0., off], diag, np.r_[off, 0.]])
    direct = solve_banded((1, 1), matrix, rhs)
    coeff, norm = kr.solve(core, gain, 72)
    y, dy = kr.field(np.array([0., .25, .5, .75, 1.]), coeff)
    assert y[0] == dy[0] == y[-1] == dy[-1] == 0.
    assert y[1:-1] == pytest.approx(direct[n//4-1::n//4], abs=5e-7)
    assert rhs@direct/n == pytest.approx(norm, rel=5e-6)
    assert kr.solve(core, gain, 18)[1] < norm


def test_invalid_controls():
    for core, gain in [(1., .1), (.3, -1.)]:
        with pytest.raises(ValueError):
            kc.dressed(core, gain)
        with pytest.raises(ValueError):
            kr.solve(core, gain)
