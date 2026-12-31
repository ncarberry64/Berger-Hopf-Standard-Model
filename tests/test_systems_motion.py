"""Links between the local equation, pressure tests and saved return probes."""
import json

import numpy as np
import pytest

from scripts import bhsm_motion as study


@pytest.fixture(scope="module")
def data():
    return json.loads((study.ROOT/study.OUTPUT).read_bytes())


def test_joint_and_scope(data):
    inputs = {k: study.load(study.ROOT, k) for k in study.INPUTS}
    assert data["inputs_sha256_lf"] == study.INPUTS
    assert not any(data[k] for k in ("FULL_BHSM_COMPLETE", "formal_promotion", "physical_prediction"))
    d = data["results"]
    assert set(d) == set(study.SECTIONS)
    assert d["joint"] == study.integrate(inputs[study.PASSAGE], inputs[study.MEAN], d)
    assert d["pressure"]["saved_states_checked"] == 100
    assert not d["joint"]["full_parent_clock_derived"]


@pytest.mark.parametrize("name", study.INPUTS)
def test_altered_input(tmp_path, name):
    p = tmp_path/name
    p.parent.mkdir(parents=True)
    p.write_text("{}")
    with pytest.raises(ValueError, match="changed motion"):
        study.load(tmp_path, name)


def test_inherited_amplitudes_and_return(data):
    prior = study.load(study.ROOT, study.PASSAGE)["results"]["cycle"]["runs"]
    runs = data["results"]["timing"]["runs"]
    for h in ("mu", "tau"):
        for branch, key in (("immediate", "no_pause_path"), ("delayed", "pause_path_after_turn")):
            old = prior[h+"_1"][key]["inward_field"]
            test = runs[h+"_loaded_"+branch]
            a, b = (test["stations"][k] for k in ("launch", "finish"))
            assert np.max(abs(np.array(old["amplitudes"], float)-a["amplitudes"])) < 1.e-9
            assert abs(a["heavy"]-b["heavy"]) < .001
            assert b["heavy"] < test["conditional_join_bound"]["heavy_probability_at_most"] < .55
            assert b["scale_to_field"] > 0


def test_dynamic_crossings_and_work(data):
    runs = data["results"]["timing"]["runs"]
    assert len(runs) == 14
    for name, test in runs.items():
        start, end = [test["stations"][k] for k in ("launch", "finish")]
        assert abs(end["energy"]-start["energy"]-end["work_on_contents"]) < 1.e-7
        assert abs(end["field_energy"]-start["field_energy"]-end["internal_to_field"]
                   -end["scale_to_field"]-end["scalar_to_field"]) < 1.e-7
        assert test["max_refinement_change"] < 1.e-5
        assert test["peak_scalar_change_solver_nodes"] < 1.e-8
        assert test["checks_81_samples"]["min_trace_over_energy"] > .09
        if name.endswith("_closed"):
            events = test["stations"]
            order = [events[k]["tau"] for k in ("out_field", "out_e", "turn", "in_e", "in_field")]
            assert order == sorted(order)
            assert end["heavy"] > .99999
    assert "out_field" not in runs["mu_same_strength"]["stations"]
    assert runs["tau_expand"]["stations"]["out_field"]["tau"] > (
        runs["tau_orbit_weight"]["stations"]["out_field"]["tau"])


def test_local_pressure_and_reach(data):
    from bhsm.systems import parent_clock, parent_mean
    result = data["results"]["timing"]
    law = parent_mean.Join.saved(study.load(study.ROOT, study.MEAN))
    for key, budget in result["local_budget"].items():
        stations = result["runs"][key]["stations"]
        limit = budget["maximum_radius_ratio_if_contents_do_not_gain"]
        assert 1.22 < limit < 1.45 < stations["out_field"]["radius"]
        weight = budget["source_weight"]
        j = 2*law.initial*limit
        minimum = 2*parent_clock._station(j, limit)["extra_positive_bulk_floor_orbit_integrated_per_cap"]
        available = (2*parent_mean.cap_volume(j)*law.shear/j**14
                     +weight*stations["launch"]["energy"]/law.initial)
        assert minimum == pytest.approx(available, rel=1.e-8)
        row = budget["stations"]["out_field"]
        assert row["fraction_available"] < .13
        assert row["maximum_log_radius_average_Pi_for_reach"] < -30
        assert row["two_cap_requirement"] > row["shear_budget"]+row["contents_budget"]
