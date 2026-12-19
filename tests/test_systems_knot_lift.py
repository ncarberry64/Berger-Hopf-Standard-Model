"""Gauge, compactification, deformation and helicity tests for the two lifts."""
from fractions import Fraction as Q
import json
from math import pi

import numpy as np
import pytest
from scipy.integrate import quad
import sympy as sp

from bhsm.systems import knot_lift as kl

x, y, z = coords = sp.symbols("x y z", real=True)
d = 1+x*x+y*y+z*z
sigma = sp.Matrix([[z, x-sp.I*y], [x+sp.I*y, -z]])
pauli = [sigma.diff(p) for p in coords]


def curl(a):
    return sp.Matrix([a[k].diff(coords[j])-a[j].diff(coords[k]) for j, k in
                      [(1, 2), (2, 0), (0, 1)]]).applyfunc(sp.factor)


def assert_zero(a):
    assert a.applyfunc(sp.factor) == sp.zeros(*a.shape)


@pytest.mark.parametrize("hand,spin", [(1, 1), (1, -1), (-1, 1), (-1, -1)])
def test_two_line_connections_and_charge_direction(hand, spin):
    u, w = kl.lifts(coords, hand)
    assert_zero(u.H*u-sp.eye(2))
    assert_zero(w-u**2)
    assert sp.factor(w.det()-1) == 0
    axis = 0 if spin > 0 else 1
    data = kl.profile(coords, 0, hand, spin)
    for v, key in [(u[:, axis], "berry"), (w[:, axis], "hopf")]:
        assert_zero((-sp.I*v.H*v.jacobian(coords)).T-data[key])
    zeta = u[:, axis]
    assert_zero(sp.Matrix([(zeta.H*m*zeta)[0] for m in pauli])-data["axis"])
    eta = (w[:, 0].H*pauli[2]*w[:, 0])[0]
    assert sp.factor(eta-data["eta"]) == 0
    assert_zero(curl(data["hopf"])*3/2-data["qB"])
    assert sp.factor(data["berry"].dot(curl(data["berry"]))-2*hand/d**2) == 0


def test_compactification_and_gauge_boundary():
    u, w = kl.lifts(coords)
    positive_infinity = lambda a: a.applyfunc(lambda entry: sp.limit(entry, z, sp.oo))
    zray = positive_infinity(u.subs({x: 0, y: 0}))
    xray = positive_infinity(u.subs({x: z, y: 0, z: 0}, simultaneous=True))
    # Even the spin lines disagree, so this cannot be fixed by rephasing.
    assert (zray[:, 0].H*xray[:, 0])[0] == 0
    r2 = x*x+y*y+z*z
    inverted = w.subs({a: a/r2 for a in coords}, simultaneous=True).applyfunc(sp.factor)
    assert inverted.subs({x: 0, y: 0, z: 0}) == -sp.eye(2)
    # Nonconstant angular boundary phase, excluded on the compact chart.
    p = sp.Matrix(coords)
    a = kl.profile(coords)["berry"]
    flux = sp.factor(p.dot(curl(a)))
    t, R = sp.symbols("t R", real=True, positive=True)
    angular = sp.factor(flux.subs({x: R*sp.sqrt(1-t*t), y: 0, z: R*t}))
    phase = R*t/sp.sqrt(1+R*R)
    boundary = sp.limit(R*angular*phase, R, sp.oo)
    assert sp.integrate(boundary, (t, -1, 1))/(2*sp.pi) == 2/(3*sp.pi)


