"""Independent clocks, stress identity and saved three-mode coupling checks."""
from copy import deepcopy
import json
from math import atan, cos, exp, expm1, log, pi, sin, sqrt
from pathlib import Path

import numpy as np
import pytest
from scipy.integrate import quad, solve_ivp

from bhsm.systems import parent_residence as pr
from bhsm.systems.passage_modes import Path as Cap


def record(name):
    return json.loads((Path(__file__).resolve().parents[1]/"artifacts"/"systems"/name).read_bytes())


@pytest.fixture(scope="module")
def passage():
    return record("passage.json")


@pytest.mark.parametrize("ratio,epsilon", [
    (2., 1.), (2.858, 1.), (47.32, 1.), (47.32, .03), (2.858, 1.e-14), (1.3, 2.),
])
def test_constant_trace_speed_law(ratio, epsilon):
    """The constant-margin history saturates the clock, and the dust weighted bound."""
    t_max, b_max = pr.leg_limits(ratio, epsilon)
    # Set x^2 = log(Rmax/R) to remove the integrable singularity at the turn.
    def time(x):
        return 2*x/sqrt(expm1(epsilon*x*x))
    limit = sqrt(log(ratio))
    elapsed = quad(time, 0., limit)[0]
    weighted = quad(lambda x: exp(x*x)/ratio*time(x), 0., limit)[0]
    assert elapsed == pytest.approx(t_max, rel=3.e-14)
    assert weighted <= b_max*(1+1.e-13)
    if epsilon == 1.:
        assert weighted == pytest.approx(b_max, rel=1.e-13)
    assert weighted <= sqrt(2/epsilon)


def test_feedback_compatible_time_and_energy():
    """Integrate backwards from rest with a nonconstant nonnegative trace."""
    def history(t, state):
        z, u, energy, weighted = state
        trace = energy*(.3+.2*cos(t+z))
        return -u, (energy+trace)/(2*exp(z)), u*trace, exp(-z)
    # Units kappa/(6*pi^2)=1, turn radius and total turn energy equal one.
    z, u, energy, weighted = solve_ivp(history, (0., 1.3), [0., 0., 1., 0.],
                                      rtol=1.e-11, atol=1.e-13).y[:, -1]
    assert energy == pytest.approx((1+u*u)*exp(z), rel=1.e-10)
    duration, limit = pr.leg_limits(exp(-z))
    assert 1.3 < duration and weighted*exp(z) < limit
    assert 2*atan(u) > 1.3


def test_nearly_static_midpoint_and_inverse_pressure():
    width = log((1+pr.BRACKET)/(1-pr.BRACKET))
    # Quadratic log radius spanning the entire bracket has constant -2 z''.
    t = 17.
    assert pr.residence_margin(t) == pytest.approx(16*width/t**2, rel=1.e-12)
    # Arbitrarily long dwell, varying acceleration and a reversal of acceleration.
    def z(s):
        return .5*width*cos(4*s/t)
    def product(s):
        return width*(4/t)**2*cos(4*s/t)
    average = quad(lambda s: 4*min(s, t-s)*product(s)/t**2, 0., t)[0]
    assert average == pytest.approx(16*(z(t/2)-(z(0)+z(t))/2)/t**2, rel=1.e-12)
    assert abs(average) <= pr.residence_margin(t)


@pytest.mark.parametrize("key", ["tau_1", "tau_0.1", "mu_1", "mu_0.1"])
def test_population_transfer_and_inverse_thresholds(passage, key):
    data = pr.audit(passage)
    assert not data["physical_prediction"] and not data["history_selected_by_action"]
    assert json.loads(json.dumps(data, allow_nan=False)) == data
    row = data["runs"][key]
    heavy, scale = key.split("_")
    cap = Cap.saved(record("weak.json"), heavy, float(scale))
    launch, ratio, rate = row["launch_vR"], row["turn_ratio"], row["coupling_ceiling_at_launch"]
    assert launch == pytest.approx(cap.initial)
    for a in (launch, *(s["vR"] for s in row["stations"].values()), launch*ratio):
        block = cap.state(a)
        n = block.n
        cross = block.h[:n, n:]
        assert np.linalg.norm(cross, ord=2) < rate*launch/a
        # Only the matter-field block contributes to the internal current.
        op = block.parts()[2]
        current = 1j*(block.h@op-op@block.h)
        assert np.linalg.norm(current[:n, n:], ord=2) < 8*rate*(launch/a)**2
        assert not current[n:, n:].any()
    # Invert the integral independently using the log-radius variable.
    j = quad(lambda t: 2*exp(t*t)/ratio, 0., sqrt(log(ratio)))[0]
    for legs, label in ((1, "outward"), (2, "round_trip")):
        saved = row["saved_turn"][label]
        generic = row["any_turn"][label]
        margin = saved["epsilon_for_half_loading_at_most"]
        assert margin < generic["epsilon_for_half_loading_at_most"] < .00051
        assert legs*j/sqrt(margin) == pytest.approx(row["minimum_conformal_time_to_half_load"])
        p = saved["field_probability_ceiling"]
        assert 0 < p < generic["field_probability_ceiling"] < .00016
        assert p == pytest.approx(sin(2*legs*sqrt(ratio-1)*rate/ratio)**2)
        energy = saved["field_energy_and_absolute_exchange_ceiling"]
        assert energy == pytest.approx(8*p/1.5)
        assert energy < .00075
    assert row["stations"]["e"]["weighted_stress_magnitude_ceiling"] < 1.15e-15
    field = row["stations"]["field"]
    assert (data["nonnegative_pressure_conformal_time_in_one_bracket_at_most"]
            < row["minimum_time_to_half_load_inside_field_bracket_from_empty"]
            < field["saved_conformal_hold"])
    assert field["weighted_stress_magnitude_ceiling"] < (
        row["epsilon_for_half_loading_inside_field_bracket_from_empty_at_most"])


def test_guard_saved_scope_and_normalization(passage):
    changed = deepcopy(passage)
    cycle = changed["results"]["cycle"]
    cycle["history_selected_by_action"] = True
    with pytest.raises(ValueError, match="projection and scope"):
        pr.audit(changed)
    cycle["history_selected_by_action"] = False
    cycle["conformal_time_per_log_radius"] *= 2
    with pytest.raises(ValueError, match="norm or ramp"):
        pr.audit(changed)


def test_refuse_nonpositive_margin_and_invalid_interval():
    with pytest.raises(ValueError):
        pr.leg_limits(2., 0.)
    with pytest.raises(ValueError):
        pr.leg_limits(.5)
    with pytest.raises(ValueError):
        pr.residence_margin(0.)
