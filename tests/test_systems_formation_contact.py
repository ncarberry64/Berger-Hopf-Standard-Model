"""Independent checks of the formation contact constraints."""
import json
from pathlib import Path

import numpy as np
import pytest
from scipy.special import roots_legendre

from bhsm.systems import formation_contact as fc
from bhsm.systems.forward_tube import fourth

ROOT = Path(__file__).resolve().parents[1]/"artifacts"/"systems"


def get(name):
    return json.loads((ROOT/(name+".json")).read_bytes())


def test_finite_contact_preserves_tangential_brightness():
    r, v = .63, -.32
    s = np.linspace(-.97, .97, 77)
    y = np.sqrt((1-r*r)*(1-s*s))*.85
    factor = (1-2*v*s+v*v)/(1-v*v)
    intensity = 1450+30*y-22*r*s
    np.testing.assert_allclose((y/factor)**4*(factor**4*intensity), y**4*intensity)
    before = y**4*intensity
    other = y**4*(1450+30*y+22*r*s)
    for eps in (0., .25, .5, .86, 1.):
        for tau in (0., 10., 58., 93., 1.e3):
            def entropy(x):
                return np.maximum(0., x-tau)
            after = entropy((1-eps)*before+eps*other)+entropy((1-eps)*other+eps*before)
            assert np.max(after-entropy(before)-entropy(other)) < 1.e-12


def test_two_directional_moments_integrated_on_diamond():
    t, w = roots_legendre(12)
    for a in (0., .1, .25, 7/16, .5, 2/3, .91):
        v = a+(1-a)*(1+t[:, None])/2
        u = (1-v)*t
        weight = (1-a)*np.outer(w, w)*(1-v)/2
        got = [np.sum(weight*v*p) for p in (u*u+v*v-2/5, fourth(u, v)[0])]
        np.testing.assert_allclose(got, fc.tail_weights(a), atol=2.e-15)


@pytest.mark.parametrize("d", [30., 80/3])
def test_tail_excess_from_direct_initial_integration(d):
    from scipy.optimize import brentq
    c, a, b = 144*np.pi**2, 7/16, 30.
    t, w = roots_legendre(24)
    slack = 0.
    for s in (1., -1.):
        for q, wt in zip(t, w):
            def f(y):
                return c*(1-(a/y)**4)+b*s*y-d*(1-y)*q
            k = brentq(f, .3, .6)
            # Reversing the limits compensates for negative f on the missed part.
            y = k+(a-k)*(1+t)/2
            slack += wt*(a-k)/4*np.sum(w*y*(1-y)*f(y))
    np.testing.assert_allclose(fc.slack(c, b, d, a), slack, atol=1.e-13)
    upper = fc.slack_bound(c, b, d, a)
    assert slack < upper < slack*1.003


def test_hidden_intensity_and_angular_mean_are_independent():
    t, w = roots_legendre(14)
    u, v = (t[:, None]+t)/2, (t[:, None]-t)/2
    h = fourth(u, v)[0]
    a = u*u+v*v
    norm = np.outer(w, w)/4
    k = np.sqrt(2)*(1-3*a)
    assert abs(np.sum(norm*k*h)) < 1.e-14
    np.testing.assert_allclose(np.sum(norm*k*a), -2*np.sqrt(2)/15)
    assert abs(np.sum(norm*h*h)-1/9/2) < 1.e-14


def test_reflection_drag_from_angular_cubature():
    t, w = roots_legendre(32)
    phi = np.arange(36)*np.pi/18
    s = (1+t[:, None])/2
    x, wt = roots_legendre(26)
    r = (1+x)/2
    u = r[:, None, None]*s
    v = np.sqrt((1-r[:, None, None]**2)*(1-s*s))*np.cos(phi)
    e = fc.basis(r*r, 7)[0]
    target = fc.drag(7)
    for j, f in enumerate((1+0*v, u*u+v*v-2/5, fourth(u, v)[0])):
        coeff = np.sum(w[:, None]*s*f, axis=(1, 2))/72
        direct = e.T@((wt*r*r*coeff)[:, None]*e)
        np.testing.assert_allclose(target[j], direct, atol=1.e-13)
    assert np.linalg.matrix_rank(target[1:, :, 0], tol=1.e-12) == 2
    np.testing.assert_allclose(target[1:, 0, 0], 0., atol=1.e-14)


def test_saved_contact_bounds_and_missing_means():
    study = fc.audit(get("electron"), get("forward_pressure"), get("particle_identity_history"))
    assert not study["physical_prediction"]
    assert .224 < study["matched"]["quadratic_upper"] < .225
    assert .216 < study["matched"]["tension_per_radius_upper"] < .217
    assert .233 < study["rigid"]["tension_per_radius_upper"] < .234
    assert len(study["cases"]) == 5
    for row in study["cases"].values():
        assert row["zero_diagonal_moment_max"] == 0.
        assert row["zero_diagonal_trace_max"] < 1.e-15
        assert row["sensitivity_singular_values"][-1] > 2.e-6
        assert row["balance_error"] < 1.e-15
        assert row["relative_power"] < 0 < row["torque"]
        assert row["power_derivatives"][0] < 0 < row["power_derivatives"][1]