def test_projection_is_equivariant_but_squaring_is_not():
    u, w = kl.lifts(coords)
    psi = u[:, 0]/d
    site = {x: sp.Rational(1, 2), y: -2, z: 1}
    p, dp = psi.subs(site), psi.jacobian(coords).subs(site)
    chi = (x*y+z)/d
    grad = sp.Matrix([chi.diff(a).subs(site) for a in coords])
    a, qA, div = kl.project(p, dp)
    b, qB, div2 = kl.project(sp.I*p, sp.I*dp-p*grad.T)
    assert_zero(b-a-grad)
    assert_zero(qB-qA-grad)
    assert div == div2 == 0
    # Constant rephasing by i leaves d chi zero but changes the squared lift.
    rotated = u*sp.diag(sp.I, -sp.I)
    v = (rotated**2)[:, 0]
    beta = (-sp.I*v.H*v.jacobian(coords)).T
    usual = (-sp.I*w[:, 0].H*w[:, 0].jacobian(coords)).T
    assert (beta-usual).subs({x: 1, y: 0, z: 0}).applyfunc(sp.simplify) != sp.zeros(3, 1)
    _, _, incompatible = kl.project([1, 0], [[0, 0, 1], [0, 0, 0]])
    assert incompatible == 2
    with pytest.raises(ValueError):
        kl.project([0, 0], sp.zeros(2, 3))


@pytest.mark.parametrize("hand,spin", [(1, 1), (-1, -1)])
def test_basic_dressing_weyl_helicity_and_tail(hand, spin):
    u, _ = kl.lifts(coords, hand)
    t = sp.symbols("t", real=True)
    a = kl.profile(coords, t, hand, spin)
    eta, n, K = [a[key] for key in ("eta", "axis", "K")]
    assert sp.factor(n.dot(sp.Matrix([eta.diff(p) for p in coords]))) == 0
    assert_zero(curl(K)-32*eta*n/d**2)
    assert sp.factor(K.dot(curl(K))) == 0
    assert_zero(curl(a["qA"])-a["qB"])
    assert sp.factor(a["qA"].dot(a["qB"])-12*hand*(3+8*t*eta)/d**3) == 0
    # Remove the common exponential before applying the Dirac operator.
    psi = u[:, 0 if spin == 1 else 1]/d
    direct = sum((m*(-sp.I*(psi.diff(p)+t*eta.diff(p)*psi)-ai*psi)
                  for m, p, ai in zip(pauli, coords, a["qA"])), sp.zeros(2, 1))
    assert_zero(direct)
    assert sp.factor(a["qB"].dot(a["qB"])-16*(3+8*t*eta)**2/d**4) == 0
    # |eta| <= 1, since d²-4(x²+y²)=(r²-1)²+4z².
    assert sp.factor(d*d-4*(x*x+y*y)-((d-2)**2+4*z*z)) == 0


def test_deformed_integrals_by_independent_cylindrical_angles():
    # Radial-in-angle quadrature in stereographic coordinates r=tan(theta).
    angles, weights = np.polynomial.legendre.leggauss(7)
    def direct(power, f):
        def ring(theta):
            r = np.tan(theta)
            sq = 1+r*r
            eta = 1-8*r*r*(1-angles**2)/sq**2
            return 2/pi*r*r*sq*(2/sq)**power*weights.dot(f(eta))
        return quad(ring, 0, pi/2, epsabs=1e-12)[0]
    for t in (Q(-1, 2), Q(-3, 8), Q(1, 4), Q(3, 8), Q(1, 2)):
        def strength(eta):
            return 3+8*float(t)*eta
        row = kl.invariants(t)
        energy = direct(4, lambda eta: strength(eta)**2/2)
        assert float(Q(row["energy_times_Lq2_over_Zpi2"])) == pytest.approx(energy)
        assert direct(3, lambda eta: 3*strength(eta)/8) == pytest.approx(9/4)
        assert row["nowhere_zero_on_round_slice"] == (abs(t) < Q(3, 8))
        assert row["field_direction_reverses_across_null"] == (abs(t) > Q(3, 8))
    assert kl.moment(3, 1) == kl.moment(4, 1) == 0
    assert kl.moment(4, 2) == Q(2, 3)


def test_scope_and_replay():
    record = kl.audit()
    assert json.dumps(record, sort_keys=True) == json.dumps(kl.audit(), sort_keys=True)
    assert not any(record[k] for k in ("charge_derived", "global_parent_axis_selected",
                                        "self_support_derived", "physical_moment_derived",
                                        "physical_prediction"))
    assert kl.invariants("1/4", -1)["qA_helicity_over_4pi2"] == "-9/4"
    with pytest.raises(ValueError):
        kl.invariants(.25)
    with pytest.raises(ValueError):
        kl.lifts([0, 1, 2], 0)
