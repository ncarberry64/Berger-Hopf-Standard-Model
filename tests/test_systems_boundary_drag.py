"""Checks of local momentum, energy transfer and recoil at one moving meridian."""
import json
from pathlib import Path

import numpy as np
import pytest
from scipy.integrate import quad

from bhsm.systems import boundary_drag as drag, transfer_rays


@pytest.fixture(scope="module")
def inputs():
    p = Path(__file__).resolve().parents[1]/"artifacts/systems/electron.json"
    return transfer_rays.stationary(json.loads(p.read_bytes()))


def test_control_isotropic():
    class Isotropic:
        @staticmethod
        def signed(u, v):
            return np.zeros_like(u+v)
    y = np.array([.04, .38, .72, .999])
    for omega in [-.53, 0., .53]:
        force = drag.local(Isotropic(), 1.5, y, omega)[0]
        speed = np.sqrt(y)*omega
        target = -speed*(1+speed**2/3)/(np.pi*(1-speed**2))
        np.testing.assert_allclose(force, target, atol=2.e-14)


def test_static_and_relative_motion(inputs):
    flux, gamma = inputs
    for y in [.02, .43, .76, .98]:
        first = quad(lambda s: s**3*flux.odd(y*s*s), 0., 1., epsabs=1.e-10)[0]
        assert drag.local(flux, gamma, y, 0.)[0, 0] == pytest.approx(-np.sqrt(y)*first/np.pi)
    for omega in [-.23, -.04, .05, .15]:
        h = 2.e-6
        t, slope, incoming, outgoing = drag.integrated(flux, gamma, omega)
        direct = (drag.integrated(flux, gamma, omega+h)[0]
                  -drag.integrated(flux, gamma, omega-h)[0])/(2*h)
        assert slope == pytest.approx(direct, rel=1.e-8)
        assert (omega-drag.terminal(flux, gamma))*t < 0
        assert incoming-outgoing == pytest.approx(omega*t, abs=1.e-10)


def test_angular_flux(inputs):
    flux, gamma = inputs
    row = drag.audit(flux, gamma)
    assert abs(row["omega"]+.00534498578) < 1.e-10
    assert row["physical_prediction"] is row["closed_recovery_proved"] is False
    assert row["incident"] == pytest.approx(row["outgoing"])
    # Direct integration of the upper region must close the lower transport budget.
    y0 = row["torque_zero_y"]
    x, w = np.polynomial.legendre.leggauss(28)
    y = (1+y0+(1-y0)*x)/2
    force, _, inc, out = drag.local(flux, gamma, y, row["omega"])
    assert (1-y0)*(w@force)/2 == pytest.approx(-row["transport"])
    assert (1-y0)*(w@(inc-out))/2 == pytest.approx(-row["transport_power"])


def test_return_intersection(inputs):
    flux, gamma = inputs
    omega = drag.terminal(flux, gamma)
    y = .6
    v = np.sqrt(y)*omega
    s = 1.5*v
    assert 2*v/(1+v*v) < s < v
    out = (2*v-(1+v*v)*s)/(1-2*v*s+v*v)
    assert v < out < 0
    times = np.linspace(0, np.pi, 201)
    # Zero initial radial velocity. The lifted relative angle starts positive
    # and is negative by the end of a radial return.
    z = np.sqrt(y)*np.cos(times)+1j*out*np.sin(times)
    relative = np.unwrap(np.angle(z))-omega*times
    assert relative[1] > 0 > relative[-1]
    part = drag.integrated(flux, gamma, omega, subset=True)[2]
    all_rays = drag.integrated(flux, gamma, omega)[2]
    assert 4.77e-6 < part/all_rays < 4.78e-6
