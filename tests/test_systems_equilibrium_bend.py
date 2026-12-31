"""Tests of the physical and coordinate perturbations on the stationary surface."""
import json
from pathlib import Path

import numpy as np
import pytest
from scipy.special import roots_legendre

from bhsm.systems import equilibrium_bend as bend, equilibrium_junction, equilibrium_scale as scale


def load(name):
    return json.loads((Path(__file__).resolve().parents[1]/"artifacts"/"systems"/(name+".json")).read_bytes())


@pytest.fixture(scope="module")
def model():
    return equilibrium_junction.Static(load("electron"), load("circulation"), 4.)


def test_coordinate_shift_and_wall_circle(model):
    n = 2
    r = bend.Returns(model, n, 36, 18)
    b = bend.Bend(model, n)
    for z in (.27-.51j, .85+.13j):
        m, _ = b.pencil(z, r)
        g = np.r_[1., b.projection, np.zeros(n), 1+z*z, np.zeros(n)]
        assert np.max(abs(m@g)) < 1.e-9
        assert abs(1+b.wall@g[:n+2]/model.center) < 1.e-12
        np.testing.assert_allclose(m, m.T, rtol=0., atol=1.e-8)
    assert abs(b.sampling-2*model.w) < 1.e-10
    s = b.solve(.15+.7j, r)
    defect, v, _, _ = b.direction(s, r)
    assert np.max(abs(defect)) < 1.e-9 and .15 < s.real < .18
    assert abs(1+b.wall@v[:n+2]/model.center) > .9


def test_radial_return_by_age_integral(model):
    # Compute the reflection correction from a direct age integral, independently of the FFT.
    n, z = 2, 1.37
    r = scale.RadialSky(model, n, 16, 16)
    mu, u, _, _ = bend.ec.directions(16)
    t, w = roots_legendre(56)

    def integral(duration, direction):
        result = 0.
        for node, weight in zip(t, w, strict=True):
            a = .5*duration*(node+1)
            y = .5*(np.cos(a)+direction*mu*np.sin(a))**2+u*u*np.sin(a)**2
            result += (.5*duration*weight*np.exp(-z*a))[..., None]*scale.profiles(y, n)
        return result

    jump = (integral(np.pi, 1)-integral(np.pi, -1))/(1-np.exp(-z*np.pi))
    adjoint = integral(r.T, 1)/(1-np.exp(-z*r.T))[..., None]
    direct = np.einsum("ij,ijk,ijl->kl", r.measure*z, adjoint, jump)
    k = 2*np.arange(1, 2*n+1)
    free = -np.einsum("k,kij->ij", k*k/(z*z+k*k), r.free)
    np.testing.assert_allclose(free+direct, r.evaluate(z), rtol=0., atol=2.e-12)


def test_parent_scale_mode_and_constant_lapse(model):
    n = 2
    b = scale.Scale(model, n, 15, 38)
    r = scale.RadialSky(model, n, 32, 18)
    s = b.solve(r)
    residual, v, x, m = b.direction(s, r)
    assert 1.34 < s < 1.36
    assert max(abs(residual)) < 1.e-9
    assert max(abs(m[n+1])) < 1.e-9
    assert np.linalg.norm(x) > 0 and np.linalg.norm(v[n+2:]) > 0
    # Moving the metric is allowed to change the mean volume.
    u = b.u@v[:n+1]
    bulk = (model.a.w@(model.scale**2*u))/(model.a.w@model.scale**3)
    contact = b.wall@v[:n+1]/model.center
    assert 1.01 < (contact/bulk).real < 1.03


def test_all_positive_populations_have_a_growing_scale_mode():
    out = load("joint_equilibrium")["results"]
    valid = {(row["load"], k) for row in out["stationary"]["cases"] for k in row["positive"]}
    assert valid == {(row["load"], row["power"]) for row in out["scale"]["cases"]}
    for case in out["scale"]["cases"]:
        assert case["refined"]["growth"] > 1.3
        assert case["growth_change"] < 1.e-8 and case["ratio_change"] < 1.e-5
    for row in out["bend"]["cases"]:
        assert row["profile_shift"] < .001 and row["quadrature_shift"] < 1.e-6
        for item in row["scan"]:
            assert item["growth"] > .12 and max(item["residuals"].values()) < 1.e-7


def test_no_direct_lapse_force_on_scale_direction(model):
    b = scale.Scale(model, 3, 15, 38)
    assert np.max(abs(b.mixed[0])) < 1.e-12
    for case in load("joint_equilibrium")["results"]["scale"]["cases"]:
        row = case["refined"]
        terms = row["balance"]
        assert terms["drive"] > terms["inertia"] > 0.
        assert -3.e-6 < terms["fractional_response"] < 0.
        assert abs(terms["drive"]+terms["response"]-terms["inertia"]*row["growth"]**2) < 1.e-9


def test_motion_relative_to_charge_is_resolved():
    for case in load("joint_equilibrium")["results"]["bend"]["cases"]:
        base, fine = case["scan"][-2:]
        delta = complex(*fine["separation"])
        assert abs(delta+1-complex(*fine["charge_zero"])) < 1.e-11
        assert 1.3 < abs(delta) < 1.41
        assert abs(complex(*base["separation"])-delta) < .002
        assert fine["residuals"]["coordinate_separation"] < 1.e-9
