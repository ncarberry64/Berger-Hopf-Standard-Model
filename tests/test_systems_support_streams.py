"""Abel reconstruction and independent pressure constraints."""
from math import gamma

from numpy.polynomial import Chebyshev

import json
from pathlib import Path

import numpy as np
import pytest

from bhsm.systems import axial_response as ar, return_contact as rc
from bhsm.systems import support_streams as ss


@pytest.fixture(scope="module")
def source():
    folder = Path(__file__).resolve().parents[1]/"artifacts"/"systems"
    return [json.loads((folder/(key+".json")).read_bytes())
            for key in ("parent_return", "mixed_flow", "slice_path", "coupled")]


@pytest.fixture(scope="module")
def initial(source):
    return ar.inputs(*source)


@pytest.mark.parametrize("power", [0, 1, 6])
def test_inverse_monomial(power):
    a = np.linspace(.01, 1., 23)
    poly = Chebyshev.interpolate(lambda s: s**power, max(2, power), domain=[0., 1.])
    k = power+6
    coeff = k*np.sqrt(np.pi)*gamma((k+1)/2)/(2*gamma((k+2)/2))
    np.testing.assert_allclose(ss.invert(poly, a), coeff*a**power, atol=1.e-11)


def test_minimum_is_sharp():
    j = np.linspace(-1., 1., 75)
    for d in [-2., -.5, 0., .5, 2.]:
        energy = ss.minimum(j, d)
        assert min(energy-d) >= -1.e-13
        assert min(energy*(energy+2*d)-3*j*j) > -1.e-13
        below = energy*.999
        assert np.all((below < d) | (below*(below+2*d) < 3*j*j) | (energy == 0))


def test_independent_means_and_depth_reconstruction(initial):
    c, r, pose, _ = initial
    pair = ss.target(c, pose, r, degree=96)
    ell, gap = ss.at_nodes(c, pose, r)
    x, wt = ss.quadrature(len(c.x), np.pi/2)
    np.testing.assert_allclose(c.x, x, atol=2.e-14)
    assert abs(wt@ell) < 1.e-10
    assert wt@gap == pytest.approx(rc.pressure(c, pose)[0], abs=1.e-10)
    a, b = ss.forward(pair, np.cos(x[::15]), order=78)
    np.testing.assert_allclose(a, -ell[::15], atol=1.e-9)
    np.testing.assert_allclose(b, -gap[::15], atol=1.e-9)


def test_joint_positive_population_bound(initial, source):
    c, r, pose, _ = initial
    result = ss.audit(c, pose, r, source[0])
    comp = result["single_return"]
    assert comp["common_inventory_floor"] < comp["generous_budget"]
    g = abs(2*comp["integrated_generator"]/rc.ZETA)
    needed = comp["energy_floor_including_mean_gap"]
    assert (3*g*g/needed-needed)/2 == pytest.approx(comp["required_gap"])
    assert needed > 5.85 > comp["generous_budget"]
    assert comp["axial_pressure_lower"] > 0 > comp["required_gap"]
    assert 5.07 < result["residual"]["minimum_for_both_profiles"] < 5.08
