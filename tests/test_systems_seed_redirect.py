"""Checks of finite slope contact, reaction work and helical constraints."""
import json

import numpy as np
import pytest

from bhsm.systems import seed_redirect as sr
from bhsm.systems.forward_transfer import response


@pytest.mark.parametrize("rate", [-1.05, -.32, 0., .39, 1.05])
def test_oblique_reflection_and_opposite_reaction(rate):
    x, g = .63, np.array([.74, .37])
    metric = np.array([1., np.cos(x), np.sin(x)])
    n = np.r_[1., -g]/metric
    w = rate/np.linalg.norm(n)
    n /= np.linalg.norm(n)
    for v in np.r_[np.eye(3), -np.eye(3)]:
        energy, v2, gain = sr.reflect(x, g, rate, v)
        assert energy > 0
        assert v2@v2 == pytest.approx(1.)
        assert (v@n-w)*(v2@n-w) < 0
        # Boosted normal momentum reverses and face-frame energy stays fixed.
        assert energy*(v2@n-w) == pytest.approx(w-v@n)
        assert energy*(1-w*(v2@n)) == pytest.approx(1-w*(v@n))
        np.testing.assert_allclose(gain, np.r_[metric*(v-energy*v2), 1-energy], atol=2.e-15)
        assert gain[1]-2*gain[2] == pytest.approx(0.)
        assert gain[3] == pytest.approx(rate*gain[0])


def test_exclude_noncausal_face():
    with pytest.raises(ValueError, match="timelike"):
        sr.reflect(.4, [0., 0.], 1., [0., 1., 0.])


def test_sky_average_matches_existing_elastic_law():
    z, q = np.polynomial.legendre.leggauss(4)
    for w in (-.97, -.5, 0., .26, .82):
        value = np.zeros(2)
        for side in (-1, 1):
            length = 1-side*w
            s = w+side*length*(1+z)/2
            value += length*(np.array(response(side, s, w))@q)/4
        np.testing.assert_allclose(sr.drag(w), value, atol=1.e-13)


def test_torque_response_is_the_negative_jacobian():
    modes = [(2, 1), (1, 2)]
    omega = np.array([.19, -.27])

    def measure(delta):
        return np.array(sr.contact(modes, omega+delta, .11)["torque"])

    steps = 1.e-5*np.eye(2)
    matrix = np.stack([(measure(-e)-measure(e))/2.e-5 for e in steps], axis=1)
    np.testing.assert_allclose(matrix, sr.contact(modes, omega, .11)["minus_torque_jacobian"],
                               atol=2.e-11)


def test_exact_helical_moments_and_endpoint_constraints():
    expected = np.array([7/18, 5/162, -11/810, -4/729])
    for m, n in ((2, 1), (1, 2), (-2, -1)):
        np.testing.assert_allclose(sr.inventory(m, n, 4), expected, atol=1.e-15)
    np.testing.assert_allclose(sr.inventory(2, -1), expected*[1, 1, -1, 1], atol=1.e-15)
    np.testing.assert_allclose(sr.inventory(1, 0), [1/3, 1/45, 0., 0.], atol=1.e-15)
    row = sr.audit()["helical_21"]
    assert row["fixed_energy_aligned_h_per_D"] == pytest.approx(27/40)
    assert row["fixed_energy_min_L_per_D"] == pytest.approx(755/297)
    assert row["aligned_max_h_per_D"] == pytest.approx(-81/125)
    assert row["aligned_max_energy_change_per_D"] == pytest.approx(-7/375)


def test_rank_and_zero_net_torque_with_work():
    result = sr.audit()
    json.dumps(result, allow_nan=False)
    cases = result["controls"]
    for name, row in cases.items():
        assert row["smooth_grid_change"] < 1.e-12
        assert row["power_into_contact"] < 0.
        assert row["power_into_contact"] == pytest.approx(-row["power_into_rays"])
        if name.endswith("rigid"):
            assert row["power_into_contact"] == pytest.approx(np.dot(row["omega"], row["torque"]))
    assert cases["single_rigid"]["drag_eigenvalues"][0] == pytest.approx(0.)
    assert cases["pair_rigid"]["drag_eigenvalues"][0] > .006
    shape = cases["pair_standing"]
    np.testing.assert_allclose(shape["torque"], 0., atol=1.e-14)
    assert min(shape["absolute_local_net_torque"]) > .04
    assert shape["power_into_rays"] == pytest.approx(.143751457934)
