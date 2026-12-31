"""Check moving-source work apart from the stored total-energy accounts."""
import json
from pathlib import Path

import numpy as np
import pytest

from bhsm.systems import electron_exchange as ee


@pytest.fixture(scope="module")
def data():
    folder = Path(__file__).resolve().parents[1]/"artifacts"/"systems"
    return {key: json.loads((folder/(key+".json")).read_bytes())
            for key in ["electron", *ee.HISTORIES.values()]}


@pytest.fixture(scope="module")
def optics(data):
    row = data["grounding_history"]["trials"]["e"]
    response = ee.model(data["electron"], row["model"]["mu"])
    return response, ee.History(response.layer, 384), row


def test_static_load_requires_no_contact_work(optics):
    response, hist, row = optics
    l, m, w = response.layer, hist.m, hist.w
    b = np.linspace(-.4, .1, l.degree)
    p = np.array([1., -2., 3., -4.])
    state = np.zeros_like(row["state"])
    left, right, _, _, v, q, _, moment = ee.parts(l, state)[:8]
    first, v[:], speed = l.skin.steady(b, l.mass, l.inventory)
    second = -l.susceptibility@b
    ray = speed*l.u-m.k@first
    left[:] = m.bulk@ray
    right[:] = m.bulk@(-6*l.inventory*l.u-(~l.mean)*(m.k@second))
    q[:] = -response.shape@p/w.scale
    active = (abs(w.rot).sum(axis=0) > 0) | (w.split > 0)
    tensor = -(active*(w.k@q))
    moment[:] = w.bulk@tensor
    trace = np.broadcast_to(np.r_[ray, tensor, first, q], np.shape(row["trace"]))
    r = ee.distance(hist, response, state, trace, b, p, inventory=l.inventory)
    assert r["mismatch"] < 1.e-13
    np.testing.assert_allclose(r["excess"], 0., atol=1.e-14)
    cost, work = ee.contact(hist, state, trace, trace, .25, b, b, l.inventory)
    np.testing.assert_allclose(cost, 0., atol=1.e-27)
    assert abs(work) < 1.e-14


def test_unresolved_angular_energy_and_shear_loss(optics):
    response, hist, row = optics
    l = response.layer
    state = np.zeros_like(row["state"])
    trace = np.zeros_like(row["trace"])
    trace[:, 0] = np.cos(15*hist.grid)
    # Age frequency 15 is orthogonal to all retained moments through degree seven.
    zero = np.zeros(l.degree)
    r = ee.distance(hist, response, state, trace, zero, np.zeros(4))
    assert r["excess"][0] == pytest.approx(hist.m.q[0, 0]/4., rel=1.e-7)
    assert r["mismatch"] < 1.e-7
    trace.fill(0.)
    index = np.flatnonzero(hist.w.split)[0]
    trace[:, l.n+index] = 1.
    cost, work = ee.contact(hist, state, trace, trace/2, .25, zero, zero)
    assert work == 0.
    np.testing.assert_allclose(cost, [0., 0., 0., .375*hist.w.q[index, index]])


def test_two_flight_balance_and_original_cuts(data):
    result = ee.audit(data)
    assert result["turns"] == [1174, 1430, 1431, 1432]
    assert not result["physical_prediction"] and not result["stability_proved"]
    ref = result["cases"]["e"]
    assert ref["angular_cancellation_cost"][-1] == pytest.approx(.000137026625)
    assert abs(ref["ray_cost_difference"][-1]) < 3.5e-6
    for name, case in result["cases"].items():
        assert case["max_relative_projected_change"] < .003
        assert case["max_relative_square_error"] < 1.e-4
        assert case["quadrature_change"] < 1.e-10
        assert case["last_to_first"][0] < 1 < case["last_to_first"][1]
        for flight in case["flights"]:
            direct = flight["touching_fraction"]
            for method in ("touching_balance_fraction", "touching_projected_fraction"):
                assert abs(direct-flight[method]) < .002
            if name == "e":
                assert flight["stored_loss_error"] < 4.e-12
                assert direct < .99
            else:
                assert 1.007 < direct < 1.044
                assert flight["change_fraction"] < 0 < flight["change"][0]
                assert (flight["net_source_per_loss"] > 0) == name.startswith("ray_")


def test_mismatched_clock_or_shift_rejected(optics):
    response, _, row = optics
    with pytest.raises(ValueError, match="same clock"):
        ee.read(response, row, row["model"], 1431)
    trace = np.array(row["trace"])
    trace[-1, -5] += 1.e-7
    with pytest.raises(ValueError, match="endpoint"):
        ee.read(response, dict(row, trace=trace), row["model"], 1432)
