"""Verify the joint pressure, spinor and geometric solution by independent forward checks."""
import json
from pathlib import Path

import numpy as np
import pytest
from scipy.special import roots_legendre

from bhsm.systems import equilibrium_junction as ej


def load(name):
    path = Path(__file__).resolve().parents[1]/"artifacts"/"systems"/(name+".json")
    return json.loads(path.read_bytes())


@pytest.fixture(scope="module")
def model():
    return ej.Static(load("electron"), load("circulation"), 4.)


def test_one_sided_junction_and_integrated_trace(model):
    s, y, w = model.s, model.y, model.w
    lhs = 2*s(.5)*2*s.deriv()(.5)
    assert abs(lhs+w) < 1.e-12
    assert abs(6*2*s.deriv()(.5)+3*w/s(.5)) < 1.e-12
    # The delta function in the trace contributes 3w/s after integration.
    a = model.a
    rhs = model.gamma*a.mu*(a.w@model.fields["scalar"])+3*w/s(.5)
    assert abs(6-4*model.ell*(a.w@model.scale**3)-rhs) < 1.e-11
    assert abs(model.flux.slopes[0]-model.flux.slopes[1]-w) < 1.e-11
    assert model.trace_error < 1.e-10
    assert abs(2*a.w[model.half]@s(y)-1) < 1.e-12


def test_full_directional_quadrature(model):
    # Integrate all seven moments directly instead of reducing to one angular coordinate.
    t, weights = roots_legendre(32)
    angles = (np.arange(128)+.5)*np.pi/64
    for i in (0, 12, 41, -1):
        y = model.y[i]
        edge = np.sqrt(.5/y)
        moments = np.zeros(7)
        for left, right in [(-1., -edge), (-edge, edge), (edge, 1.)]:
            u = (left+(right-left)*(1+t)/2)[:, None]
            r = np.sqrt(1-u*u)
            v = r*np.cos(angles)
            normal = r*np.sin(angles)
            intensity = model.flux.values(np.sqrt(y)*u, np.sqrt(1-y)*v)
            for k, test in enumerate((1., normal**2, u*u, v*v, u, v, u*v)):
                moments[k] += (right-left)/4*(weights@(intensity*test).mean(axis=1))
        expected = [values[i] for values in model.target.values()]
        np.testing.assert_allclose(moments, expected, atol=1.e-10, rtol=0.)


def test_angular_freedom_preserves_pressure_and_derivatives(model):
    f = model.flux
    values = []
    for pair in f.family:
        for original, low in zip([f.even[0], f.odd[0]], pair, strict=True):
            assert abs(original(.5)-low(.5)) < 1.e-10
            assert abs(original.deriv()(.5)-low.deriv()(.5)) < 1.e-10
        f.low = pair
        values.append(f.values(0., 0.))
        measured = f.integrate(model.y)
        np.testing.assert_allclose(measured, np.stack(list(model.target.values()), axis=1),
                                   atol=1.e-10, rtol=0.)
    assert values[0] < values[1] < 0 < values[2] < values[3]
    f.low = f.family[2]
    assert f.lower_bound() > .06
    x, y, h = .24, -.33, 1.e-6
    _, dx, dy = f.derivatives(x, y)
    assert abs(dx-(f.values(x+h, y)-f.values(x-h, y))/(2*h)) < 1.e-8
    assert abs(dy-(f.values(x, y+h)-f.values(x, y-h))/(2*h)) < 1.e-8


def test_records_and_negative_normal_pressure():
    out = load("joint_equilibrium")
    assert out["additional_trips"] == 0 and not out["stability_proved"]
    assert not out["physical_prediction"] and not out["encapsulation_proved"]
    low, middle, high = out["results"]["stationary"]["cases"]
    assert low["normal"] < 0 < middle["normal"] < high["normal"]
    assert not low["positive"] and middle["positive"] == [3, 4]
    assert high["positive"] == [1, 2, 3, 4]
    for row in (middle, high):
        assert max(row["residuals"].values()) < 1.e-10
        # Rebuild the half-domain geometry from the saved coefficients.
        s = ej.Poly(row["coefficients"]["half_scale"], domain=[.5, 1.])
        assert abs(s(.5)-row["center"]) < 1.e-11
        assert abs(2*s.deriv()(.5)-row["derivative_jump"]) < 1.e-10
