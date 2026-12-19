"""Check the event on the existing two spatial eigenspinors."""
from fractions import Fraction as Q
from math import pi

import numpy as np
import pytest
from scipy.linalg import expm

from bhsm.systems.knot_formation import degrees, jet


def test_upper_node_and_charge_flow():
    x, y, z = np.array([[0, 1], [1, 0]]), np.array([[0, -1j], [1j, 0]]), np.diag([1, -1])
    unit = np.array([2, 3, -4])/np.sqrt(29)
    sig = sum(k*s for k, s in zip(unit, (x, y, z)))
    xi = np.array([1, 0])
    A, b = 2/3, -1/3
    for angle in np.linspace(0, pi, 11):
        plus = expm(.5j*angle*sig)@xi
        minus = expm(-.5j*angle*sig)@xi
        u, w = A*(plus-minus), 1j*b*plus
        assert (np.vdot(u, u)+np.vdot(w, w)).real == pytest.approx(1-2*A*A*np.cos(angle))
        j = np.array([2*np.vdot(u, s@w).real for s in (x, y, z)])
        np.testing.assert_allclose(j, 2*A*b*np.sin(angle)*unit, atol=1.e-14)
    assert jet(Q(2, 3), -Q(1, 3))["upper_jacobian_at_event"] == "-4/27"


@pytest.mark.parametrize("mass", [.00044594, .09011, 1.5])
def test_first_jet_and_degree_on_both_sides(mass):
    # Geometry alone in the two-mode tangent comparison. This does not propagate
    # the electromagnetic field at finite times.
    A, b = 2/3, -1/3
    def values(t):
        def leg(k, v):
            return expm(-1j*t*np.array([[mass, k], [k, -mass]]))@v
        plus, minus = leg(1.5, [A, 1j*b]), leg(-1.5, [-A, 0])
        return [degrees(plus[j], -minus[j]) for j in (0, 1)], plus[0]+minus[0]
    assert values(0)[0] == [None, 0]
    assert values(-.0001)[0] == [0, 0] and values(.0001)[0] == [-1, 0]
    assert (values(1.e-6)[1]-values(-1.e-6)[1])/(2.e-6) == pytest.approx(1.5*b, abs=1.e-9)


def test_nonzero_field_and_mass_on_the_crossing_direction():
    rng = np.random.default_rng(731)
    for _ in range(10):
        A, b = 2/3, -1/3
        spatial = A*np.array([[0, 0, 1], [0, -1, 0], [1, 0, 0]])
        jac = np.zeros((4, 4))
        jac[0, 0] = 1.5*b
        jac[1:, 0] = rng.normal(size=3)  # phase and advection directions
        jac[1:, 1:] = spatial
        assert np.linalg.det(jac) == pytest.approx(-4/27)
    assert degrees(1., .7j) == 0 and degrees(-1j, 1.) is None
