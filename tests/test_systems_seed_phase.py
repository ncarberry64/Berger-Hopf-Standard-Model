"""Traveling scalar harmonics, signed angular exchange and the recurrent bound."""
from math import pi

import numpy as np
from scipy.special import roots_legendre

from bhsm.systems import formation_gravity as fg, formation_selection as sel, seed_phase as ph


def test_no_stress_release_reduces_to_standing_wave():
    slopes = np.array([item["release_slope"] for item in fg.modes()])
    a = .5j*slopes/ph.OMEGA
    start = np.column_stack((a, -a))
    times = np.linspace(0., 15., 93)
    for direct, old in zip(ph.wave(times, start), sel.wave(times)):
        np.testing.assert_allclose(direct, old, atol=2.e-14)
    e = np.array([ph.wave(0., row.reshape((2, 2))) for row in np.eye(4)]).T
    assert np.linalg.matrix_rank(e[[0, 1, 3]]) == 3
    np.testing.assert_allclose(e@start.ravel(), [0., 0., 1., 0.], atol=1.e-14)
    diff = abs(ph.paths(times, start))**2-abs(ph.paths(0., start))**2
    np.testing.assert_allclose(diff, sel.changes(times)[[0, 0, 1, 1]].T, atol=2.e-13)


def test_direct_transport_and_constant_single_traveling_wave():
    for a in np.eye(4):
        z = a.reshape((2, 2))
        t = np.linspace(0., 51., 73)
        np.testing.assert_allclose(abs(ph.paths(t, z))**2-abs(ph.paths(0., z))**2, 0., atol=1.e-12)
        assert abs(ph.coordinates(0., z)[2]) > .1
    z = np.array([[.6, .4j], [.3-.8j, -.21+.32j]])
    for t in (.31, 1., 5.1):
        step = 1.e-5
        a = ph.paths(t, z)
        direct = (ph.paths(t+step, z)-ph.paths(t-step, z))/(2*step)
        np.testing.assert_allclose(direct+1j*ph.R*a, 1j*ph.R*ph.wave(t, z)[0], atol=1.e-8)


def test_direct_torque_and_gravity_kinetic_reaction():
    a = np.array([[.6, .4j], [.3-.8j, -.21+.32j]])
    y, w = roots_legendre(9)
    angle = 2*pi*np.arange(11)/11
    z1 = np.sqrt((1+y[:, None, None])/2)*np.exp(1j*angle[None, :, None])
    z2 = np.sqrt((1-y[:, None, None])/2)*np.exp(1j*angle[None, None, :])
    for m, n, poly in ((2, 1, np.sqrt(3)*z1*z1*z2), (1, -2, np.sqrt(3)*z1*z2.conj()**2)):
        for t in (.25, 1., 2.8):
            h, u, _, du = ph.wave(t, a)
            # Sky monopole in optical units divided by the incident intensity.
            rays = 20*(u*poly).real
            def average(f):
                return (w@np.mean(f, axis=(1, 2)))/2
            for k in (m, n):
                torque = -average(rays*(1j*k*h*poly).real)
                kinetic = 4*average((du*poly).real*(1j*k*u*poly).real)
                np.testing.assert_allclose(kinetic, .5*k*ph.coordinates(t, a)[2], atol=1.e-13)
                step = 1.e-5
                change = ph.coordinates(t+step, a)[2]-ph.coordinates(t-step, a)[2]
                np.testing.assert_allclose(torque, -.5*k*change/(2*step), atol=1.e-8)


def test_angular_balance_and_phase_intervals():
    for sign in (-1, 1):
        c = ph.rotation(sign)
        times = c["beat_period"]*(np.arange(2000)+.5)/2000
        for phase, fraction in ((0., 0), (pi/4, .25), (-pi/2, .5), (pi, 1.)):
            a = np.array([[1., 0.], [0., 0.]], complex)
            a[1, int(sign < 0)] = .6*np.exp(1j*phase)
            diff = ph.coordinates(times, a)-ph.coordinates(0., a)
            assert np.mean(ph.projection(diff)[:, 1] > 0) == fraction
            np.testing.assert_allclose(ph.coordinates(c["beat_period"], a),
                                       ph.coordinates(0., a), atol=1.e-13)
        for key in ("zero_initial_scale_ratio", "zero_initial_scale_rate_ratio"):
            a[1, int(sign < 0)] = c[key]
            np.testing.assert_allclose(ph.coordinates(0., a)[2], 0., atol=1.e-13)
    assert ph.rotation(-1)["zero_initial_scale_rate_ratio"] > 0
    assert ph.rotation(1)["zero_initial_scale_rate_ratio"] < 0


def test_signed_angular_projection_and_scope():
    report = ph.audit()
    assert report["max_signed_orbit_error"] < 1.e-11
    assert not report["positive_uniform_increment"]
    assert not report["physical_prediction"]
    assert not report["phase_selected"]
