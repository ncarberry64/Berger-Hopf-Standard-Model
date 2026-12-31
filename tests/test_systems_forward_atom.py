"""Independent flight, angular, pressure and energy checks for a neutral cap."""
import json
from math import cos, pi, sin
from pathlib import Path

import numpy as np
import pytest
from scipy.optimize import brentq
from scipy.special import eval_legendre, roots_legendre

from bhsm.systems import forward_atom as a
from bhsm.systems.sm_surface_response import volume_ratio


def test_chord_on_each_side_from_exact_geodesic():
    for x in (.03, .6, 1.45, pi/2):
        r, c = sin(x), cos(x)
        start = np.array([c, r, 0., 0.])
        normal = np.array([-r, c, 0., 0.])
        mu = np.linspace(.03, 1., 39)
        lengths = []
        for outside in (True, False):
            d, theta = a.chord(x, mu, outside)
            lengths.append(d)
            velocity = np.outer(mu if outside else -mu, normal)
            velocity[:, 2] = np.sqrt(1-mu**2)
            final = np.outer(np.cos(r*d), start)+np.sin(r*d)[:, None]*velocity
            np.testing.assert_allclose(final[:, 0], c, atol=1.e-14)
            np.testing.assert_allclose(final[:, 1]/r, np.cos(theta), atol=1.e-13)
            tangent = -np.outer(np.sin(r*d), start)+np.cos(r*d)[:, None]*velocity
            n = final.copy()
            n[:, 0] = -r
            n[:, 1:] *= c/r
            np.testing.assert_allclose((n*tangent).sum(axis=1), -mu if outside else mu, atol=1.e-13)
        np.testing.assert_allclose(r*sum(lengths), 2*pi)


def test_accessible_fraction_on_both_sides():
    x, w = roots_legendre(160)
    mu = (1+x)/2
    for angle in (.15, .6, pi/3, 1.45, pi/2):
        s = sin(angle)
        area = 4*pi*s*s
        cap = 2*pi*(angle-s*cos(angle))
        volume = []
        for outside in (False, True):
            d = a.chord(angle, mu, outside)[0]
            hit = area*s*(w@(mu*d))/4
            volume.append(hit)
            assert a.slow(angle, outside)+1.e-10 >= 4*area*s/(3*hit)
        np.testing.assert_allclose(volume[0], cap, atol=1.e-12)
        np.testing.assert_allclose(sum(volume)/(2*pi*pi), s*s, atol=1.e-12)
        if angle < pi/2:
            assert volume[1] < 2*pi*pi-cap


def test_moving_reflection_immediate_pressure_and_sky():
    g, w = roots_legendre(64)
    mu = (1+g)/2
    h = 1.e-6
    # Relative flux times normal momentum lost by each ray in the laboratory.
    def pressure(v):
        inc = v+(1-v)*mu
        return 3*(1-v)*w@((inc-v)**2)/(2*(1-v*v))
    np.testing.assert_allclose(pressure(0.), 1.)
    np.testing.assert_allclose((pressure(h)-pressure(-h))/(2*h), -3., atol=1.e-8)
    def ratio(v):
        return (1-2*v*mu+v*v)/(1-v*v)
    np.testing.assert_allclose((ratio(h)**4-ratio(-h)**4)/(2*h), -8*mu, atol=2.e-9)


def test_angular_projection_and_multiple_returns():
    alpha = np.linspace(0., 2*pi, 174)
    for ell in range(10):
        m, b = a.weights(ell)
        np.testing.assert_allclose(np.exp(1j*np.outer(alpha, m))@b,
                                   eval_legendre(ell, np.cos(alpha)), atol=2.e-14)
    # Sum the actual Legendre return sequence. omitting grazing paths below .002
    # is unnecessary because their full tail is suppressed by the flux factor.
    t, weights = roots_legendre(210)
    mu = .5*(1+t)
    z = 1.5+.7j
    steps = np.arange(1, 601)
    for outside in (False, True):
        d, theta = a.chord(.64, mu, outside)
        lag = np.exp(-z*np.outer(d, steps))
        phase = np.cos(np.outer(theta, steps))
        for ell in (0, 1, 2, 3, 4):
            value = 3+12*(weights*mu**3)@(lag*eval_legendre(ell, phase)).sum(axis=1)
            np.testing.assert_allclose(value, a.impedance(.64, ell, z, outside), atol=2.e-8, rtol=0.)


