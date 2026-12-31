"""Moving charge, pressure impulse, and local continuity on the joined histories."""
import json
from hashlib import sha256
from pathlib import Path

import numpy as np
from numpy.polynomial import legendre as L
import pytest

from bhsm.systems import identity_flux as flux, sustain_history as sh
from bhsm.systems.pattern_closure import instantaneous
from bhsm.systems.recirc_loop import T


ROOT = Path(__file__).resolve().parents[1]/sh.FOLDER


def get(name):
    return json.loads((ROOT/(name+".json")).read_bytes())


@pytest.fixture(scope="module")
def report():
    return get("particle_identity")


@pytest.fixture(scope="module")
def model():
    z = get("sustained_motion_history")["trials"]["e"]
    response = sh.model(sh.load("electron"), z["model"]["mu"])
    return response, np.array(z["state"])


def test_stationary_and_additional_sign_regions():
    # rho = x has positive integral 1/4 on the upper half of [-1,1], measure dx/2.
    c = np.array([0., 1.])
    np.testing.assert_allclose(flux.capacity(c), [.25, .25, 1])
    np.testing.assert_allclose(flux.primitive(c), [1/6, 0., -1/6])
    # Three changes of sign, equal positive and negative area on each half.
    c = L.poly2leg([0., -.5, 0., 1.])
    np.testing.assert_allclose(flux.capacity(c), [1/16, 1/32, 3])
    assert 1/16 <= flux.upper(c) < .0626


def test_radial_flux_from_independent_moving_quadrature(model):
    response, state = model
    l = response.layer
    a = l.r.a
    x = state[:l.size]
    dx = instantaneous(response, state, x)[1]
    obs = flux.observe(response, state[None, :])
    from bhsm.systems.circulation_moving import basis

    def integrated(t, y):
        u, v, *_ = l.r.unpack(x+t*dx)
        up, down = a.spin(u+1j*v)
        z, w = L.leggauss(32)
        h = y+(1-y)*(z+1)/2
        p = basis(h, a.n, 0, a.order+1)[0]@up
        b = basis(h, a.n+1, 1, a.order)[0]@down
        return (1-y)*.5*(w@(h**a.n*((abs(p)**2).sum(1)+h*(1-h)*(abs(b)**2).sum(1))))

    for y in (.5, .65, .91, .95):
        jp, jm = flux.at(obs["flux"][0], y), -flux.at(obs["flux"][0], 1-y)
        f, g = flux.at(obs["f"][0], [y, 1-y])
        for speed in (-.2, 0., .2, (jp+jm)/(f+g)):
            h = 1.e-6
            def pair(t):
                b = y+speed*t
                return np.array([integrated(t, b), integrated(t, 0.)-integrated(t, 1-b)])
            direct = (pair(h)-pair(-h))/(2*h)
            np.testing.assert_allclose(direct, [jp-speed*f, jm-speed*g], atol=1.e-8)
            assert abs(direct[0]-direct[1]-flux.at(obs["j"][0], y)+speed*(f-g)) < 1.e-8


def test_column_exchange_and_view_change(model):
    response, state = model
    obs = flux.observe(response, state[None, :])
    q, rho, j = (obs[k][0] for k in ("q", "rho", "j"))
    y = .89
    # Swapping source signs at fixed region reverses the flux and leaves velocity unchanged.
    value = flux.at(q, y)
    def speed(sign, a):
        return flux.at(sign*j, a)/flux.at(sign*rho, a)
    assert flux.at(-q, y) == -value
    assert speed(-1, y) == speed(1, y)
    # A complementary cut in the reflected view integrates -rho on the opposite side.
    np.testing.assert_allclose(-flux.at(flux.primitive(-rho), 1-y), value)
    np.testing.assert_allclose(speed(1, 1-y), -speed(1, y))


