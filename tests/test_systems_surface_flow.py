"""Cross-check the same surface flow across the independent analytical tests."""
from fractions import Fraction as Q
import json

import mpmath as mp
import pytest

from bhsm.systems import hopf_bending as hb, obstacle_flow as ob
from scripts import bhsm_surface_flow as study


@pytest.fixture(scope="module")
def record():
    return json.loads((study.ROOT/study.OUTPUT).read_bytes())


def test_provenance_and_claims(record, tmp_path):
    assert record["checkpoint"].startswith("579747cb")
    assert len(record["inputs_sha256_lf"]) == 5
    assert record["inputs_sha256_lf"] == study.PINNED
    assert not any(record[k] for k in ("physical_spin_derived", "physical_moment_derived",
                                      "cassimere_density_derived", "pole_balance_established",
                                      "physical_prediction", "full_parent_solution"))
    for key in study.PINNED:
        item = tmp_path/key
        item.parent.mkdir(parents=True, exist_ok=True)
        item.write_text("{}")
        with pytest.raises(ValueError, match="changed checkpoint input "+key):
            study.inputs(tmp_path)
        item.write_bytes((study.ROOT/key).read_bytes())


def test_saved_and_comparison_states_separate(record):
    data = record["results"]
    a = data["saved_and_localized"]["round_electron_at_launch"]
    assert a["relative_charge_density"] == a["relative_momentum_density"] == "0"
    assert Q(a["relative_current"]) < 0
    assert Q(data["twist"]["response"]["hemisphere_flux"]) < 0
    assert not data["twist"]["particle_profile_selected"]
    assert not data["obstacle"]["intrinsic_spin_derived"]
    assert not data["spin"]["metric_only_origin_demonstrated"]
    assert not data["local"]["seed"]["regular_normal_zero_current_reproduces_seed"]


def test_distinct_spectral_observables(record):
    data = record["results"]
    pair = data["cassimere"]
    assert Q(pair["mixing_from_einstein_constraint"]) == Q(pair["mixing_from_magnetic_projection"]) > 0
    assert Q(pair["second_order_energy_coefficient"]) < 0 and not pair["compact_minus_flat_evaluated"]
    assert not data["casimir"]["bhsm_obstacle_law_derived"]


@pytest.mark.parametrize("S", ["-.5", ".5"])
def test_same_azimuthal_profile_conserves_moment_under_resizing(S):
    with mp.workdps(42):
        for b in (mp.mpf(4), mp.mpf(7)):
            p = hb.obstacle_packet(b, -1, 8, S)
            def n(r):
                return p["density_scale"]/(1+r*r/b**2)**3
            assert mp.almosteq(4*mp.pi*mp.quad(lambda r: r*r*n(r), [0, b, mp.inf]), 1)
            for r in (b/2, 3*b):
                rot = -mp.mpf(S)*mp.diff(n, r)
                assert mp.almosteq(p["charge_swirl"]*r/(1+r*r/b**2)**4, -rot/8)
                assert mp.almosteq(p["momentum_swirl"]*r/(1+r*r/b**2)**4, rot/2)
            unit = ob.azimuthal(1, int(b), 1, 1)["flat_charge_current_moment_over_pi_squared"]
            assert mp.almosteq(p["charge_swirl"]*mp.pi**2*unit.numerator/unit.denominator, -mp.mpf(S)/8)
