"""System checks, counterexamples and integrity of the weak-current result."""
from copy import deepcopy
from fractions import Fraction as Q
from math import sqrt

import pytest

from scripts import bhsm_weak as study
from bhsm.systems import weak_history, weak_levels, weak_rates


@pytest.fixture(scope="module")
def saved():
    return study.audit()


def test_single_commit_and_scope(saved):
    assert study.encode(saved) == (study.ROOT/study.OUT).read_bytes().replace(b"\r\n", b"\n")
    assert not saved["FULL_BHSM_COMPLETE"] and not saved["formal_promotion"]
    assert len(saved["requirements"]) == 18
    assert all(not v["physical_prediction"] for v in saved["results"].values())
    assert not saved["requirements"]["GATE7_PHYSICAL_BACKGROUND"]["conditional_checks"]
    assert not saved["results"]["local"]["applicable_to_weak_couplings_without_attachment"]


def test_reject_changed_input(tmp_path):
    dest = tmp_path/study.LOCAL
    dest.parent.mkdir(parents=True)
    dest.write_bytes(b"{}\n")
    with pytest.raises(ValueError, match="changed input"):
        study.load(tmp_path, study.LOCAL.as_posix())


def test_marking_physical_results_is_rejected(saved):
    m = study.load(study.ROOT, study.MATRIX)
    b = study.load(study.ROOT, "artifacts/systems/baseline.json")
    changed = deepcopy(saved["results"])
    changed["rates"]["physical_prediction"] = True
    with pytest.raises(ValueError, match="physical classification"):
        study.release_rows(m, b, changed)
    m["records"][0]["physical_prediction_materialized"] = True
    with pytest.raises(ValueError, match="physical classification"):
        study.release_rows(m, b, saved["results"])


def test_wrong_family_and_coupling_rejected(saved):
    baseline = study.load(study.ROOT, "artifacts/systems/baseline.json")
    match = deepcopy(saved["results"]["matching"])
    match["single"]["PL_pair_times_v2"] = "4"
    with pytest.raises(ValueError):
        weak_rates.inputs(baseline, match)
    baseline["results"]["family"]["kernel"]["inputs"]["order"].reverse()
    with pytest.raises(ValueError):
        weak_rates.inputs(baseline, saved["results"]["matching"])


def test_three_widths_do_not_measure_three_self_couplings(saved):
    inverse = saved["results"]["inverse"]
    assert set(inverse["width_and_cross_section_multipliers"].values()) == {"1"}
    assert not inverse["hidden_self_coupling_example"]["universal"]
    assert inverse["minimum_total_diagonal_excess_for_this_deficit"] == "3"
    assert saved["results"]["mixing"]["sum_off_diagonal"] == "0"


@pytest.mark.parametrize("r", [Q(0), Q(1, 50000), Q(1, 3), Q(9, 10)])
def test_first_resonance(r):
    x = weak_levels.threshold2(r)
    def energy_gap(x):
        return sqrt(x+2.25)-sqrt(r*x+2.25)-3
    assert energy_gap(.999*x) < 0 < energy_gap(1.001*x)
    assert abs(energy_gap(x)) < 1.e-13
    h, l = weak_levels.energies(r)
    assert h == l+3


def test_integrated_spin_selection(saved):
    assert weak_levels.contractions() == {(1, 1): 0, (1, -1): 8, (-1, 1): 2, (-1, -1): 0}
    levels = saved["results"]["levels"]["channels"]
    for row in levels.values():
        result = row["resonant_R_squared_times_spin_summed_matrix_element_squared"]
        assert result["++"] == result["--"] == "0"
        assert 0 < Q(result["-+"]) < Q(result["+-"])
    assert 47 < float(levels["mu_e"]["first_vR_over_reference_vR"]) < 48


def test_no_finite_time_rate(saved):
    history = saved["results"]["history"]
    assert not history["decay_probability_or_lifetime"]
    for row in history["channels"].values():
        lo = Q(row["single_Born_amplitude_abs_lower_bound"])
        hi = Q(row["single_Born_amplitude_abs_upper_bound"])
        assert Q("1e-11") < lo < hi < Q("8e-10")
    path = study.load(study.ROOT, "artifacts/systems/slice_path.json")
    y = {k: Q(v) for k, v in saved["results"]["rates"]["inputs_Y"].items()}
    path["duration"] = "0.5"
    with pytest.raises(ValueError, match="history length"):
        weak_history.reference_bounds(y, path)
