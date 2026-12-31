"""Synthetic controls of the three-mode stability diagnostic. No measured inputs."""
import json

import numpy as np
import pytest

from bhsm.systems import triad_stability as ts


def sample():
    l = np.array([.12-.23j, .2+.04j, .07+.02j])
    c = np.array([[-.5, .2, .4j], [1.2j, -.8, .5], [.3, -.4, -2.]])
    r = np.array([.15-.3j, -.63+.58j, .1j])
    return l, c, r


def test_mixed_phase_and_variational_equation():
    l, c, r = sample()
    a = np.array([.3+.5j, .7-.1j, -.2+.04j])
    x = np.r_[np.log(abs(a)), ts.WEIGHT@np.angle(a)]
    rate, jac = ts.quotient(x, l, c, r)
    actual = ts.rhs(a, l, c, r)/a
    np.testing.assert_allclose(rate, np.r_[actual.real, ts.WEIGHT@actual.imag])
    for j, d in enumerate(np.eye(4)*1.e-5):
        centered = (ts.quotient(x+d,l,c,r)[0]-ts.quotient(x-d,l,c,r)[0])/2.e-5
        np.testing.assert_allclose(centered, jac[:, j], atol=1.e-9)
    for theta in (.213, -.7):
        origin = np.exp(1j*(1.78+ts.CARRIERS*theta))
        np.testing.assert_allclose(ts.rhs(origin*a,l,c,r), origin*ts.rhs(a,l,c,r))


def test_phase_independent_growth_and_divergence():
    l, c, r = sample()
    out = ts._bounds(l, c, r)
    rng = np.random.default_rng(0)
    for _ in range(40):
        a = rng.standard_normal(3)+1j*rng.standard_normal(3)
        q = abs(a)**2
        d = ts.rhs(a,l,c,r)
        assert np.vdot(a,d).real >= (l.real@q)*(1-out["sum_growth_penalty"]*sum(q))-1.e-12
        assert (d[2]/a[2]).real >= l[2].real-out["middle_penalty"]*sum(q)-1.e-12
    div = 0.
    for h in np.eye(3)*1.e-5:
        div += np.sum(h*(ts.rhs(a+h,l,c,r)-ts.rhs(a-h,l,c,r))).real/2.e-10
        div += np.sum(h*(ts.rhs(a+1j*h,l,c,r)-ts.rhs(a-1j*h,l,c,r))).imag/2.e-10
    expected = 2*(l.real.sum()+out["half_divergence_gradient"]@q)
    np.testing.assert_allclose(div, expected, atol=3.e-9)


def test_coordinate_divisors_at_complex_growth():
    l, c, r = sample()
    a = np.array([-.2+.1j, .04+.7j, -.05+.1j])
    h = 2.e-5
    def correction(t):
        return ts.coordinate_change(a*np.exp(t*l), l, c, r)
    derivative = (correction(h)-correction(-h))/(2*h)
    cubic = ts.rhs(a, l, c, r)-l*a
    np.testing.assert_allclose(derivative-l*correction(0.), cubic, atol=2.e-9)


def test_uncoupled_and_modulated_cycles():
    z = ts.CARRIERS+np.array([.02, 0, 0])+.01j
    c = -np.eye(3)
    result = ts.assess(z, c, np.zeros(3))
    json.dumps(result, allow_nan=False)
    base = result["running"]
    np.testing.assert_allclose(base["period"], 2*np.pi/.02)
    np.testing.assert_allclose(base["multipliers"], np.repeat(np.exp(-2*np.pi), 3), rtol=1.e-6)
    np.testing.assert_allclose(result["averaged"][-1]["averaged_coordinate_ratios"], [.5]*3)
    coupled = ts.assess(z, c, np.array([.008+.004j, -.002+.003j, .006]))
    assert not coupled["averaged"][-1]["constant_running_amplitudes_possible"]
    assert coupled["running"]["status"] == "formal cycle"
    assert max(coupled["running"]["multipliers"]) < 1.
    assert coupled["running"]["sampled_minimum"][0] < .1 < coupled["running"]["sampled_maximum"][0]
    assert not coupled["finite_amplitude_validated"]


def test_locked_and_transverse_instability():
    z = ts.CARRIERS+.01j
    c = -np.eye(3)
    rows = ts.assess(z, c, np.full(3, .1))["locked"]
    stable = [row for row in rows if row["maximum_exponent"] < 0]
    np.testing.assert_allclose(stable[0]["amplitudes"], np.repeat(np.sqrt(.01/.9), 3))
    c[:2, 2] = -1.5
    pair = ts._balances(-1j*(z-ts.CARRIERS), c, np.ones(3))[2]
    assert pair["averaged_max_exponent"] < 0 < pair["retained_max_exponent"]
    with pytest.raises(ValueError):
        ts.assess(z, np.zeros(3), np.ones(3))


def test_tiny_forced_mode_and_secondary_locks():
    # Modes 0 and 2 settle independently to 0.1. In their fixed phase
    # the outer component x satisfies (0.01*(1-k)-x*x)*x+1e-6=0.
    c = -np.eye(3)
    r = np.array([0., .001, 0.])
    for k in (10., .8):
        c[1, 2] = -k
        out = ts.assess(ts.CARRIERS+.01j, c, r)
        locks = out["locked"]
        roots = np.roots([1., 0., .01*(k-1.), -1.e-6])
        expected = np.sort(roots[np.isreal(roots)].real)
        solved = np.sort([a["amplitudes"][1]*np.cos(a["phase"]) for a in locks])
        np.testing.assert_allclose(solved, expected, rtol=1.e-7)
        assert len([a for a in locks if a["maximum_exponent"] < 0]) == 1
        assert max(a["residual"] for a in locks) < 1.e-10
        if k == 10.:
            assert solved[0] < 1.2e-5
            assert not out["averaged"][-1]["positive"]
        else:
            assert len(locks) == 3
