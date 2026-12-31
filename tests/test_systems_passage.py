"""Audit pinned inputs, saved complex states, clocks and work signs."""
import json

import numpy as np
import pytest

from scripts import bhsm_passage as study


@pytest.fixture(scope="module")
def record():
    return json.loads((study.ROOT/study.OUTPUT).read_bytes())


def test_scope_and_inputs(record):
    for name in study.INPUTS:
        assert study.load(study.ROOT, name)["physical_prediction"] is False
    assert record["inputs_sha256_lf"] == study.INPUTS
    assert not any(record[k] for k in ("formal_promotion", "physical_prediction", "FULL_BHSM_COMPLETE"))
    assert study.integrate(record["results"], study.load(study.ROOT, study.TRANSITIONS)) == (
        record["results"]["joint"])


@pytest.mark.parametrize("name", study.INPUTS)
def test_changed_input_fails(tmp_path, name):
    p = tmp_path/name
    p.parent.mkdir(parents=True)
    p.write_bytes(b"{}")
    with pytest.raises(ValueError, match="changed passage input"):
        study.load(tmp_path, name)


def test_path_entries_and_pauses(record):
    runs = record["results"]["cycle"]["runs"]
    assert set(runs) == {"mu_1", "mu_0.1", "tau_1", "tau_0.1"}
    for run in runs.values():
        first = run["no_pause_path"]
        for segment in (first, run["pause_path_after_turn"], run["no_holds_path"]):
            for s in segment.values():
                a = np.array(s["amplitudes"], float)@np.array([1., 1j])
                assert abs(np.vdot(a, a)-1) < 2.e-10
                np.testing.assert_allclose(abs(a)**2, np.array(s["probabilities"], float),
                                           rtol=1.e-7, atol=1.e-20)
        for key in ("no_pause", "half_cycle_pause"):
            turn = first["turn"]
            c = np.array(turn["coefficients"], float)@np.array([1., 1j])
            f = np.array(turn["frequencies"], float)
            t = 0 if key == "no_pause" else float(run["extra_pause"])
            p = float(run[key]["heavy_probability_at_finish"])
            assert abs(abs(c@np.exp(-1j*f*t))**2-p) < 1.e-7
        assert float(run["no_holds"]["heavy_probability_at_finish"]) > .9998
        assert max(map(float, run["maximum_absolute_changes"].values())) < .001
    assert float(runs["mu_1"]["crossings"]["e"]["exchange_magnitude"]) > 0


def test_distinct_ways_to_return_energy(record):
    runs = record["results"]["cycle"]["runs"]
    tau = runs["tau_1"]
    for key in ("no_pause", "half_cycle_pause"):
        d = {k: float(v) for k, v in tau[key].items()}
        assert d["field_work_out_between_matches"] > .072
        assert abs(d["field_energy_after_first_hold"]-d["field_work_out_between_matches"]
                   +d["net_transfer_into_field_between_matches"]
                   -d["field_energy_before_first_three_body_hold"]) < 2.e-8
        assert (d["field_return_at_inward_hold"] > 0) == (key == "half_cycle_pause")
    e, mu = [np.array(runs["tau_0.1"]["later_holds_energy_change"][k], float)
             for k in ("e", "mu")]
    assert e[1] > .18 and mu[1] > .09 and max(abs(e[2]), abs(mu[2])) < .00004
    assert abs(e.sum())+abs(mu.sum()) < 1.e-7
