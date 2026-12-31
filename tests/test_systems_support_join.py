"""Independent angular-join, inertia, response and free-motion checks."""
import json
from pathlib import Path

import numpy as np
import pytest
from scipy.integrate import quad

from bhsm.systems import support_join as join


def load(key):
    path = Path(__file__).resolve().parents[1]/"artifacts"/"systems"/(key+".json")
    return json.loads(path.read_text(encoding="utf8"))


def unit(i, angle):
    z = np.zeros(4)
    z[0] = np.cos(angle)
    z[i] = np.sin(angle)
    return z


def prod(a, b):
    return np.r_[a[0]*b[0]-a[1:]@b[1:], a[0]*b[1:]+b[0]*a[1:]+np.cross(a[1:], b[1:])]


def inverse(a):
    return a*[1, -1, -1, -1]


def lifted(u, v, x, theta, gamma):
    a = gamma+(1-np.sin(x))/2*theta
    d = gamma-(1+np.sin(x))/2*theta
    return prod(unit(1, -a/2), u), prod(v, prod(inverse(u), prod(unit(1, -d/2), u)))


def test_equivariance_and_horizontal_norm():
    u, v, g = unit(2, .7), unit(3, -.4), unit(1, .17)
    for x in (-1.1, .3):
        pair = lifted(u, v, x, -.42, .51)
        after = lifted(prod(u, g), prod(v, g), x, -.42, .51)
        np.testing.assert_allclose(after, [prod(a, g) for a in pair], atol=1.e-14)
        observed = prod(pair[0], inverse(pair[1]))
        np.testing.assert_allclose(observed, prod(unit(1, .21), prod(u, inverse(v))), atol=1.e-14)
        step = 1.e-5
        plus = np.array(lifted(u, v, x, step, 0.))
        minus = np.array(lifted(u, v, x, -step, 0.))
        d = (plus-minus)/(2*step)
        weights = np.array([1+np.sin(x), 1-np.sin(x)])/2
        assert weights@np.sum(d*d, axis=1) == pytest.approx(np.cos(x)**2/16, abs=1.e-11)
        for e in np.eye(4)[1:]:
            vertical = np.array([prod(q, e) for q in (u, v)])
            assert abs(weights@np.sum(vertical*d, axis=1)) < 1.e-11


def test_lifted_derivatives_and_rigid_symmetry():
    u, v = unit(2, -.22), unit(3, .51)
    x, angle, slope, gamma, rate = .67, .32, -.27, .4, .17
    h = 1.e-4
    delta = .0002

    def mapped(a, b, t=0.):
        return np.array(lifted(a, b, x+t, delta*(angle+slope*t), delta*(gamma+rate*t)))

    a, b = (1+np.sin(x))/2, (1-np.sin(x))/2
    direct = np.array([a, b])@np.sum(((mapped(u, v, h)-mapped(u, v, -h))/(2*h))**2, axis=1)
    for i in range(1, 4):
        plus = mapped(prod(u, unit(i, h)), v)[1]
        minus = mapped(prod(u, unit(i, -h)), v)[1]
        direct += b/(4*a)*np.sum(((plus-minus)/(2*h))**2)
    expected = join.displacements(x, angle, slope, gamma, rate)
    assert direct*4/delta**2 == pytest.approx(expected, rel=1.e-6)
    args = join.rigid_turn(x, angle, 0.)
    assert join.displacements(x, angle, 0., *args) < 1.e-25
    assert join.displacements(x, angle, slope, 0., 0.) == pytest.approx(a*b*(slope*slope+3*angle**2))


def test_bare_inertia():
    r = load("parent_return")["results"]["radial"]["radius"]
    length = 2*r*join.ZETA
    volume = np.pi**4*length**7/2
    x = 7/length**2
    action = quad(lambda y: np.cos(y)**3*(1-((2*y+np.sin(2*y))/np.pi)**2), 0., np.pi/2)[0]

    def lagrangian(q):
        return -r*(volume*action*(q/2+q**4/8)+1/(8*(1+q**3)*volume*action))

    direct = -2*lagrangian(x+1j*1.e-22).imag/(1.e-22*r*r*16*action)
    assert direct == pytest.approx(join.m0(r), rel=2.e-13)
    assert join.inertia(0., r) == pytest.approx(direct)
    assert join.inertia(.3, r) == join.inertia(-.3, r)


@pytest.fixture(scope="module")
def modal():
    parent = load("parent_return")
    return join.spectrum(parent), join.m0(parent["results"]["radial"]["radius"])


def test_no_torque_and_convexity(modal):
    spec, mass = modal
    solution = join.stationary(spec, mass)
    counter = solution["counter"]
    coeff = 8/spec.inertia_clock/spec.lam
    residual = counter/mass+coeff*(spec.load+counter)
    assert np.linalg.norm(residual) < 1.e-16
    delta = .001*np.sin(spec.lam)
    altered = counter+delta
    cost = (altered@altered/mass+coeff@((spec.load+altered)**2))/2
    assert cost-solution["cost"] == pytest.approx(.5*((coeff+1/mass)@(delta*delta)), abs=1.e-15)


def test_free_motion(modal):
    spec, mass = modal
    times = np.array([0., .41-1.e-6, .41, .41+1.e-6])
    current, angle, cost = join.evolution(spec, mass, times)
    np.testing.assert_allclose(current[0], 0., atol=1.e-15)
    np.testing.assert_allclose(cost.sum(axis=1), cost[0, 0], atol=1.e-15)
    expected = -(spec.lam+3)*mass*angle[2]/join.ZETA**2
    np.testing.assert_allclose((current[3]-current[1])/2.e-6, expected, atol=1.e-8)
    shift = 8/spec.inertia_clock/spec.lam*(spec.load+current[2])
    np.testing.assert_allclose((angle[3]-angle[1])/2.e-6, current[2]/mass+shift, atol=1.e-10)


def test_inertia_normalization_controls():
    data = join.audit(*map(load, ("axial_response", "parent_return", "coupled")))
    alt = data["alternatives"]
    assert alt["bare"]["fraction"] > .98 and alt["bare"]["cost"] < .000024
    assert alt["action_rescaled"]["fraction"] < .11 < data["moment_required"]
    assert alt["frozen_weight_absorbed"]["fraction"] < .025
    assert not data["independent_momentum_of_pure_energy"]
    assert not data["physical_normalization_selected"]
    assert not data["recovery_established"]
