"""Shared-trace energy, mutual work and stability checks at zero normal gap."""
from math import atan, pi, sqrt

import numpy as np
import pytest
from scipy.integrate import quad
from scipy.optimize import minimize_scalar

from bhsm.systems.electric_contact import electric, supported, surface_kernel


def test_projected_surface_charge_and_normal_jump():
    for R in (.3, 2.):
        for r in (0., .7, 3.):
            density = R/(2*pi*(R*R+r*r)**1.5)
            assert quad(lambda z: R/(pi*pi*(R*R+r*r+z*z)**2), -np.inf, np.inf)[0] == pytest.approx(density)
            # Jump in -d_z Phi for Phi = 1/(4 pi sqrt(r²+(R+|z|)²)).
            def phi(z):
                return 1/(4*pi*sqrt(r*r+(R+abs(z))**2))
            h = 1.e-6*R
            assert (2*phi(0)-phi(h)-phi(-h))/h == pytest.approx(density, rel=3.e-6)


@pytest.mark.parametrize("dimension", [2, 3])
def test_relative_slip_cross_energy_in_real_space(dimension):
    R, L, d = .72, 1.41, .77

    def radial(r):
        if dimension == 2:
            weight = R*r/(R**2+r**2)**1.5
            def integrand(t):
                return 1/(4*pi*sqrt(L**2+r*r+d*d-2*r*d*np.cos(t)))
            return weight*quad(integrand, 0, 2*pi)[0]/(2*pi)
        weight = 4*R*r*r/(pi*(R*R+r*r)**2)
        def integrand(t):
            dist = sqrt(r*r+d*d-2*r*d*t)
            return atan(dist/L)/(2*pi*pi*dist)
        return weight*quad(integrand, -1, 1)[0]/2

    self_cost = (1/R+1/L)/(16*pi if dimension == 2 else 8*pi*pi)
    assert self_cost-quad(radial, 0, np.inf)[0] == pytest.approx(electric(R, L, d, 1., dimension), abs=2.e-11)
    assert electric(R, R, 0, 1., dimension) == pytest.approx(0., abs=1.e-14)
    assert electric(R, L, d, 1., dimension) == electric(L, R, -d, 1., dimension)


def test_sheet_stiffness_and_opposing_contact_work():
    R, L, a = 1., 2., .0625
    k = surface_kernel(R, L, a)
    h = .0002
    U = lambda r, l, x: electric(r, l, x, a, 2)
    assert 2*(U(R, L, h)-U(R, L, 0))/h**2 == pytest.approx(k["tangential_stiffness"], rel=2.e-6)
    assert -(U(R+h, L, 0)-U(R-h, L, 0))/(2*h) == pytest.approx(k["width_force_on_occupied"])
    assert -(U(R, L+h, 0)-U(R, L-h, 0))/(2*h) == pytest.approx(k["width_force_on_environment"])
    assert k["width_force_on_environment"] < 0 < k["width_force_on_occupied"]


@pytest.mark.parametrize("m,L", [(1., 1.), (.06007447, 1.), (.000297291, 1.), (1., 5.e3)])
def test_trial_width_minimum_and_joint_opening(m, L):
    a = 1/16
    result = supported(m, L, a, 2.)
    R = result["R"]
    def E(r, l, d=0.):
        return 1/(m*r**2)+electric(r, l, d, a, 3)
    best = minimize_scalar(lambda u: E(np.exp(u), L)-a/(8*pi*pi*L),
                           bounds=(np.log(L), np.log(1.e5/m+10*L)), method="bounded")
    assert best.success and np.exp(best.x) == pytest.approx(R, rel=3.e-5)
    assert R > L and E(1.01*R, 1.01*L) < E(R, L) < E(.99*R, .99*L)
    assert 0 < result["binding_over_mass"] < .5*(a/(4*pi))**2
    assert result["required_inward_force_times_L_squared"] > 0
    assert result["joint_log_dilation_derivative_times_L"] < 0
    # Fixed-length curvatures by direct centered energy differences.
    h = .003*R
    rr = (E(R+h, L)+E(R-h, L)-2*E(R, L))/h**2
    dd = 2*(E(R, L, h)-E(R, L))/h**2
    assert rr/m**3 == pytest.approx(result["width_stiffness_over_mass_cubed"], rel=.0003, abs=0)
    assert dd/m**3 == pytest.approx(result["slip_stiffness_over_mass_cubed"], rel=.0003, abs=0)
