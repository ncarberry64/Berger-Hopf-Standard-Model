"""Instantaneous recovery requires more than agreement of real spatial sources."""
import json
from pathlib import Path

import numpy as np
import pytest

from bhsm.systems import pattern_closure as pc


@pytest.fixture(scope="module")
def inputs():
    folder = Path(__file__).resolve().parents[1]/"artifacts"/"systems"
    electron = json.loads((folder/"electron.json").read_bytes())
    saved = json.loads((folder/"moving_response_history.json").read_bytes())
    return electron, saved


def test_cut_rank_and_conjugate_departure(inputs):
    result = pc.audit(*inputs)
    for item in result["cases"].values():
        assert item["augmented_rank"]-item["instantaneous_rank"] == 19
        assert item["least_augmented"] > 1.e-8
        assert item["condition_all_rates"] < item["condition_augmented"]
        assert item["magnetic_potential_third_norm"] > .05
        assert item["strain_third_norm"] > 3.
    assert result["cases"]["e"]["hopf_current_rate"] == pytest.approx(1.85043415)
    with pytest.raises(ValueError, match="1158"):
        pc.audit(inputs[0], dict(inputs[1], turns=1157))


@pytest.fixture(scope="module")
def example(inputs):
    trial = inputs[1]["trials"]["tau"]
    response = pc.model(inputs[0], trial["model"]["mu"])
    state = np.array(trial["state"])
    return response, state, pc.cut(response, state)


def test_unseen_direction_is_seen_by_a_rate(example):
    _, _, (c, probes, rates, _) = example
    gradients = pc.row_matrix(c, probes)
    first = pc.row_matrix(c, rates[:19])
    phase = np.r_[-c.imag, c.real]
    null = np.linalg.svd(np.vstack((gradients, phase)), full_matrices=True)[2][-19:].T
    np.testing.assert_allclose(gradients@null, 0., atol=1.e-12)
    assert np.linalg.svd(first@null, compute_uv=False)[-1] > 1.e-6
    np.testing.assert_allclose(first@phase, 0., atol=1.e-12)
    # Instantaneous rates need the same Hamiltonian on a matched fiber.
    for op in (probes, rates):
        x, y = c.conj()@op@c, c@op@c.conj()
        np.testing.assert_allclose(x, y if op is probes else -y, atol=1.e-10)


def test_third_derivative_difference_by_real_polarization(example):
    response, z, (c, _, _, h) = example
    l = response.layer
    w = pc.Waves(l)
    raw = z[:l.size].copy()
    dz = pc.instantaneous(response, z, raw)[1]
    n = len(c)
    np.testing.assert_allclose(dz[:n]+1j*dz[n:2*n], -1j*h@c, atol=1.e-10)
    variation = pc.forward_difference(response, z)
    # Use both the forward column and its conjugate, changing the Maxwell
    # coordinates at their actual rates in each. The common field terms cancel.
    def evaluate(sign):
        x = raw.copy()
        x[n:2*n] *= sign
        speed = pc.instantaneous(response, z, x)[1]
        def read(step):
            _, dx, pressure = pc.instantaneous(response, z, x+step*speed)
            return np.r_[pressure, dx[-l.r.a.field_order:]]
        h = .0001
        return (8*(read(h)-read(-h))-read(2*h)+read(-2*h))/(12*h)
    delta = evaluate(1)-evaluate(-1)
    np.testing.assert_allclose(delta[:4], variation["pressure_rate"], atol=1.e-8)
    d = w.scale*pc.parts(l, z)[5]
    projected = delta[4:]+d@(response.stress.w@delta[4:])
    np.testing.assert_allclose(projected, variation["potential_third"], atol=1.e-9)


def test_parent_rate_activates_three_separate_readings(inputs):
    electron, start = inputs
    for family in start["trials"].values():
        response = pc.model(electron, family["model"]["mu"])
        z = np.array(family["state"])
        info = pc.pressure_rotation(response, z)
        bracket = np.array(info["bracket"])
        assert min(info["column_singular"]) > 2.
        assert min(info["potential_singular"]) > .001
        assert min(info["load_singular"]) > .1
        x = z[:response.layer.size]
        direction = np.array([.1, .3, -.7, .5])
        _, v = response.stress.evaluate(x, direction)
        h = 1.e-5
        def measure(offset):
            return response.stress.evaluate(x+offset*v, np.zeros(4))[0]
        expected = (8*(measure(h)-measure(-h))-measure(2*h)+measure(-2*h))/(12*h)
        np.testing.assert_allclose(bracket@direction, expected, atol=1.e-8)
        assert abs(direction@expected) < 1.e-8
