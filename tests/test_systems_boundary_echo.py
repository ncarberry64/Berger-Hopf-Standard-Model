"""Controls for a closed, two-sided meridian with no replacement of the passing sky."""
import json
from math import pi
from pathlib import Path

import numpy as np
import pytest

from bhsm.systems import boundary_echo as echo
from bhsm.systems.boundary_faces import reflect
from bhsm.systems.transfer_rays import stationary


@pytest.fixture(scope="module")
def sky():
    p = Path(__file__).resolve().parents[1]/"artifacts/systems/electron.json"
    return stationary(json.loads(p.read_bytes()))


def test_closed_impulse(sky):
    data = echo.audit(*sky)
    assert data["static_impulses"] == [-10, 10]
    assert data["first_torque"] == pytest.approx(-5/pi)
    assert not data["open_bath"] and not data["full_recovery_derived"]
    assert data["initial_even_drag"] == pytest.approx(297.77343630456)


def test_alternate_incidence():
    # Free flight is a great circle in the ambient four coordinates.
    position = np.array([.6, 0., .8, 0.])
    direction = np.array([.4, .5, -.3, np.sqrt(.5)])
    original = direction.copy()
    t = np.linspace(0, 2*pi, 257)
    for _ in range(2):
        r = position[0]
        energy, p = reflect(r*r, 1., r*direction[1], 0.)
        assert energy == 1
        direction[1] = p/r
        path = position*np.cos(t[:, None])+direction*np.sin(t[:, None])
        assert path[128, 0] < 0
        assert np.min(abs(path[1:-1, 1][np.arange(1, 256) != 128])) > .01
        np.testing.assert_allclose(path[-1], position, atol=1.e-14)
    np.testing.assert_allclose(direction, original)


def test_even_drag_and_first_echo_from_exact_doppler_map(sky):
    flux, gamma = sky
    nodes, weights = np.polynomial.legendre.leggauss(28)
    r = (1+nodes)[:, None, None]/2
    x = (1+nodes)[None, :, None]/2
    v = np.sqrt((1-r*r)*(1-x*x))*np.cos(np.pi*np.arange(48)/24)
    u = r*x
    w = weights[:, None, None]*r*weights[None, :, None]/(2*48*pi)

    def even(a, b):
        return 1.5/gamma-(flux.signed(a, b)+flux.signed(-a, b))/2

    def incident(omega):
        return np.sum(w*(x-omega*r)**2*even(u, v)/(1-omega**2*r*r))

    def returned(omega):
        # Apply the inverse reflection to an outgoing unit energy ray.
        p = u-2*(u-r*r*omega)/(1-r*r*omega**2)
        e = 1+omega*(p-u)
        return np.sum(w*x*x*even(p/e, v/e)/e**4)

    h = 1.e-6
    _, drag, delay = echo.coefficients(*sky, 28)
    assert -(incident(h)-incident(-h))/(2*h) == pytest.approx(drag, rel=1.e-8)
    assert (returned(h)-returned(-h))/(2*h) == pytest.approx(delay, rel=1.e-8)


def test_work_of_delayed_drives():
    speed = np.random.default_rng(17).normal(size=(9, 64))
    torque = echo.response(speed, 1.)
    alt = (-1.)**np.arange(len(speed))
    assert -np.sum(speed*torque) == pytest.approx(np.sum((alt@speed)**2))
    assert echo.response([1., 0., 0., 0.], 1.).tolist() == [-1., 2., -2., 2.]


def test_impulse_bound_for_a_rotating_face():
    omega, energy, p = .24, 1., .56
    conserved = energy-omega*p
    first = p
    rng = np.random.default_rng(11)
    for _ in range(64):
        # Any admissible hit positions obey the same bound, independent of return times.
        y = rng.uniform((p/energy)**2, 1.)
        energy, p = reflect(y, energy, p, omega)
        assert energy-omega*p == pytest.approx(conserved)
        assert abs(p-first) <= 2*conserved/(1-omega**2)
