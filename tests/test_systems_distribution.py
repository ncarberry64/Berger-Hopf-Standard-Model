"""Checkpoint and physical-scope checks on the three new volume experiments."""
from fractions import Fraction as Q
import json
from pathlib import Path

import mpmath as mp
import pytest

from bhsm.systems import distributed_fields as df, volume_source as vs
from scripts import bhsm_distribution as script


@pytest.fixture(scope="module")
def record():
    return json.loads((Path(__file__).resolve().parents[1]/script.OUTPUT).read_bytes())


def test_provenance_and_claims(record, tmp_path):
    assert record["checkpoint"].startswith("ade9db5b")
    assert record["inputs_sha256_lf"] == script.PINNED
    assert not any(record[key] for key in
                   ("physical_prediction", "physical_source_selected", "full_parent_solution"))
    path = tmp_path/next(iter(script.PINNED))
    path.parent.mkdir(parents=True)
    path.write_text("{}")
    with pytest.raises(ValueError, match="changed checkpoint"):
        script.inputs(tmp_path)


@pytest.mark.parametrize("name", ["bare", "transported", "reciprocal"])
def test_inverse_and_weak_balance(record, name):
    study = record["results"][name]
    inv, run = study["inverse"], study["evolution"]
    assert Q(inv["round_spatial_moment"]) > 1
    assert Q(inv["regular_probe_factor"]) < 1
    assert run["normal_interface_flux"] == "0"
    for key in ("initial", "final"):
        row = inv[key]
        assert abs(Q(row["integrated"]["P_x"])) < Q("1e-30")
        assert Q(row["projection_and_integral_error"]) < Q("1e-30")
        assert Q(row["radial_identity_error"]) < Q("1e-35")
    assert all(Q(r["ceiling_over_old"]) < Q("0.0015") for r in inv["old_cone"].values())
    assert not run["continuum_convergence_claimed"]
    assert not run["final_material_source_9_modes"]["eta_equation_solved"]
    last = 0
    for n in (1, 3, 6, 9):
        row = run["modes"][str(n)]
        assert max(map(Q, row["max_absolute_defects"].values())) < Q("1e-20")
        assert Q(row["step_change"]) < Q("1e-14")
        assert Q(row["resolved_launch_gain"]) > last
        last = Q(row["resolved_launch_gain"])
        w = {k: Q(v) for k, v in row["integrals"].items()}
        end = {k: Q(v) for k, v in row["final"].items()}
        assert w["outward_sweep"] > w["matter_to_field"] > w["tube_to_field"] > 0
        assert abs(w["cap_work"]+w["matter_to_field"]-end["field"]) < Q("1e-20")
        assert end["fractional_mass_shift"] < 0 and end["pressure_difference"] < 0
        assert end["w"] != end["median_w"]
        assert end["projection_pressure_difference"] != 0


def test_independent_cumulative_and_frozen_limits(record):
    results = record["results"]
    assert results["bare"]["evolution"]["launch"]["proper_energy_leading_power"] == 1
    assert results["transported"]["evolution"]["launch"]["proper_energy_leading_power"] == 2
    rec = results["reciprocal"]
    assert abs(Q(rec["inverse"]["surviving_norm_squared"])-Q(8, 15)) < Q("1e-19")
    layers = results["material"]["cumulative_to_j_pi_over_12"]
    assert Q(layers["6"]["occupation"]) == Q(layers["6"]["angular_force"]) == 1
    assert Q(layers["1"]["occupation"]) > Q(layers["1"]["angular_force"]) > Q(1, 2)
    with mp.workdps(46):
        # Integrate directly in pole distance, without the normal projection routine.
        def weight(rho):
            u = (2*rho-mp.sin(2*rho))/mp.pi
            return 15*mp.sin(rho)**2*(u*(2-u))**2/(2*mp.pi)
        first = mp.quad(weight, [5*mp.pi/12, mp.pi/2])
        assert abs(first-mp.mpf(layers["1"]["occupation"])) < mp.mpf("1e-17")
        ratio = mp.mpf(rec["inverse"]["round_spatial_moment"])
        full = mp.quad(lambda r: 1/(ratio**2*mp.sin(r)**3)*(15*mp.sin(r)**2/(2*mp.pi))**2
                       *(1-((mp.pi-2*r+mp.sin(2*r))/mp.pi)**2)**3, [0, mp.pi/2])
        estimated = mp.mpf(rec["evolution"]["launch"]["frozen_continuum_gain"])
        assert abs(full-estimated) < mp.mpf("1e-18")
        assert 0 < 1-df.gain(df.Basis(9, carried=True, reciprocal=True))/full < mp.mpf("5e-11")


def test_guards_and_inversion_away_from_round():
    with mp.workdps(45):
        for moments in (None, vs.carried_moments()[1], vs.carried_moments(reciprocal=True)[1]):
            A, C = mp.mpf("1.043"), mp.mpf("1.052")
            r, s, qw, qb, obs = vs.invert(A, C, 2, -1, moments)
            assert r > C and s > 0 and qw > 2 and qb < -1
            assert max(abs(a-b) for a, b in zip(obs.intrinsic(), (A, C, 2, -1))) < mp.mpf("1e-37")
        with pytest.raises(ValueError):
            vs.invert(1, 2, 0, 0)
        with pytest.raises(ValueError):
            df.Basis(1, reciprocal=True)
        with pytest.raises(ValueError):
            df.Basis(0)
        with pytest.raises(ValueError):
            df.Basis(1).coefficients(mp.mpf("0.1"))