def test_inverse_pressure_free_return():
    # Arbitrary prescribed smooth breathing with identical speeds at every repeated section.
    t = np.linspace(0., T, 385)
    y, v = .75+.03*np.sin(2*t), .06*np.cos(2*t)
    p = flux.breathing(t, y, v, .75)
    assert p["return_work_range"] < 1.e-12
    assert abs(p["net_work"]) < 1.e-12
    # Independent pressure from x acceleration and curvature in the Euler equation.
    a = 2*np.sqrt(y*(1-y))
    w = -v/a
    acc = .12*np.sin(2*t)/a+2*(1-2*y)*v**2/a**3
    gamma = (1-w*w)**(-.5)
    pressure = gamma**3*acc+gamma*2*(2*y-1)/a
    np.testing.assert_allclose(p["required_impulse"], np.mean((pressure*a)[:-1])*T, atol=1.e-10)


def test_footprint_and_charge_against_saved_end(report, model):
    response, _ = model
    h = get("particle_identity_history")
    old = get("sustained_motion_history")
    for k, digest in report["inputs_sha256_lf"].items():
        assert sha256((ROOT/(k+".json")).read_bytes().replace(b"\r\n", b"\n")).hexdigest() == digest
    for metadata in (report, h):
        assert metadata["checkpoint"].startswith("344b90e9")
        assert not any(metadata[name] for name in ["stability_proved", "formal_promotion",
                       "physical_boundary_selected", "physical_prediction", "FULL_BHSM_COMPLETE"])
    assert set(h["comparisons"]) == set(sh.ARMS)
    assert set(h["trials"]) == {"e"}
    for name in report["cases"]:
        k = "trials" if name == "e" else "comparisons"
        c, d = h[k][name], old[k][name]
        assert c["model"] == d["model"] and c["turns"] == d["turns"]+1 == 1431
        assert len(c["trace"]) == 385
    states = np.array([old["trials"]["e"]["state"], h["trials"]["e"]["state"]])
    center = flux.central(flux.observe(response, states))
    for key, label in (("q", "center"), ("fixed_rate", "center_rate")):
        np.testing.assert_allclose(center[key], np.array(report["native_trace"][label])[[0, -1]])


def test_refinement_and_order_limits(report):
    assert report["refinement"]["max_end_state_difference"] < 1.e-9
    assert report["refinement"]["max_coincident_difference"]["arbitrary"] < 1.e-9
    for arm in [*report["cases"].values(), report["refinement"]["case"]]:
        assert .730 < arm["arbitrary"][0] <= arm["cell_cauchy_bound"] < .732
        assert arm["tube"][0] < arm["arbitrary"][0]
        assert arm["sign_roots"] == [1, 5]
        assert min(abs(np.array(arm["speed_test"]["dx_dt"]))) > 1.10
        assert arm["annulus"]["error"] < 1.e-10 and arm["annulus"]["maxwell_energy"][0] > 0
        assert arm["checks"]["gauss_coefficients"] < 1.e-11
        assert 1.e-6 < arm["checks"]["local_column_flux_grid"] < 1.e-5
        assert max(arm["errors"].values()) < 1.e-8
        for label, limit in (("quarter", .0017), ("half", .0136)):
            row = arm[label]
            assert row["material"]["fractional_deficit"][1] < limit
            assert row["min_net_density"] > (3.15 if label == "quarter" else 1.79)
            assert row["gauss_and_flux_error"] < 1.e-10 and row["balance_error"] < 1.e-6
            assert row["integrated_absolute_exchange"] > 1.e-3
            for c in (row, row["material"]):
                assert c["longitudinal"]["charge_square_error"] < 1.e-11
                assert c["max_speed"] < .83
                w = c["pressure"]["impulse_witness"]
                assert w["negative_upper"] < -.4 and w["positive_lower"] > .34
                assert c["pressure"]["gain"]["work"] > .06
                assert c["pressure"]["loss"]["work"] < -.06
