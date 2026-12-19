"""Direct quadratic identities and independent conservative bounds for the three slots."""
from math import pi
from fractions import Fraction as Q

import numpy as np
import pytest
import sympy as sp
from scipy.integrate import quad

from bhsm.systems.knot_binding import binding


def test_stationary_mass_identity_without_lower_elimination():
    # Real part of beta times the full Dirac equation. The magnetic and derivative
    # blocks anticommute with beta, even if E + g*H - V changes sign.
    rng = np.random.default_rng(7)
    beta = np.diag([1., 1., -1., -1.])
    for _ in range(12):
        a = rng.normal(size=(2, 2))+1j*rng.normal(size=(2, 2))
        odd = np.block([[np.zeros((2, 2)), a], [a.conj().T, np.zeros((2, 2))]])
        u = rng.normal(size=4)+1j*rng.normal(size=4)
        mass, gap, shift, v = 2., .1, .04, rng.uniform(-4, 5)
        h = odd + beta*(mass-shift) + v*np.eye(4)
        lhs = np.vdot(u, beta@(h@u-(mass-gap)*u)).real
        n = np.vdot(u, u).real
        rhs = gap*np.linalg.norm(u[:2])**2+(2*mass-gap)*np.linalg.norm(u[2:])**2
        assert lhs == pytest.approx(rhs-shift*n+v*np.vdot(u, beta@u).real)


def test_scalar_factor_and_screening_on_positive_branch():
    v, phi, h, g, lam = sp.symbols("v phi h g lam")
    assert sp.expand(phi*(phi**2-v**2)+phi*(v+phi)*(v-phi)) == 0
    assert sp.expand((v-h)*(2*v-h)-v**2*(1-h/v)*(2-h/v)) == 0
    t = sp.symbols("t", positive=True)
    assert sp.solve(sp.diff(t*sp.exp(-t), t), t) == [1]


def test_newton_bound_sharp_for_exponential_and_yukawa_kernel():
    # Normalized exponential, x is radius, gradient norm p.
    for p in (.5, 1., 6.):
        def radial(x):
            return x*p**3*np.exp(-2*p*x)/pi
        assert quad(radial, 0, np.inf)[0] == pytest.approx(p/(4*pi))
        for mu in (.03, 1., 20.):
            value = quad(lambda x: radial(x)*np.exp(-mu*x), 0, np.inf)[0]
            assert value == pytest.approx(p**3/(pi*(2*p+mu)**2))
            assert value < p*p/(np.e*pi*mu)


def test_exclusion_by_rational_outer_boxes():
    # Simultaneous proof independent of numerical rounding in the output.
    a = Q(92, 1000)
    g = Q(72, 10000)
    b = (2*a+g*g)/12
    r = a/(6*(1-b))
    zeta = g*g/(6*(1-b))
    assert r < Q(16, 1000) and zeta < Q(1, 100000)
    assert (1-zeta)*(2-zeta) > Q(19, 10)
    left = (1-r)*(1-b)**2
    assert left > Q(95, 100)
    # e>2.7, pi>3. Square to avoid using any rounded square root.
    threshold = (2*g**3/(3*Q(27, 10)*left))**2/Q(19, 10)
    assert threshold < Q(5, 10**15)
    assert (left-Q(95, 100))**2 > threshold*left**2*8
    assert g*g < Q(1, 1000)*Q(1, 16)


def test_residual_coulomb_condition_and_common_scalar():
    y = [0.0101048254961, 0.000607042045546, 0.00000300407432898]
    for strength in (1/16, .09170123683):
        cut = [binding(k/2**.5, strength, 1/8) for k in y]
        for k, row in zip(y, cut):
            assert float(row["residual_Coulomb_fraction_must_be_below"]) == pytest.approx(
                k**2/(2*strength), rel=1.e-8, abs=0.)
            assert float(row["minimum_attraction_in_gradient_energy_units"]) > .95
            assert float(row["sufficient_quartic_strictly_above"]) < 5.e-15
        assert float(cut[-1]["sufficient_quartic_strictly_above"]) < 3.e-36
    assert not binding(.007, 1/16, 1.e-18)["excludes_nonnegative_electric_energy_at_control"]


@pytest.mark.parametrize("g,a,k", [(0, 1., 1.), (.2, 10., 1.), (1., 1., -1.)])
def test_uncontrolled_values_raise(g, a, k):
    with pytest.raises(ValueError):
        binding(g, a, k)
