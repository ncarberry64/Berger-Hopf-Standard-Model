"""Joint constraints and restart checks for the unsteered continuation."""
from fractions import Fraction as Q
import json

import numpy as np
import pytest

from bhsm.systems import recurrence_levels as levels, recurrence_live as live
from bhsm.systems import recurrence_joint as joint, recurrence_kick as kick
from bhsm.systems.organize_flow import environment
from bhsm.systems.preparation_history import errors
from scripts import bhsm_recurrence as driver, bhsm_recurrence_history as saved


@pytest.fixture(scope="module")
def history():
    return driver.load_history()


@pytest.fixture(scope="module")
def layer():
    return environment(saved.load(saved.ROOT, saved.ELECTRON), 5, 7, 10)


def test_modulated_budget_uses_relative_work(layer):
    m = layer.inventory
    a = np.array([0., 1., 3.])
    data = dict(norm=1+0*a, first=m+0*a, second=-m+0*a, total=5+0*a, charged=1+3*a,
                angular_work=-10+a, pressure_work=45+2*a)
    assert max(errors(layer, data).values()) == 0
    data["charged"][2] += .5
    assert errors(layer, data)["work"] == .5


def test_vertex_ranks_and_charge_floor():
    result, table = levels.proof()
    assert [Q(v["determinant"]) for v in result["minors"]] == [
        Q(-43336375, 20469449), Q(38150, 265837), Q(35, 132)]
    assert result["equality"] == [(-3, 2)]
    for k in range(-3, 4):
        n, q, _ = table[k, k]
        assert n > 0 and q >= Q(11, 128)*n
    assert table[0, 0][1]/table[0, 0][0] == Q(31, 32)


def test_actual_occupations_not_in_free_family(layer, history):
    _, modes, band = live.coordinates(layer)
    for segment in ("early", "late"):
        end = history[segment]["restart"]
        column, _ = live.column(layer, live.loaded(layer, end))
        a = abs(modes[:, band].T@column[:layer.r.a.m])**2
        assert np.count_nonzero(a > .01) > 2
        assert 0 < 1-a.sum() < .03


def test_weight_sign_for_arbitrary_relative_phase(layer):
    rng = np.random.default_rng(26)
    n = layer.r.size
    for p in (.4, .625, .8, 1.):
        z = rng.normal(size=n)+1j*rng.normal(size=n)
        z[0] = 0
        z *= np.sqrt(1-p)/np.linalg.norm(z)
        z[0] = np.sqrt(p)
        actual = 1-2*np.vdot(z, layer.r.mass@z).real
        assert actual >= joint.geometric_floor(p)-1.e-11
    assert joint.geometric_floor(.624) < 0 < joint.geometric_floor(.6241)


def test_window_coverage_and_pressure_checks(history):
    data = history["early"]["periods"]+history["late"]["periods"]
    assert [x["turn"] for x in data] == list(range(37, 289))
    assert all(x["contact"] > 0 and x["shear"] > 0 for x in data)
    assert all(x["checks"]["pressure"] < 1.e-6 and x["checks"]["maxwell"] < 1.e-7
               for x in data)
    for a, b in zip(data, data[1:]):
        assert abs(b["live"]+b["total_loss"]-a["live"]-a["total_loss"]) < 2.e-7


def test_phase_changes_leave_parent_saved(layer, history):
    data = history["early"]["restart"]
    r = 2*layer.r.size
    before = np.array(data["state"])
    changed = kick.rotate(layer, data, .05)
    after = np.array(changed["state"])
    assert abs(np.linalg.norm(before[:r])-np.linalg.norm(after[:r])) < 1.e-12
    assert np.linalg.norm(before[:r]-after[:r]) > 0
    assert np.array_equal(before[r:], after[r:]) and data["trace"] == changed["trace"]


def test_refinement_preserves_knots(history):
    a = history["late"]["restart"]
    b = live.refine(a)
    assert b["model"]["cells"] == 384 and b["state"] == a["state"]
    assert np.max(abs(np.array(a["trace"])-np.array(b["trace"])[::2])) < 1.e-11


def test_angular_and_charge_conditions_checked_separately(layer, history):
    result = joint.audit(saved.load(saved.ROOT, saved.ELECTRON), history)
    assert result["last_nonpositive"] == {"contrast": 59, "centroid": 44}
    assert result["separation"]["contrast"]["minimum_estimate"] > .4
    assert result["full"]["checks"]["angular"] < 1.e-10
    assert result["last36"]["ranges"]["all_second"][0] > 2
    assert result["fourth_magnitude_mismatch_min"] > .13
    assert result["last36"]["relative_mean_residual"] < .001
    assert not result["self_sustaining_cycle_observed"]


def test_numerical_provenance(history):
    record = json.loads((driver.ROOT/driver.OUTPUT).read_bytes())
    assert record["inputs_sha256_lf"][driver.HISTORY.as_posix()] == driver.DIGEST
    assert history["checkpoint"] == record["checkpoint"]
    assert not record["physical_prediction"] and not record["FULL_BHSM_COMPLETE"]
    for key in ("early", "late"):
        assert history[key]["late_refinement"]["contact"] < 1.e-8
        assert history[key]["late_refinement"]["contrast"] < .002
