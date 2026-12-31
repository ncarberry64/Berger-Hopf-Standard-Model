"""Independent checks for an initially invisible change of flow on the loaded parent."""
import json
from pathlib import Path

import numpy as np
import pytest
from scipy.special import roots_legendre

from bhsm.systems import formation_release as fr


def load(name):
    return json.loads((Path(__file__).resolve().parents[1]/"artifacts"/"systems"/(name+".json")).read_bytes())


@pytest.fixture(scope="module")
def inputs():
    return load("joint_equilibrium"), load("electron"), load("circulation")


def test_unchanged_initial_energy_momentum_and_stress():
    t, w = roots_legendre(12)
    angle = np.arange(28)*np.pi/14
    r = np.sqrt(1-t[:, None]**2)
    u, v = r*np.cos(angle), r*np.sin(angle)
    mu = np.broadcast_to(t[:, None], u.shape)
    for y in (.12, .5, .65, .94):
        sky = fr.release(np.sqrt(y), -np.sqrt(1-y)*mu+1j*u)
        assert np.max(abs(sky[..., 0])) > 1.
        if y == .5:
            assert np.max(abs(sky[..., 1])) < 1.e-24
        for moment in (1., mu, u, v, mu**2, u**2, v**2, mu*u, mu*v, u*v):
            val = w@((np.asarray(moment)[..., None]*sky).mean(axis=1))/2
            assert np.max(abs(val)) < 1.e-12


def test_original_initial_data_from_flight_harmonics():
    base = np.sqrt(.5)
    b = np.array([[.1+.3j, -.55+.42j]])
    coefficients = fr.bend.coefficients(base, b, 3)
    data = fr.spectrum(base, b)
    for k in range(-7, 9):
        factor = {1: -30., 3: 10./3.}.get(abs(k), 0.)
        # Re H has coefficient 1/4 in the unit positive Fourier basis.
        np.testing.assert_allclose(data[k, ..., 0], 1j*k*factor*coefficients[k, ..., 1]/4,
                                   rtol=0., atol=2.e-14)


def test_pressure_by_integration_over_last_reflected_leg(inputs):
    model = fr.background(*inputs, 3)
    z = .32+.72j
    order, n = 24, 2
    rays = fr.bend.Returns(model, n, order, 14)
    mu, u, _, w = fr.bend.ec.directions(order)
    t, weight = roots_legendre(44)
    total = np.zeros(2, complex)
    c = np.sqrt(.5)
    for sign, duration, phase, *_ in rays.sides:
        b = sign*c*mu+1j*u
        result = np.zeros(mu.shape+(2,), complex)
        for point, value in zip(t, weight, strict=True):
            age = duration*(point+1)/2
            x = c*np.cos(age)-b*np.sin(age)
            vel = b*np.cos(age)+c*np.sin(age)
            result += (duration*value/2*np.exp(-z*age))[..., None]*fr.release(x, vel)
        repeats = 1/(1-np.exp(-z*duration)*phase)
        total += np.einsum("ij,ijk->k", 2*sign*w*mu**2*repeats, result)
    rhs = fr.forcing(z, rays, order, n)
    np.testing.assert_allclose(total, rhs[0], rtol=0., atol=1.e-12)
    np.testing.assert_allclose(rhs[0]+(1+z*z)*rhs[1], 0., rtol=0., atol=1.e-10)


def test_growth_from_a_compatible_release(inputs):
    results = fr.audit(*inputs)
    assert not results["preparation_selected"] and not results["new_root_search"]
    assert not results["physical_prediction"] and not results["full_gravity_solved"]
    assert [case["power"] for case in results["cases"]] == [3, 4]
    for case in results["cases"]:
        assert case["sky_lower_bound"] > .06
        for row in case["scan"]:
            assert row["reduced_minimum_singular"] > 3.
            assert row["residuals"]["incident_coordinate"] < 1.e-11
            assert row["residuals"]["residue"] < 1.e-8
            assert row["exponent"][0] > .13
            assert .15 < row["trials"]["inherited"]["magnitude"] < .18
            assert .055 < row["trials"]["smooth_face"]["magnitude"] < .07
            for data in row["trials"].values():
                d = complex(*data["charge_zero"])-complex(*data["contact"])
                assert abs(d-complex(*data["separation"])) < 1.e-11