def test_radial_memory_and_redistribution_bound():
    for x in (0., .1, .4, .9, 1.45):
        ci = a.slow(x)
        assert ci+1.e-12 >= (4/3)*volume_ratio(x)
        if x > 0:
            assert ci > (4/3)*volume_ratio(x)
        eps = 2.e-6
        assert abs(eps*a.impedance(x, 0, eps)-ci) < 1.e-10
    assert abs(a.slow(0)-4) < 2.e-13 and a.slow(0, True) == 0.
    assert a.impedance(0., 3, 1.+1j, True) == 3


def test_equator_locks_antipodal_returns():
    z = .3+1.4j
    for ell in range(6):
        assert a.retained(pi/2, ell) == (ell % 2 == 0)
        exact = 3*np.tanh(pi*z/2)**(1 if ell % 2 else -1)
        for outside in (True, False):
            assert abs(a.impedance(pi/2, ell, z, outside)-exact) < 1.e-11
        assert abs(a.retained(pi/2-1.e-5, ell)-eval_legendre(ell, 0.)**2) < 1.e-14
    assert abs(a.equilibrium(pi/2, 1.)["radial_exterior_threshold"]-pi/6) < 1.e-9


def test_residual_passivity_and_radial_growth():
    for x in (0., .8, 1.45, pi/2):
        for outside in (False, True):
            for z in (.1+1j, .2+3j, .6, .75-2.5j):
                for ell in range(5):
                    value = a.impedance(x, ell, z, outside)-a.retained(x, ell)*a.slow(x, outside)/z
                    assert value.real > 0
    # Uniform pressure below the threshold on a hemisphere.
    def dynamics(z):
        return z*z-2+(.4+.4)*z*a.impedance(pi/2, 0, z).real
    root = brentq(dynamics, .0001, 2.)
    assert root > 0 and abs(dynamics(root)) < 1.e-10


def test_incident_quadrupole_causes_aspherical_response():
    t, w = roots_legendre(32)
    mu = .5*(1+t)
    azimuth = np.arange(32)*2*pi/32
    for c in np.linspace(-1, 1, 21):
        angle = c*mu[:, None]+np.outer(np.sqrt((1-c*c)*(1-mu**2)), np.cos(azimuth))
        gain = 1.5*(w*mu**2)@eval_legendre(2, angle).mean(axis=1)
        for b in (.25, 1., 5.):
            k = a.equilibrium(0., b)["stiffness"][2]
            np.testing.assert_allclose(-gain*b/k, a.anisotropy(b)*eval_legendre(2, c), atol=2.e-13)
    assert abs(a.anisotropy(1.e12)+.4) < 1.e-10


def test_control_boundaries_and_inputs():
    with pytest.raises(ValueError):
        a.chord(1.6, .5)
    with pytest.raises(ValueError):
        a.impedance(.5, 2, -.5)
    with pytest.raises(ValueError):
        a.equilibrium(0., -1.)
    base = Path(__file__).resolve().parents[1]/"artifacts"/"systems"
    def load(name):
        return json.loads((base/(name+".json")).read_bytes())
    assert load("baseline")["results"]["matter"]["material"]["hydrogen"] == "0"
    report = a.audit(load("electron"), load("particle_identity"), load("particle_identity_history"))
    assert not report["physical_prediction"] and not report["atomic_radius_derived"]
    assert report["controls"][1]["stiffness"] == [10., 0., 7., 10., 19.6875]
    assert max(row["error"] for row in report["impedance"]) < 1.e-9
