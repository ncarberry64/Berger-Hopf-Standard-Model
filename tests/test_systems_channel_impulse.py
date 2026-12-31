"""Impulse invariance, two-return accounting and the shape test."""
from copy import deepcopy
import json
from pathlib import Path

import numpy as np
import pytest

from bhsm.systems import channel_impulse as ci

BASE = Path(__file__).resolve().parents[1]/"artifacts/systems"


def load(key):
    return json.loads((BASE/(key+".json")).read_bytes())


@pytest.fixture(scope="module")
def inputs():
    el = load("electron")
    trials = load("encapsulation_history")["trials"]
    return {key: (ci.model(el, trials[key]["model"]["mu"]), trials[key])
            for key in ci.FAMILIES}


def test_unitary_contact_and_exchange_work(inputs):
    theta = .013
    for response, start in inputs.values():
        l = response.layer
        state = np.array(start["state"])
        initial = ci.launch(response, state)
        after = ci.kick(l, state, theta)
        np.testing.assert_array_equal(state, start["state"])
        np.testing.assert_array_equal(after[2*l.r.size:], state[2*l.r.size:])
        np.testing.assert_allclose(ci.kick(l, after, -theta), state, rtol=0., atol=5.e-16)
        old = ci.contact(response, state)
        new = ci.contact(response, after)
        np.testing.assert_allclose(new[3], old[3], atol=1.e-12)
        assert old[1] == pytest.approx(new[1], abs=1.e-14)
        assert new[0]-old[0] == pytest.approx(
            -old[2]*np.sin(2*theta)/2-initial["impulse_slope"]*np.sin(theta)**2/2,
            abs=1.e-12)
        assert (new[2]-old[2]*np.cos(2*theta))*2/np.sin(2*theta) == pytest.approx(
            initial["impulse_slope"], abs=2.e-11)


def test_signed_response_and_unchanged_history(inputs):
    response, start = inputs["tau"]
    original = deepcopy(start)
    row = ci.impulse(response, start)
    assert original == start
    assert len(row["susceptibility"]) == 97
    assert row["susceptibility"][48] == pytest.approx(2.34315, abs=2.e-5)
    assert row["susceptibility"][-1] == pytest.approx(-2.60009, abs=2.e-5)
    assert row["integral"] == pytest.approx(2.10546, abs=2.e-5)
    assert row["max_step_change"] < 1.e-6 and row["quadrature_change"] < 1.e-5
    assert row["max_balance_errors"]["work"] < 1.e-8
    with pytest.raises(ValueError, match="trip 1154"):
        ci.impulse(response, dict(start, turns=1153))


def test_comparison_uses_both_ratios():
    op = load("operation_muon_family_pauli_20261215")
    t = np.array([float(op["family"][k]) for k in ("e_tau", "mu_tau")]+[1.])
    weights = np.array([.00280307375, .00332918599, 2.10545615])
    row = ci.directions(weights, t)
    target = ci.compare(row, t, op["post_comparison"])
    q = np.array(row["inverse_contractions"])
    calc = np.polyfit(t, q, 2)
    ref = np.polyfit(t, target["required_kinetic"], 2)
    assert -calc[1]/(2*calc[0]) == pytest.approx(row["center"])
    assert -ref[1]/(2*ref[0]) == pytest.approx(target["required_center"])
    assert row["center"] > .99 and .54 < target["required_center"] < .55
    assert target["relative_error_floor_on_at_least_one_mass_ratio"] > .01005
    for b in np.linspace(0., .01, 50):
        d = 1+b*(q-q[-1])
        error = max(abs(np.array(target["required_kinetic"])/d-1))
        assert error >= target["relative_error_floor_on_at_least_one_mass_ratio"]
    with pytest.raises(ValueError, match="positive"):
        ci.directions(-weights, t)
    with pytest.raises(ValueError, match="comparison"):
        ci.compare(row, t, {"inputs_to_projection": True})


def test_two_vertex_rank_and_scale():
    t = np.array([.1, .4, 1.])
    w = np.array([.02, .04, .9])
    row = ci.directions(w, t)
    scaled = ci.directions(w*5, t)
    assert row["shape"] == pytest.approx(scaled["shape"])
    g = np.zeros((2, 2))
    for x, y in zip(t, w):
        v = np.array([1., x])
        channel = y*np.outer(v, v)
        np.testing.assert_allclose(channel@[-x, 1], 0., atol=1.e-16)
        g += channel
    np.testing.assert_allclose(g, row["integrated_channels"])
    assert np.linalg.det(g) == pytest.approx(sum(
        w[i]*w[j]*(t[i]-t[j])**2 for i in range(3) for j in range(i)))
