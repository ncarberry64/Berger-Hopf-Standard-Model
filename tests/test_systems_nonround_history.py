"""Saved child orientation, clock, action derivatives and profile checks."""
import json
from math import exp, pi, sin, sqrt
from pathlib import Path

import numpy as np
import pytest
from scipy.integrate import quad

from bhsm.systems import nonround_history as nh


def inputs():
    base = Path(__file__).resolve().parents[1]/"artifacts"/"n12_direct_checkpoint"
    certificate = json.loads((base/"BHSM_N12_COMPLETE_PERSISTENT_CHILD_CERTIFICATE.json").read_bytes())
    witness = json.loads((base/"BHSM_N12_POSITIVE_DURATION_PERSISTENCE_WITNESS.json").read_bytes())
    with np.load(base/"BHSM_N12_COMPLETE_PERSISTENT_CHILD_STATE.npz") as data:
        state = data["state"]
    return certificate, witness, state


def test_orientation_clock_and_geometry():
    certificate, witness, state = inputs()
    start, finish = nh.endpoints(witness, state)
    assert np.array_equal(start, state[98:])
    with pytest.raises(ValueError, match="outgoing child lapse"):
        nh.endpoints(witness, np.roll(state, 98))
    launch = nh.boundary(start)
    assert launch["R4"] == pytest.approx(1.00233422010948)
    assert launch["lapse"] > 1 > nh.boundary(state[:98])["lapse"]
    assert launch["dA_dproper"] > 0 > launch["dB_dproper"]
    assert launch["dR4_dproper"] > 0 == launch["normal_speed"]
    assert launch["R4"]**-2 == pytest.approx(launch["A"]**-2+launch["B"]**-2)
    step = np.zeros(98)
    step[:37] = 1.e-6*start[37:74]
    left, right = nh.boundary(start-step), nh.boundary(start+step)
    for key in ("R4", "fiber", "A", "B"):
        difference = (right[key]-left[key])/(2.e-6*launch["lapse"])
        assert difference == pytest.approx(launch["d"+key+"_dproper"], rel=1.e-7)
    data = nh.audit(certificate, witness, state)
    assert json.loads(json.dumps(data, allow_nan=False)) == data
    duration = data["source"]["boundary_proper_duration"]
    assert abs((nh.boundary(finish)["R4"]-launch["R4"])/duration-launch["dR4_dproper"]) < 1.e-6
    assert not data["physical_prediction"] and not data["charged_feedback_in_archive"]
    witness["fine_evolution"]["rows"][7]["child_proper_time"] *= 2
    with pytest.raises(ValueError, match="boundary clock"):
        nh.audit(certificate, witness, state)


@pytest.mark.parametrize("offset", [0., 1.e-3])
def test_against_retained_full_action_and_unretained_rows(offset):
    from bhsm.interface.aether_n3_exact_full_local_action_jet_v17_60 import exact_full_action_jet_at_state
    _, witness, state = inputs()
    vector = nh.endpoints(witness, state)[1]+offset*np.sin(np.arange(98))
    d = nh.local(vector)
    q, v, m = nh._split(vector)
    jet = exact_full_action_jet_at_state(12, q, v, m, points=96)
    assert d["canonical_energy"] == pytest.approx(v@jet.gradient[37:74]-jet.value, abs=2.e-11)
    np.testing.assert_allclose(d["lapse"]+d["shift"], jet.gradient[74:], atol=2.e-11)
    assert d["probe"] == pytest.approx(np.dot([5, 32, 27], jet.gradient[74:77])/64, abs=2.e-11)
    if offset:
        assert abs(d["canonical_energy"]+d["uniform"]) > 1.e-6
    else:
        # Independently evaluate the two tests immediately outside the chart
        # by zero extension, leaving all 12-mode fields unchanged.
        larger = exact_full_action_jet_at_state(
            13, np.insert(q, [13, 25, 37], 0.), np.insert(v, [13, 25, 37], 0.),
            np.insert(m, [12, 24], 0.), points=96)
        assert d["omitted_lapse_13"] == pytest.approx(larger.gradient[92], abs=2.e-11)
        assert d["omitted_shift_12"] == pytest.approx(larger.gradient[-1], abs=2.e-11)
        assert d["omitted_lapse_13"] > .7 and d["omitted_shift_12"] > .7


def test_proper_fraction_independent_quadrature_and_round_limit():
    _, _, state = inputs()
    q, _, m = nh._split(state[98:])
    chi, weights = nh._grid(96)[:2]

    def integral(upper):
        return quad(lambda x: nh._clock(q, m, x)["C"]*sin(2*x)**2,
                    0., upper, epsabs=1.e-12)[0]

    total = integral(pi/4)
    samples = nh._proper_fraction(q, chi, weights, total)
    for i in (13, 56, 88):
        assert samples[i] == pytest.approx(integral(chi[i])/total, abs=1.e-12)
    flat = np.zeros(98)
    old = nh.local(flat)
    new = nh.local(flat, proper_profile=True)
    assert old["probe"] < 0
    assert old["probe"] == pytest.approx(new["probe"], abs=1.e-12)
    assert old["flow"]["proper_length_response_midpoint_slope_ratio"] == pytest.approx(1.)


def test_shift_obstruction_even_after_free_strengths():
    certificate, witness, state = inputs()
    data = nh.audit(certificate, witness, state)
    for key, vector in zip(("birth", "fine_endpoint"), nh.endpoints(witness, state)):
        row = data[key]
        retained = row["retained"]
        assert abs(retained["probe"]) < 1.e-11
        assert retained["parts"]["expansion"]["probe"] > .9
        assert retained["parts"]["shear"]["probe"] < -.4
        assert min(retained["flow"]["midpoint"]["null_rates"]) > .53
        changed = row["proper_profile_test"]["fixed_endpoint_median"]
        assert .028 < changed["canonical_energy"] < .029
        assert changed["shift"][0] < -.046
        raw = nh.local(vector, proper_profile=True)
        matrix = np.asarray(raw["shift_columns"])
        geometry = np.asarray(raw["parts"]["expansion"]["shift"])+raw["parts"]["shear"]["shift"]
        probe = row["proper_profile_test"]["free_normalization_and_strengths"]
        test = np.asarray(probe["unit_shift_test"])
        assert np.linalg.norm(test) == pytest.approx(1.)
        assert np.linalg.norm(test@matrix) < 1.e-9
        assert geometry@test == pytest.approx(probe["minimum_shift_residual_norm"], abs=1.e-10)
        assert geometry@test/sqrt(12) > .000727
        # Repeat with the unscaled columns and QR, independent of least squares.
        basis = np.linalg.qr(matrix)[0]
        gap = np.linalg.norm(geometry-basis@(basis.T@geometry))
        assert gap == pytest.approx(row["quadrature_192"]["proper_profile_min_shift_residual_norm"],
                                    abs=1.e-10)
        # Check a conservative perturbation margin in normalized column units.
        eps = 1.e-6
        gain = (np.linalg.norm(geometry)+eps)/(probe["normalized_column_min_singular"]-eps)
        assert gap-eps*(1+gain) > .002
