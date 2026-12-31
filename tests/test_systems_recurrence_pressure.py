"""Exact isotropic moments, integer resonances and endpoint pressure identities."""
from fractions import Fraction as Q
from math import factorial as fac, prod

import numpy as np
import pytest
import sympy as sp

from bhsm.systems import recurrence_pressure as pressure
from bhsm.systems.cycle_shear import stiffness
from scripts import bhsm_cycle_test as driver


def test_integrated_diagonal_vertices():
    # u and v stand for squared angular labels here.
    u, v = sp.symbols("u v")

    def moment(i, j):
        r = Q(fac(j), 2)/prod(Q(2*(i+n)+1, 2) for n in range(j+1))
        z = Q(fac(i)*fac(j), fac(i+j+1))
        az = Q(fac(2*j), 4**j*fac(j)**2)
        return r*z*az

    def mean(poly):
        return sum(c*moment(i, j) for (i, j), c in sp.Poly(poly, u, v).terms())

    a, b = u+v, u-v
    amp2 = (1-a)**2 - 4*u*v
    h, f = 5-35*a, 1-3*a
    dc = h*(b*b+amp2/2) + 20*b*b - f
    assert 2*mean(f*f) == Q(4, 5)
    assert mean(f*dc) == 0
    assert 9*mean(dc**2)/28 == Q(8, 35)
    assert 9*mean((2*h+20)**2*b*b*amp2)/56 == Q(8, 21)
    assert 9*mean(h*h*amp2**2)/224 == Q(4, 21)


def test_irreducible_characteristic_and_mean():
    m = sp.diag(sp.Rational(244, 5), 4, 16)
    m[0, 1] = m[1, 0] = sp.sqrt(sp.Rational(32, 21))
    m[0, 2] = m[2, 0] = sp.sqrt(sp.Rational(64, 21))
    p = m.charpoly().as_poly()
    assert [35*c for c in p.all_coeffs()] == [35, -2408, 36240, -108032]
    assert p.is_irreducible
    assert 1/m.inv()[0, 0] == Q(1688, 35)


@pytest.mark.parametrize("n", [0, 1, 2, 3, 4, 7, 8])
def test_harmonic_pressure(n):
    # Arbitrary diagonal loads. Neither needs to vanish at a ray resonance.
    drive = np.array([1.25, -1.5, 0., 0.])
    y = np.linalg.solve(pressure.matrix() - n*n*np.eye(4), drive)
    assert y[0] == pytest.approx(drive[0]/(44/5 - n*n))
    if n in (2, 4):
        j = 2 if n == 2 else 3
        assert y[1] == pytest.approx(0., abs=1.e-14)
        assert y[j]*n*np.sqrt(pressure.WEIGHTS[j-2]) == pytest.approx(drive[1])
    elif n:
        assert y[1] == pytest.approx(drive[1]/float(stiffness(n)[1]))
    else:
        assert y[1] == pytest.approx(drive[1]*35/1688)


def test_pressure_audit_and_state_layout():
    row = pressure.audit(driver.load(driver.ROOT, driver.ELECTRON))
    assert not row["instantaneous_pressure_balance_implied"]
    assert not row["transparent_modes_damped"]
    assert row["one_flight_visible_state_unique"]
    assert min(row["one_flight_phase_distances"]) == pytest.approx(.03300831)
    state = np.zeros((2, 40))
    state[1, -37:-29] = np.arange(8)
    state[1, -26:-22] = np.arange(4)+1
    y, v = pressure.endpoint(state)
    assert np.all(y[0] == 0) and np.all(v[0] == 0)
    assert list(y[1, :2]) == [0, 2]
    assert list(v[1, :2]) == [4, 6]
    assert y[1, 2:] == pytest.approx(np.array([.5, .75])/np.sqrt(pressure.WEIGHTS))
    assert v[1, 2:] == pytest.approx(np.array([2, 4])/np.sqrt(pressure.WEIGHTS))
    state[1, -29] = 1.
    with pytest.raises(ValueError, match="orbit means"):
        pressure.endpoint(state)
    with pytest.raises(ValueError, match="saved tensor"):
        pressure.endpoint([0.]*24)


def test_endpoint_energy_and_mean_under_constant_pressure():
    # Closed formula for an arbitrary offset from the forced equilibrium.
    m = pressure.matrix()
    values, basis = np.linalg.eigh(m)
    freq = np.sqrt(values)
    force = np.array([.5, 1.7, 0., 0.])
    center = np.linalg.solve(m, force)
    q, p = np.array([.3, -.2, .6, .1]), np.array([1., .1, -.4, .8])
    t = pressure.T
    c, s = np.cos(t*freq), np.sin(t*freq)
    y0, v0 = center + basis@q, basis@p
    y1, v1 = center + basis@(q*c + p*s/freq), basis@(p*c - freq*q*s)
    assert pressure.repeat_cost(y0, v0, y1, v1) == pytest.approx((p@p + q@(q*values))/2)
    avg = center + basis@(q*s/freq + p*(1-c)/values)/t
    assert pressure.mean_endpoint(v0, v1) == pytest.approx(
        pressure.MEAN[::2]*avg[:2]-force[:2], abs=1.e-13)
    with pytest.raises(ValueError, match="positive window"):
        pressure.mean_endpoint(v0, v1, 0.)


def test_dual_pressure_primitive_with_nonzero_cut_mismatch():
    """Both endpoint terms cancel even when the shear loss is positive."""
    layer = pressure.environment(driver.load(driver.ROOT, driver.ELECTRON), 5, 5, 7)
    w = pressure.Waves(layer)
    q, T = .5, pressure.T
    a = np.arange(1., 5.)/4.
    split = w.split
    inv = np.linalg.pinv(w.rot)
    mean = (np.eye(w.n) - inv@w.rot) @ w.k
    shear_mean = mean * split[:, None]
    arrival = np.arange(w.n) * split
    add = np.linspace(1., 2., w.n)
    lhs = np.zeros(4)
    rhs = (w.freq2-pressure.MEAN)*a
    u, weights = np.polynomial.legendre.leggauss(64)
    for r, weight in zip((1+u)*T/2, weights/2):
        symbol = w.rotation(r) @ w.k
        primitive = inv@(symbol-w.k) + (r-T/(1-q))*shear_mean
        # Zero diagonal age means and a shear trace interpolating qg to g.
        h = np.sin(3*r)*add + (q+(1-q)*r/T)*arrival - split*(symbol@a)
        ht = -3*np.cos(3*r)*add - (1-q)/T*arrival - (1-split)*(w.rot@symbol@a)
        lhs += weight * (primitive.T @ w.q @ ht)
        rhs += weight * (symbol.T @ w.q @ h)
    assert np.max(abs(lhs-rhs)) < 1.e-12
