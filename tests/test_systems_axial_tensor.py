import json
from pathlib import Path

import numpy as np
import pytest
from scipy.integrate import solve_ivp
from scipy.special import roots_legendre

from bhsm.systems import axial_tensor as at


def saved(name):
    return json.loads((Path(__file__).resolve().parents[1]/"artifacts"/"systems"/
                       (name+".json")).read_text(encoding="utf8"))


def test_tracefree_curvature_and_inertia():
    # Slice Ricci scalar of the deformed unit orbit in principal axes.
    D = np.array([[.4, -.1, .3], [-.1, -.6, .7], [.3, .7, .2]])
    eigen = np.linalg.eigvalsh(D)

    def curvature(q):
        lengths = np.exp(2*q*eigen)
        return 2*((lengths.sum())**2-2*lengths@lengths)/np.prod(lengths)

    step = .0002
    value = (curvature(step)+curvature(-step)-12)/(2*step**2)
    assert value == pytest.approx(-8*np.trace(D@D), rel=2.e-7)
    assert at.inertia(1.23) == pytest.approx(3*1.23*at.CAP/32)


def test_shear_parity_and_first_derivative():
    t, w = roots_legendre(161)
    rho = np.arccos(t)
    s, weight = at.polar(np.minimum(rho, np.pi-rho))
    d, field, grad = at.modes(t, w/2, weight, 12)
    signs = (-1.)**np.arange(len(d))
    np.testing.assert_allclose(field[::-1], signs*field, atol=5.e-11)
    np.testing.assert_allclose(grad[::-1], -signs*grad, atol=5.e-11)
    # Weak differentiation against smooth test monomials, using the full interval.
    for n in range(4, 8):
        weak = (w*s**5*t**n)@grad+(w*(6*s**4*t**(n+1)-n*s**6*t**(n-1)))@field
        assert np.max(abs(weak[:4])) < 1.e-9
    with pytest.raises(ValueError):
        at.modes(t, w/2, weight, 500)


def test_direct_odd_rayleigh_and_bounds():
    t, w = roots_legendre(240)
    rho = (t+1)*np.pi/4
    s, c = np.sin(rho), np.cos(rho)
    weight = 1-(1-2*(rho-s*c)/np.pi)**2
    numerator = (w*s**3*weight)@((s*(3*c*c-1))**2+8*s*s*c*c)
    denominator = (w*s**3*weight)@((s*s*c)**2)
    low, high = at.first_odd_bounds()
    assert float(high) == pytest.approx(numerator/denominator, abs=1.e-11)
    assert str(high) == "17752797/928079"
    assert low < at.spectrum(16, 129)[1] < high


def test_first_odd_by_shooting():
    # Divide out the regular pole power and shoot to the equatorial zero.
    a = at.ALPHA
    d = at.spectrum(24, 137)[1]
    start = .001

    def ode(rho, state):
        f, v = state
        cot = np.cos(rho)/np.sin(rho)
        tail = 2*(rho-np.sin(rho)*np.cos(rho))/np.pi
        if rho < .05:
            # Series for (rho - sin(rho) cos(rho))/rho^3 avoids cancellation.
            h = rho**2
            c = 2/3+h*(-2/15+h*(4/315-2*h/2835))
            cp = rho*(-4/15+h*(16/315-4*h/945))
            log = cp/c+3*(1/rho-cot)-2*np.sin(rho)**2/(np.pi-rho**3*c)
        else:
            log = 8*(1-tail)*np.sin(rho)**2/(np.pi*tail*(2-tail))-3*cot
        return [v, -((6+2*a)*cot+log)*v-(d-a*(a+6)+a*cot*log)*f]

    slope = -start*(d-a*(a+6)+.6*a)/(7+2*a)
    shot = solve_ivp(ode, (start, np.pi/2), [1., slope], method="DOP853",
                     rtol=5.e-11, atol=1.e-12)
    assert shot.success and abs(shot.y[0, -1]) < 2.e-9
    assert np.min(shot.y[0, :-1]) > 0.


def test_constraint_against_local_angular_generator():
    parent = saved("parent_return")
    J, moment, stiffness, low, cost, log = at.momentum_cost(parent)
    radius = at.ZETA*parent["results"]["radial"]["radius"]
    freq, coef, omega, _ = at.contact_profiles(parent)
    t, w = roots_legendre(224)
    rho = (1+t)*np.pi/4
    x = np.sin(rho)
    weight = 1-(1-2*(rho-x*np.cos(rho))/np.pi)**2
    wave = np.sin(np.outer(rho, freq))@coef
    angular = omega*x*weight*(wave**2).sum(axis=1)
    reverse = J*15/(2*np.pi)*x*x*weight**2
    dr = np.pi*w/4
    assert abs(dr@(angular-reverse)) < 1.e-11
    assert (dr*np.cos(rho)**2)@(angular-reverse) == pytest.approx(moment, abs=1.e-12)
    # Legendre-dual shift trial b=A*cos^2(rho) on the fixed charge.
    A = -8*moment/(at.inertia(radius)*stiffness)
    H = -(dr@(A*np.cos(rho)**2*(angular-reverse)) +
          at.inertia(radius)/16*dr@(weight*x**5*(A*np.sin(2*rho))**2))
    assert H == pytest.approx(low, abs=1.e-12)
    assert cost > low > .001
    assert log == pytest.approx(.11834, abs=1.e-5)


def test_pole_slope_and_constraint_scaling():
    parent = saved("parent_return")
    radius = at.ZETA*parent["results"]["radial"]["radius"]
    freq, coef, omega, J = at.contact_profiles(parent)
    log = at.momentum_cost(parent)[-1]
    # Rescale by rho^6 before integrating near a tip. The carrier is cubic there.
    t, w = roots_legendre(40)
    for end in (.005, .001):
        rho = (1+t)*end/2
        s, weight = at.polar(rho)
        wave = np.sin(np.outer(rho, freq))@coef
        total = omega*s*weight*(wave**2).sum(axis=1)-J*15/(2*np.pi)*weight**2*s**2
        integral = end*(w@total)/2
        x, lam = at.polar(end)
        coefficient = 8*end*integral/(at.inertia(radius)*x**5*lam)
        assert coefficient == pytest.approx(log, rel=5*end**2)


def test_results_are_conditional():
    data = at.audit(saved("depth_response"), saved("parent_return"), saved("coupled"))
    assert not data["physical_prediction"]
    assert not data["full_constraints_solved"]
    assert not data["shift"]["smooth_tip"]
    assert data["shift"]["cost_over_larger_impulse"] > 2.7
    assert not data["free_odd_resonance_at_first_or_second_harmonic"]
