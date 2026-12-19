"""Stationarity, independent mode attenuation and the support needed for a moment."""
from math import exp

import pytest
import sympy as sp

from bhsm.systems.detached_surface import separation_test, support_floor


def test_vector_collar_and_upper_radial_obstruction():
    x, theta = sp.symbols("x theta", positive=True)
    a = sp.Function("a")(x)
    D = sp.Function("D")(x)
    # q A_phi = a(x) sin(theta)/x. Spin mixing sees curl(q A / D).
    radial = 2*a*sp.cos(theta)/(D*x*x)
    polar = -sp.diff(a/D, x)*sp.sin(theta)/x
    transverse = radial*sp.sin(theta)+polar*sp.cos(theta)
    check = -x*sp.sin(theta)*sp.cos(theta)*sp.diff(a/(D*x*x), x)
    assert sp.simplify(transverse-check) == 0
    compact = (1-x*x)**2
    assert sp.diff(compact, x, 2).subs(x, 1) == 8
    p = compact**2
    required = sp.simplify(-x*sp.diff(p, x)/(2*p))
    assert sp.simplify(required-4*x*x/(1-x*x)) == 0
    assert sp.simplify(sp.diff(required/x**2, x)-8*x/(1-x*x)**2) == 0
    C = sp.Symbol("C", positive=True)
    assert sp.simplify(-sp.diff(C*x**2, x, 2)+2*C) == 0
    gaussian = sp.exp(-C*x*x)
    assert sp.simplify(-x*gaussian.diff(x)/(2*gaussian)-C*x*x) == 0


def test_saddle_by_full_second_variation():
    x, y, z = v = sp.symbols("x y z", real=True)
    E = 0
    for scale, coefficient in ((1, -1), (2, sp.Rational(1, 2))):
        for j in range(3):
            a = 2*sp.pi*j/3
            E += coefficient*sp.cos(scale*(x*sp.cos(a)+y*sp.sin(a)))*sp.exp(-scale*(z-1))/3
    site = {x: 0, y: 0, z: 1}
    assert all(E.diff(k).subs(site) == 0 for k in v)
    assert sp.hessian(E, v).subs(site) == sp.diag(-sp.S.Half, -sp.S.Half, 1)
    assert sp.simplify(sum(E.diff(k, 2) for k in v)) == 0
    assert separation_test(1, 1, (.5*exp(2), 2), (-exp(1), 1)) == pytest.approx((-.5, 0, 1, -1))


def test_gap_force_and_contact():
    energy, force, normal, trace = separation_test(.7, .8, (0., 2.), (-1., 1.))
    assert force == pytest.approx(.8*energy)
    assert normal < 0 < trace and force < 0  # one-sided contact can provide the reaction
    with pytest.raises(ValueError):
        separation_test(0, 1, (0., 1.), (1., 1.))


def test_moment_support_sharp_kinematic_case():
    # D = 1 and lower block proportional to (x sigma_y - y sigma_x) upper.
    # Unit upper measure at two radii, used only for the Cauchy inequality.
    radii, weights, c = (.4, 2.), (.75, .25), -.1
    I = sum(w*r*r for w, r in zip(weights, radii))
    norm = sum(w*(c*r)**2 for w, r in zip(weights, radii))
    mu = sum(w*r*(c*r) for w, r in zip(weights, radii))
    assert support_floor(mu, I) == pytest.approx(norm)
    with pytest.raises(ValueError):
        support_floor(1., 0.)
