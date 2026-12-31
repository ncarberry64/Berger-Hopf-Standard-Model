"""Check timing, work and the positive real axis test for a passive wall port."""
import json
from math import exp
from pathlib import Path

import numpy as np
import pytest
from scipy.integrate import quad

from bhsm.systems import grounding_stability as stability
from bhsm.systems.forward_tube import flight, response_one, sky


def read(name):
    path = Path(__file__).resolve().parents[1]/"artifacts"/"systems"/(name+".json")
    return json.loads(path.read_bytes())


@pytest.fixture(scope="module")
def record():
    return stability.audit(read("seed_flow"), read("forward_pressure"))


@pytest.mark.parametrize("balanced", [False, True])
@pytest.mark.parametrize("rate", [.03, .15, .68])
def test_force_peak_attains_bounded_projection(rate, balanced):
    start, length = .51, 3.2
    mid, end = start+length/2, start+length
    height = stability.peak(rate, start, length, balanced)

    def f(t):
        return height if balanced and t > mid else -height

    integral = quad(lambda t: rate*exp(-rate*t)*f(t), start, end, points=[mid])[0]
    assert integral == pytest.approx(-2.)
    if balanced:
        assert quad(f, start, end, points=[mid])[0] == pytest.approx(0.)
        # Sign reversal adds to the initial mismatch.
        assert -2+integral == pytest.approx(-4.)


def test_interval_change_and_small_rate_limit():
    r = 1.e-11
    assert stability.peak(r, 0., 1.)*r == pytest.approx(2.)
    assert stability.peak(r, 0., 1., True)*r*r == pytest.approx(8.)
    with pytest.raises(ValueError):
        stability.peak(r, 0., 0.)


def test_kick_sign_energy_and_saved_speeds(record):
    expected = [548.82252, 281.13342, 2309.74335]
    for case, last in zip(record["cases"], expected, strict=True):
        r = case["rate"]
        assert stability.kick(r, 0., 0.)[1] == pytest.approx(case["kick_work_floor"])
        for row in case["kicks"]:
            t, v, dv = row["time"], row["free_speed"], row["delta_speed"]
            assert v <= 2*np.sinh(r*t)/r
            assert -2*exp(r*t)-r*dv == pytest.approx(0.)
            assert ((v+dv)**2-v*v)/2 == pytest.approx(row["work"])
            assert row["work"] >= case["kick_work_floor"]
        assert case["kicks"][-1]["work"] == pytest.approx(last)


def test_half_rate_against_complex_flight_response(record):
    mu, u, v, w = sky(64)
    for case in record["cases"]:
        load, s = case["intensity_per_tension"], case["half_rate"]
        value = 0.
        for delay, phase, _ in flight(.5, mu, u, v)[1:]:
            value += np.sum(2*w*mu**3*response_one(s, delay, phase, 4., 0.).real)
        at_s = stability.required_response(s, load, 64)
        assert at_s == pytest.approx(2-s*s-load*value, abs=2.e-13)
        assert stability.required_response(.75*s, load, 64) > at_s
        assert at_s > stability.required_response(1.25*s, load, 64)
        assert case["half_rate_grid_change"] < 4.e-6


def test_report_and_provenance(record):
    json.dumps(record, allow_nan=False)
    assert not record["physical_prediction"]
    seed, prior = read("seed_flow"), read("forward_pressure")
    seed["results"]["launch"]["cases"][0]["rate"] *= 1.1
    with pytest.raises(ValueError, match="paired growth"):
        stability.audit(seed, prior)


def test_energy_versus_jump_size_with_independent_access_to_the_sky(record):
    # In an orthonormal basis aligned with the decaying direction, the
    # inaccessible angle in the perpendicular space drops out of the cost.
    axis = np.array([np.sqrt(2.), 0.])
    for row in record["cases"]:
        r = row["rate"]
        for sample in row["kicks"]:
            scale = exp(r*sample["time"])
            data = sample["joint_jump"]
            q = data["position"]
            assert q >= data["position_floor"]
            parallel = np.sqrt(2.)*(q-scale)
            initial = np.array([parallel, np.sqrt(2*(q*q-1)-parallel**2)])
            for jump, size, cost in (
                    (q*axis-initial, "norm_at_minimum_work", "minimum_net_work"),
                    (scale*axis, "minimum_norm", "work_at_minimum_norm")):
                terminal = initial+jump
                assert terminal@axis == pytest.approx(2*q)
                assert np.linalg.norm(jump) == pytest.approx(data[size])
                assert (terminal@terminal-initial@initial)/2 == pytest.approx(data[cost])
