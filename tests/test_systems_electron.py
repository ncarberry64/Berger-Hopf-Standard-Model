"""Cross-section and provenance checks for the electron experiment."""
from fractions import Fraction as Q
import json
from pathlib import Path

import pytest

from scripts import bhsm_electron as study


@pytest.fixture(scope="module")
def record():
    return json.loads((Path(__file__).resolve().parents[1]/study.OUTPUT).read_bytes())


def test_provenance_and_limits(record, tmp_path):
    assert record["checkpoint"].startswith("10e30231")
    assert len(record["inputs_sha256_lf"]) == 4
    assert record["inputs_sha256_lf"] == study.PINNED
    assert not any(record[k] for k in ("physical_electron_derived", "physical_three_family_count_derived",
                                      "pole_balance_established", "full_parent_solution", "physical_prediction"))
    for key in study.PINNED:
        item = tmp_path/key
        item.parent.mkdir(parents=True, exist_ok=True)
        item.write_text("{}")
        with pytest.raises(ValueError, match="changed checkpoint input "+key):
            study.inputs(tmp_path)
        item.write_bytes((study.ROOT/key).read_bytes())


def test_mass_ranking_is_inherited(record):
    a = record["results"]
    assert a["families"]["lightest_retained_tree_mass"] == a["hopf"]["minimum_given_retained_masses"] == "e"
    assert not a["families"]["physical_three_family_count_derived"]
    for row in a["hopf"]["common_field_rank"]:
        t = Q(row["minimizing_t"])
        q = Q(row["pair_at_spatial_zero_times_radius"])/2
        assert Q("-1.5") < t < 0
        assert Q(row["pair_plus_field_times_radius"])**2 < 4*(q*q+Q(9, 4))
    assert not a["hopf"]["electron_identified"]
    assert not a["surface"]["physical_action_selected"]


def test_static_and_periodic_signs_agree_for_constant_sources(record):
    data = record["results"]
    stats = data["electron"]["static_relative_equilibrium"]
    periodic = data["pressure"]["projected_periodic_source"]
    assert Q(stats["gamma"]) < Q(periodic["conditional_mean_gamma_ceiling"])
    assert Q(stats["pressure_trace"]) > Q(periodic["conditional_mean_trace_floor"])
    a = Q(data["electron"]["moment_per_trace"])
    b = Q(periodic["quadrature_witness"]["B"])
    assert -Q(stats["required_other_moment"]) >= a*Q(stats["pressure_trace"])-b*Q(stats["gamma"])/2 > 0
    assert not periodic["periodic_means_inferred_from_initial_values"]
