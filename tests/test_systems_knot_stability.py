"""Orientation stability checks in real four-space and the compact spinor chart."""
from math import pi, sqrt

import numpy as np
import pytest
from scipy.integrate import quad

from bhsm.systems.knot_stability import lift_cost, trace_test


def test_geodesic_trace_with_orbital_and_spin_terms():
    # Normalize z + h P e_i instead of exponentiating. Its two-jet agrees with the
    # spherical geodesic, but all spatial derivatives are evaluated independently.
    rng = np.random.default_rng(244)
    for _ in range(10):
        z = rng.normal(size=4)
        z /= np.linalg.norm(z)
        proj = np.eye(4)-np.outer(z, z)
        dz = proj@rng.normal(size=(4, 3))
        j = np.kron(np.eye(2), np.array([[0, -1], [1, 0]]))
        b = rng.normal(size=3)
        B = rng.normal(size=3)
        M = np.array([[B[2], B[0]-1j*B[1]], [B[0]+1j*B[1], -B[2]]])

        def terms(v, grad):
            spin = v[::2]+1j*v[1::2]
            return np.array([np.sum(grad**2), (j@v)@grad@b, np.vdot(spin, M@spin).real])

        def deform(h, i):
            w = z+h*proj[:, i]
            dw = dz-h*(z[i]*dz+np.outer(z, dz[i]))
            norm = np.linalg.norm(w)
            unit = w/norm
            return terms(unit, (np.eye(4)-np.outer(unit, unit))@dw/norm)

        base = terms(z, dz)
        h = .0005
        second = sum((-deform(2*h, i)+16*deform(h, i)-30*base+
                      16*deform(-h, i)-deform(-2*h, i))/(12*h*h) for i in range(4))
        np.testing.assert_allclose(second, base*[-2, -4, -8], rtol=1.e-6, atol=1.e-6)


@pytest.mark.parametrize("c", [.25, .33, .5, .83, 1., 1.9, 2.])
def test_orientation_integral_and_projection(c):
    def radial(r):
        return 4*r*r/(pi*(1+r*r)**2)
    assert quad(radial, 0, np.inf)[0] == pytest.approx(1)
    assert quad(lambda r: radial(r)/(4*pi*r), 0, np.inf)[0] == pytest.approx(1/(2*pi*pi))
    assert quad(lambda r: radial(r)/(pi*pi*(1+r*r)**2), 0, np.inf)[0] == pytest.approx(1/(8*pi*pi))
    # Direct differentiation of f=2 arctan(r/c) in the hedgehog spinor.
    def cost(r):
        f = 2*np.arctan(r/c)
        return radial(r)*((2*c/(r*r+c*c))**2+2*(np.sin(f)/r)**2)
    assert quad(cost, 0, np.inf)[0] == pytest.approx(lift_cost(c))
    for x in (np.array([.2, -.4, 1.]), np.array([-2., .04, .6])):
        def spinor(p):
            a, b, d = p
            return np.array([c*c-p@p+2j*c*d, 2j*c*(a+1j*b)])/(c*c+p@p)
        u = spinor(x)
        h = .00001
        du = np.stack([(spinor(x+h*e)-spinor(x-h*e))/(2*h) for e in np.eye(3)])
        current = (du@u.conj()).imag
        assert np.linalg.norm(du)**2 == pytest.approx(3*current@current, rel=2.e-8)
    k = 2*lift_cost(c)/3
    assert k >= 16/27-1.e-14
    assert float(trace_test(k, .09171)["gain_exclusion_strictly_below"]) > 2.25


def test_magnetic_work_bound_and_crossover():
    k = 16/27
    a = sqrt(k/2)/pi
    n = 1/(sqrt(8)*pi)
    for gain in (0., .00625, .09, 1., 2.251, 3.):
        result = trace_test(k, gain)
        margin = k-4*gain*(a+n)*(a+n/2)
        assert result["strict_descent_at_any_critical_point"] == (margin > 0)
        assert float(result["additional_trace_required_in_m_R2_units_at_least"]) == pytest.approx(
            max(0, margin))
    with pytest.raises(ValueError):
        trace_test(0, 1.)
    with pytest.raises(ValueError):
        lift_cost(-1)
