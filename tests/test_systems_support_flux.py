"""Causal, geometric and pressure checks independent of the saved response table."""
import json
from pathlib import Path

import numpy as np
import pytest
from scipy.integrate import quad, solve_ivp
from scipy.special import roots_legendre

from bhsm.systems import support_flux as sf


def saved(key):
    folder = Path(__file__).resolve().parents[1]/"artifacts"/"systems"
    return json.loads((folder/(key+".json")).read_bytes())


def test_instantaneous_moment_sharp():
    s = np.array([1., .5])
    energy = np.array([1., 2.])/3
    angular = sf.ZETA*s*energy*np.array([1, -1])/2
    assert angular.sum() == 0.
    assert angular@(1-s*s) == pytest.approx(-sf.ZETA/8)
    nodes = np.linspace(0, 1, 1001)
    assert np.max(abs(nodes*(.75-nodes**2))) == pytest.approx(.25)


def test_complete_routes_from_unit_speed_curve():
    # A great circle in a fixed two-plane of R^5.
    t = (np.arange(8192)+.5)*2*np.pi/8192
    for a in (.15, .5, .8, 1.):
        for nz in (1., -.5, 0.):
            u, v = np.sqrt(1-a*a)*np.sin(t), np.sqrt(1-a*a)*np.cos(t)
            s = np.sqrt(1-u*u)
            radial, angular = v/s, a/s
            assert np.max(abs(radial**2+angular**2-1)) < 1.e-13
            spin = sf.ZETA*s*angular*nz/2
            data = [1., np.mean(spin), np.mean(spin*u*u),
                    np.mean(angular**2)*(3*nz**2-1)/2, np.mean(radial**2)]
            np.testing.assert_allclose(data, sf.geodesic_moments(a, nz, 1.), atol=1.e-13)


def test_pressure_dual_polynomial():
    t = 1/np.sqrt(5.)
    b, k = 1-t+t*t, np.sqrt(3*t)*(1-t)/6
    # Complete the square in the orientation and check every radial extremum.
    roots = np.roots([5, -6*b, 12*k*k+b*b])
    critical = np.r_[0, 1, np.sqrt(roots)]
    dual = critical*(k+(b-critical**2)**2/(12*k))
    expected = 2*np.sqrt(t/3)/5
    assert max(dual) == pytest.approx(expected)
    costs = sf.energy_floors(1.)
    witnesses = sf.witnesses()
    np.testing.assert_allclose(witnesses[:, 2]*costs[1:], -1., atol=1.e-14)
    np.testing.assert_allclose(witnesses[1:, 3], 0., atol=1.e-14)
    assert witnesses[0, 3] == pytest.approx(2/3)
    assert witnesses[0, 4] == pytest.approx(1/3)
    with pytest.raises(ValueError):
        sf.geodesic_moments([1., .4], [1., 2.], [1., 1.])


def test_cone_average_at_each_depth():
    coeff = sf.tip_coefficient(saved("parent_return"))
    energy, _, _ = sf.routing(coeff)
    node, wt = roots_legendre(128)
    theta, dt = (node+1)*np.pi/4, wt*np.pi/4
    for s in (.01, .25, .81, .95, 1.):
        a = s*np.sin(theta)
        density = dt*2*s/np.pi*3*energy*a*a
        tangential = a/s
        normal = np.sqrt(1-tangential**2)
        for amp in (0., sf.KAPPA_MAX, -sf.KAPPA_MAX):
            mu = sf.mean_direction(a, amp)
            plus = .5*(1+np.sqrt(3)*mu)
            assert min(plus) >= 0 and max(plus) <= 1
            pressure = np.zeros(4)
            j = np.zeros(2)
            cross = 0.
            for n, prob in ((1/np.sqrt(3), plus), (-1/np.sqrt(3), 1-plus)):
                for sign in (-1, 1):
                    dr = density*prob/2
                    ux, uz = normal*sign, n*tangential
                    ptt = (1-n*n)*tangential**2/2
                    pressure += np.array([ux**2, ptt, ptt, uz**2])@dr
                    j += np.array([ux, uz])@dr
                    cross += dr@(ux*uz)
            np.testing.assert_allclose(pressure, 3*energy*s**3/8, atol=1.e-13)
            np.testing.assert_allclose([j[0], cross], 0., atol=1.e-14)
            assert sf.ZETA*s*j[1]/2 == pytest.approx(
                sf.profile(s, coeff*amp/sf.KAPPA_MAX), abs=2.e-14)
    with pytest.raises(ValueError):
        sf.mean_direction(1., sf.KAPPA_MAX*1.01)


def test_sorting_fractions_and_direction():
    coeff = sf.tip_coefficient(saved("parent_return"))
    energy, swap, amount = sf.routing(coeff)

    def difference(a):
        return 3*a*a*sf.mean_direction(a, sf.KAPPA_MAX)

    def angular(a):
        return energy*sf.ZETA*a*difference(a)/2

    cut = np.sqrt(.75)
    assert quad(angular, 0., cut)[0] == pytest.approx(-amount)
    assert quad(angular, cut, 1.)[0] == pytest.approx(amount)
    actual = quad(lambda a: abs(difference(a)), 0., 1., points=[cut])[0]*np.sqrt(3)/2
    assert swap == pytest.approx(actual)
    assert quad(lambda a: (1-a*a)*angular(a)/2, 0., 1.)[0] == pytest.approx(-np.pi*coeff/256)


def test_frozen_cost_with_ode_and_regular_poles():
    parent = saved("parent_return")
    k, coeff, omega, generator = sf.tensor.contact_profiles(parent)
    c = sf.tip_coefficient(parent)
    radius = sf.ZETA*parent["results"]["radial"]["radius"]
    inertia = sf.tensor.inertia(radius)*sf.ZETA

    def ode(rho, state):
        s = np.sin(rho)
        f = 1-2*(rho-np.sin(rho)*np.cos(rho))/np.pi
        weight = 1-f*f
        u = np.sin(k*rho)@coeff
        j = omega*s*weight*(u@u)-generator*15*s*s*weight**2/(2*np.pi)
        return [j+sf.profile(s, c), 4*state[0]**2/(inertia*weight*s**5)]

    # At the pole the new primitive is O(rho^9).
    start = 1.e-3
    for cut in (.03, .015):
        assert abs(ode(cut, [0.])[0]) < 10*cut**8
    sol = solve_ivp(ode, (start, np.pi/2), np.zeros(2), method="DOP853",
                    max_step=.01, rtol=1.e-11, atol=1.e-15)
    assert sol.success
    assert abs(sol.y[0, -1]) < 1.e-12
    assert sol.y[1, -1] == pytest.approx(sf.combined_energy(parent, c, 96), abs=1.e-12)


def test_new_and_preexisting_support_are_distinct():
    out = sf.audit(saved("axial_response"), saved("parent_return"), saved("coupled"))
    assert out["impulse_capacity"] < out["required_moment"]/180
    trial = out["redirected"]
    assert .839 < trial["mismatch_fraction"] < .840
    assert trial["minimum_background"] > 1.95 and trial["shift_fraction_of_larger_impulse"] < .07
    assert not trial["odd_shear_source"] and not trial["sign_selection_derived"]
    assert not out["restoration_established"] and not out["physical_prediction"]
