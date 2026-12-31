"""Direct reflection, route acceptance and angular impulse checks for two meridians."""
import json
from pathlib import Path

import numpy as np
import pytest
from scipy.integrate import quad

from bhsm.systems import boundary_faces as faces
from bhsm.systems.transfer_rays import stationary


@pytest.fixture(scope="module")
def population():
    p = Path(__file__).resolve().parents[1]/"artifacts/systems/electron.json"
    return stationary(json.loads(p.read_bytes()))


def test_moving_face():
    y, e, p, omega = .4, 2., .6, -.7
    a, b = faces.reflect(y, e, p, omega)
    assert a-omega*b == pytest.approx(e-omega*p)
    assert a*a-b*b/y == pytest.approx(e*e-p*p/y)
    assert b-a*y*omega == pytest.approx(-(p-e*y*omega))
    assert faces.reflect(y, a, b, omega) == pytest.approx((e, p))
    assert faces.reflect(y, 1, y, 1) == pytest.approx((1, y))
    with pytest.raises(ValueError):
        faces.reflect(y, e, p, 2)


@pytest.mark.parametrize("u,v", [(.2, .5), (.51, -.32), (-.07, .54)])
def test_integrated_sweep(u, v):
    a, b = .12, .68
    span = np.sqrt((1-(u+v)**2)*(1-(u-v)**2))
    low = (1+u**2-v**2-span)/2
    turns = np.arcsin(np.sqrt(np.clip((np.array([a, b])-low)/span, 0., 1.)))

    def y(t):
        return low+span*np.sin(t)**2

    phi = quad(lambda t: abs(u)/y(t), *turns)[0]/np.pi
    psi = quad(lambda t: abs(v)/(1-y(t)), *turns)[0]/np.pi
    none, first, second, both = faces.outward(u, v, a, b)
    assert phi == pytest.approx(first+both)
    assert psi == pytest.approx(second+both)
    assert phi*psi == pytest.approx(both)
    assert first+second >= 2*both
    np.testing.assert_allclose(faces.outward(u, v, 0., 1.), .25)
    np.testing.assert_allclose(faces.outward(v, u, 1-b, 1-a), [none, second, first, both])


def test_sky_impulse(population):
    flux, gamma = population
    x, w = np.polynomial.legendre.leggauss(28)
    t = (x+1)/2
    phi = np.pi*np.arange(96)/48
    v = np.sqrt(1-t[:, None]**2)*np.cos(phi)
    # Separate the positive and negative hemispheres before using |v_phi|.
    for y in (.16, .43, .7, .95):
        a, b = np.sqrt(y)*t[:, None], np.sqrt(1-y)*v
        forward = 1.5/gamma-flux.signed(a, b)
        backward = 1.5/gamma-flux.signed(-a, b)
        result = (w*t**2)@np.mean(backward-forward, axis=1)/4
        assert result == pytest.approx(faces.density(flux, y), abs=2.e-12)
    data = faces.audit(flux)
    assert data["angular_change"] == pytest.approx([.556065141, -1.75621982])
    assert data["difference_per_width_above"] > 2
    np.testing.assert_allclose(data["all_open"], [5., -5.], atol=1.e-8)
