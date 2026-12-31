"""Cross-check the saved trajectories without replaying completed passages."""
import copy
import json

import numpy as np
import pytest

from scripts import bhsm_nonround as driver
from bhsm.systems.nonround_source import Source
from bhsm.systems.nonround_flow import Coupled

DATA = json.loads((driver.ROOT/driver.OUTPUT).read_bytes())
RESULTS = DATA["results"]
FLOW = RESULTS["flow"]
RUNS = FLOW["runs"]


def test_inputs_and_scope(tmp_path):
    for name in driver.INPUTS:
        driver.load(driver.ROOT, name)
    for name in [driver.STATE, driver.WITNESS]:
        path = tmp_path/name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes((driver.ROOT/name).read_bytes()+b" ")
        with pytest.raises(ValueError, match="changed nonround input"):
            driver.load(tmp_path, name)
    assert DATA["inputs_sha256_lf_except_binary"] == driver.INPUTS
    assert not any(DATA[k] for k in ("formal_promotion", "physical_prediction", "FULL_BHSM_COMPLETE"))
    assert not any(FLOW[k] for k in ("verified_continuum_history", "endpoint_time_converged_in_shape_order",
                                     "freeze_after_clock_fold", "continuation_past_fold"))
    source = {k: v for k, v in RESULTS.items() if k != "joint"}
    motion = driver.load(driver.ROOT, driver.MOTION)
    assert driver.integrate(source, motion) == RESULTS["joint"]
    altered = copy.deepcopy(source)
    altered["flow"]["runs"]["tau_delayed"]["start"]["heavy"] += .01
    with pytest.raises(ValueError, match="imported delayed"):
        driver.integrate(altered, motion)


@pytest.mark.parametrize("name", sorted(RUNS))
def test_forward_clocks_signed_charge_and_work(name):
    row = RUNS[name]
    x, y = row["start"], row["finish"]
    a = np.asarray(row["trace"])
    assert a.shape[1] == len(FLOW["trace_order"].split())
    assert np.all(np.diff(a[:, :3], axis=0) > 0)
    assert a[-1, 2] == y["conformal_time"] and a[-1, 3] == y["heavy"]
    assert max(abs(a[:, 3]-x["heavy"])) < (2.e-12 if name.endswith("empty") else 2.e-7)
    for state in (x, y):
        diff = state["positive_reference"]-state["negative_reference"]
        assert abs(diff-state["field_charge"]) < 1.e-12
        assert abs(state["heavy"]+state["exits"]+diff-1) < 1.e-12
        assert abs(state["gravity_probe"]+state["source_probe"]) < 1.e-8
        assert state["max_constraint"] < 1.e-8
        assert state["boundary"]["normal_speed"] == 0
        assert min(state["flow"]["midpoint"]["null_rates"]) > 0
        assert abs(sum(q["normal"] for q in state["radial_quarters"].values())
                   -state["normal_bulk"]) < 1.e-10
    assert abs(y["energy"]-x["energy"]-sum(y["work_"+n] for n in ("lapse", "shape", "shift"))) < 1.e-8
    assert y["boundary"]["A"] > x["boundary"]["A"]
    assert y["boundary"]["B"] < x["boundary"]["B"]
    assert y["boundary"]["R4"] > x["boundary"]["R4"]
    assert row["constraint_and_fold"]["max_constraint"] < 1.e-8
    left, right = row["constraint_and_fold"]["time_slopes_either_side"]
    assert left > 0 > right


def test_direct_acceleration_compatibility_at_limit():
    endpoint = np.array(driver.load(driver.ROOT, driver.WITNESS)["fine_evolution"]["final_state"])
    model = Coupled(Source(endpoint, driver.load(driver.ROOT, driver.WEAK),
                          driver.load(driver.ROOT, driver.PASSAGE), "tau", "delayed", 24, 96, True, True))
    trial = RUNS["tau_delayed"]
    for key in ("initial_vector", "terminal_vector"):
        matrix, drive, _, c, _ = model.system(np.array(trial[key]))
        assert c.shape == (25,) and max(abs(c)) < 1.e-8
    _, values, vh = np.linalg.svd(matrix)
    assert values[-2] > 1.e-8
    assert np.linalg.norm(matrix@vh[-1]) < 1.e-11
    assert abs(vh[-1]@drive) > 1.e-3
    assert abs(vh[-1]@drive) == pytest.approx(trial["constraint_and_fold"]["projected_force"], rel=.001)


def test_recovery_and_resolution_are_distinct():
    for name in ("tau", "mu"):
        delayed, immediate = (RESULTS["joint"]["runs"][name+"_"+k] for k in ("delayed", "immediate"))
        assert delayed["change_in_heavy"] > 0 > immediate["change_in_heavy"]
        assert delayed["final_heavy"] < .51 < .94 < delayed["earlier_held_target_if_delayed"]
    trial = RUNS["tau_delayed"]
    assert trial["finish"]["negative_reference"] > 1.e-5
    assert min(trial["finish"][k] for k in ("omitted_lapse_13", "omitted_shift_12")) > .7
    assert FLOW["absolute_changes"]["independent_pivot"]["proper_time"] < 2.e-9
    assert FLOW["absolute_changes"]["higher_order"]["heavy"] < 4.e-9
    lengths = RESULTS["joint"]["delayed_tau_proper_durations_by_shape_order"]
    assert lengths["12"] > 2*lengths["14"] > 10*lengths["13"]
    for row in FLOW["higher_shape_tests"]:
        assert row["constraint_and_fold"]["max_constraint"] < 1.e-7
        assert max(abs(row["next_lapse"]), abs(row["next_shift"])) > .6
        assert 0 < row["heavy"]-trial["start"]["heavy"] < 1.e-7
