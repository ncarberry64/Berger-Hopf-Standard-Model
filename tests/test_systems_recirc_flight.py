"""First passage, including the two-hit leg and the inverse-intensity change of variables."""
import json
from pathlib import Path

import numpy as np
import pytest
from scipy.optimize import brentq

from bhsm.systems import recirc_flight as flight, transfer_rays

OMEGA = -.00534498578044


@pytest.fixture(scope="module")
def sky():
    p = Path(__file__).resolve().parents[1]/"artifacts/systems/electron.json"
    return transfer_rays.stationary(json.loads(p.read_bytes()))


@pytest.mark.parametrize("r,x,angle", [
    (.16739, .00259, 1.36234),  # initially ahead, then overtaken, then overtakes again
    (.77111, .00017, .62360),  # initially behind
    (.30784, .00991, 1.97321),  # well past 2 pi
    (.63, -.35, .17), (.37, .6, 1.9), (.5, .7, np.pi/2), (.0002, .42, 1.1),
])
def test_first_positive_half_crossing(r, x, angle):
    w = abs(OMEGA)
    h = np.sqrt(1-r*r)
    vr = np.sqrt(1-x*x)*np.sin(angle)
    v = h*np.sqrt(1-x*x)*np.cos(angle)

    def coordinate(t):
        return (r*np.cos(t)+(h*vr+1j*x)*np.sin(t))*np.exp(-1j*w*t)

    grid = np.linspace(1.e-7, 3*np.pi, 24001)
    values = coordinate(grid).imag
    roots = [brentq(lambda a: coordinate(a).imag, grid[i], grid[i+1])
             for i in np.flatnonzero(values[1:]*values[:-1] < 0)]
    hits = [t for t in roots if coordinate(t).real > 0]
    if r == .16739:
        assert hits[1] < np.pi
    t, y, b = flight.first_hit(r*r, -r*x, v, vr, OMEGA)
    assert t == pytest.approx(hits[0], abs=2.e-12)
    assert y == pytest.approx(coordinate(t).real**2)
    # Reverse the ray and the rotation, keeping the same meridian as the target.
    back = flight.first_hit(y, r*x, -v, -b, w)
    np.testing.assert_allclose(back, [t, r*r, -vr], atol=1.e-10)


def test_static_and_excluded():
    np.testing.assert_allclose(flight.first_hit(.5, .5, .5, 0., 0.), [2*np.pi, .5, 0.])
    for args in [(.5, 0., 0., 1., OMEGA), (0., .5, .5, 0., 0.),
                 (.5, .5*OMEGA, .5, 0., OMEGA), (.5, .5, .5, 0., .4)]:
        with pytest.raises(ValueError):
            flight.first_hit(*args)


def test_independent_forward_reflection(sky):
    row = flight.audit(*sky, OMEGA)
    y, u, v, vr, d, w = flight.cohorts(*sky, OMEGA, 20)
    energy = 1+OMEGA*d
    a, b = (u+d)/energy, v/energy
    np.testing.assert_allclose(energy*(1-OMEGA*a), 1-OMEGA*u)
    t, z, radial = flight.first_hit(y, a, b, vr/energy, OMEGA)
    np.testing.assert_allclose(a*a/z+b*b/(1-z)+radial**2, 1., atol=1.e-9)
    # Direct pushforward of reflected packets, independent of the inverse density.
    next_kick = 2*(a-OMEGA*z)/(1-OMEGA**2*z)
    returned = row["reflected"]
    assert np.sum(w*energy*z*next_kick) == pytest.approx(returned["y_torque"], abs=4.e-5)
    assert np.average(np.cos(2*t), weights=w*energy) == pytest.approx(
        returned["phase_cos_2"], abs=1.e-4)
    assert np.average(t < np.pi, weights=w*energy) == pytest.approx(
        returned["before_pi"], abs=1.e-6)
    assert 4.e-7 < returned["face_torque"] < 6.e-7
    assert returned["face_power"] == pytest.approx(OMEGA*returned["face_torque"], rel=4.e-4)
    assert row["transmitted"]["face_torque"] == 0.
    assert row["transmitted"]["y_torque"] < -.55 < 0. < .55 < returned["y_torque"]
    assert row["physical_prediction"] is False
