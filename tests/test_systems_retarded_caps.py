"""Cross-check the checkpoint, parent field and two different enclosure accounts."""
from fractions import Fraction as Q
import json
from pathlib import Path

import mpmath as mp
import pytest

from bhsm.systems import coupled, retarded_caps as rc
from scripts import bhsm_coupled as replay

ROOT = Path(__file__).resolve().parents[1]


def read(name):
    return json.loads((ROOT/"artifacts/systems"/(name+".json")).read_bytes())


@pytest.fixture(scope="module")
def record():
    return read("coupled")


def test_pinned_provenance_and_nonpromotion(record, tmp_path):
    assert record["checkpoint"].startswith("aad0a86e")
    assert not record["physical_prediction"] and not record["physical_parent_solution"]
    assert record["inputs_sha256_lf"] == replay.PINNED
    first = tmp_path/next(iter(replay.PINNED))
    first.parent.mkdir(parents=True)
    first.write_text("{}")
    with pytest.raises(ValueError, match="changed checkpoint"):
        replay.audit(tmp_path)


def test_traction_inverse_recovers_source_but_loses_mass_at_coincidence():
    with mp.workdps(46):
        p = coupled.parameters(read("slice_path"), read("baseline")["results"]["family"]["kernel"])
        A, C, h, k = map(mp.mpf, (1, 2, "0.1", "-0.1"))
        w, b = mp.mpf(1)/10, mp.mpf(1)/5
        V = 2*mp.pi**2*A*A*C
        S = mp.mpf(7)/11
        force = V*p.v0**2*mp.mpf("0.81")*(w-b)/(4*C*C)
        d = S/(2*C)+force, 3*S/(2*C)-force
        state = rc.reconstruct(A, C, h, k, 0, 0, d, w, b, p)
        assert abs(state["electric_current"]+2*S) < mp.mpf("1e-39")
        assert mp.almosteq(state["fractional_mass_shift"], mp.mpf("-0.1"))
        missing = rc.reconstruct(A, C, h, k, 0, 0, (1, 3), w, w, p)
        assert "fractional_mass_shift" not in missing
        with pytest.raises(ValueError, match="negative inferred"):
            rc.reconstruct(A, C, h, k, 0, 0, d, b, w, p)


def test_cap_and_cut_are_distinct_balances(record):
    for name in ("responding", "constant_KF5_control"):
        run = record["results"]["parent"][name]
        v = {k: Q(t) for k, t in run["final"].items()}
        i = {k: Q(t) for k, t in run["initial"].items()}
        assert v["tube_negative_charge"]+v["tube_reference_deficit_charge"] == 0
        assert v["sweep"] > v["into_caps"] > v["tube_to_caps"] > 0
        assert v["by_normal_flux"] == v["into_caps"]
        assert v["Q_energy"] < v["caps"] and v["Q_transfer"] < v["into_caps"]
        assert abs(v["caps"]-2*v["energy_per_cap"]) < Q("1e-26")
        assert abs(v["caps"]-v["into_caps"]-v["cap_work"]) < Q("1e-26")
        assert abs(v["tube"]-i["tube"]-v["tube_work"]+v["sweep"]+v["tube_to_caps"]) < Q("1e-22")
        assert abs(v["exterior"]-i["exterior"]+v["into_caps"]-v["tube_to_caps"]
                   -v["sweep"]-v["work"]+v["cap_work"]+v["tube_work"]) < Q("1e-22")
        assert abs(v["energy"]-i["energy"]-v["work"]) < Q("1e-21")
        assert max(map(Q, run["sampled_absolute_residuals"].values())) < Q("1e-20")
        assert max(map(Q, run["inverse"]["absolute_errors"].values())) < Q("1e-22")


def test_onset_and_response_are_different_checks(record):
    parent = record["results"]["parent"]
    moving, frozen = parent["responding"], parent["constant_KF5_control"]
    assert moving["wall_right_limit"] == frozen["wall_right_limit"]
    assert Q(moving["final"]["KF5"]) > Q(frozen["final"]["KF5"]) == 1
    assert Q(moving["wall_final"]["power"]) < Q(frozen["wall_final"]["power"])
    initial = moving["wall_right_limit"]
    assert Q(initial["E_Q"]) == Q(initial["radial_Q"]) > 0
    assert Q(initial["B_Q"]) == 0
    comp = record["results"]["comparison"]
    assert comp["common_direction_fraction_of_initial_parent_power"] == "15/16"
    assert not comp["smooth_unsourced_junction_compatible_with_this_source"]
    assert not comp["two_regimes_additive"]
    assert Q(moving["final"]["log_shape"]) < Q(record["results"]["local"]["branches"]["empty"]
                                                ["final"]["log_shape"]) < 0


@pytest.mark.parametrize("kf,nu", [(1, 5), (2, 0)])
def test_launch_power_predicts_cubic_shape(kf, nu):
    with mp.workdps(46):
        p = coupled.parameters(read("slice_path"), read("baseline")["results"]["family"]["kernel"])
        m, _, _, _ = rc.build(p, 4, kf, nu)
        S = -m["electric_current"][0][0]/2
        z = 2*mp.pi**2*p.radius*kf
        power = ((S/(2*p.radius))**2/2+(3*S/(2*p.radius))**2*3/10)/(2*z)
        volume = 2*mp.pi**2*p.radius**3
        assert mp.almosteq(m["pressure_difference"][1][0]/p.radius, -power)
        assert all(mp.almosteq(m["log_shape"][j][0], 0) for j in range(3))
        assert mp.almosteq(m["log_shape"][3][0]/p.radius**3, -p.kappa*power/(6*volume))


def test_invalid_input_guards():
    for n, kf, nu in [(2, 1, 5), (3, 0, 0), (3, 1, 4)]:
        with pytest.raises(ValueError):
            rc.build(None, n, kf, nu)
    with pytest.raises(ValueError):
        rc.solve(None, 8)
