"""Connected skin after the saved opposing collision."""
import json

import numpy as np
import pytest
from scipy.special import roots_legendre

from scripts import bhsm_connected_skin as driver
from bhsm.systems.capture_collision import area, profile
from bhsm.systems.connected_skin import disturbance, position, regular
from bhsm.systems.release_front import local, primitive


@pytest.fixture(scope="module")
def record():
    return json.loads((driver.ROOT/driver.OUTPUT).read_bytes())


def test_graph_at_contact_and_later():
    assert area(0., 0.) < 1.e-29
    for time in (0., .01, .45, 1., 2.3, 3., 4.):
        s = np.linspace(-6., 6., 501)
        xs, _ = local(s, time, "through")
        assert np.all(xs[0, (s != 0) | (time != 0)] > 0.)
        assert np.linalg.norm(position(1.e-5, time)-position(-1.e-5, time)) < 2.01e-5


def test_flat_pause_and_final_relaxation():
    assert position(0., 1.5)[1] < -.55
    assert abs(position(0., 1.5)[1]-position(0., 1.25)[1]) < 1.e-13
    np.testing.assert_allclose(local(0., 1.5, "through"), np.eye(2)*[1., 0.], atol=1.e-14)
    for s in (-5., -.5, 0., .03, 8.):
        for t in (4+abs(s), -4-abs(s), 17.):
            np.testing.assert_allclose(position(s, t), [s, 0.], atol=1.e-13)
            np.testing.assert_allclose(local(s, t, "through"), [[1., 0.], [0., 0.]], atol=1.e-14)


def test_conserved_packet_energy_and_flux(record):
    energy = record["results"]["total_disturbance"]
    x, w = roots_legendre(56)
    for t in [0., .2, 2.2, 5., 12.]:
        breaks = sorted({a+b for a in [-t, t] for b in [-4, -2, -1, 0, 1, 2, 4]})
        amounts = np.zeros(2)
        for lo, hi in zip(breaks, breaks[1:]):
            s = (hi+lo+(hi-lo)*x)/2
            density, flux = disturbance(s, t)
            xs, xt = local(s, t, "through")
            np.testing.assert_allclose(density, 1-xs[0], atol=2.e-15)
            np.testing.assert_allclose(flux, xt[0], atol=2.e-15)
            amounts += (hi-lo)*np.array([density+flux, density-flux])@w/4
        np.testing.assert_allclose(amounts, [energy/2]*2, atol=1.e-10)


@pytest.mark.parametrize("floor", [.2, .05, .01, .001])
def test_equal_energy_regular_family(record, floor):
    energy = record["results"]["total_disturbance"]
    scale = regular(floor, energy)["width_scale"]
    x, w = roots_legendre(224)
    x = (x+1)/2  # even bumps, integrate each half from the peak
    theta = np.arcsin(np.sqrt(1-floor**2)*np.sin(profile(np.r_[x-3, x, x+3])))
    weights = np.tile(w, 3)
    assert abs(weights@np.sin(theta)) < 1.e-12
    assert scale*(weights@(1-np.cos(theta))) == pytest.approx(energy, abs=2.e-11)
    assert np.cos(theta).min() >= floor-1.e-13


def test_charge_path_and_scope(record):
    assert primitive(.1)[0] > 0
    assert primitive(4.)[0] > 3.5
    assert not record["free_edges_allowed"]
    assert not record["permanent_parent_settling_derived"]
    assert not record["seed_detachment_derived"] and not record["physical_prediction"]
    assert driver.encode(driver.audit()) == driver.encode(record)
