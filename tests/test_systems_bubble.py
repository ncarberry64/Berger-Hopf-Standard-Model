"""Continuity, joint inversion, shape corrections and checkpoint boundaries."""
import json

import mpmath as mp
import pytest

from bhsm.systems import bubble_joint as joint, bubble_correction as correction
from scripts import bhsm_bubble as study


def test_pins_allow_crlf_and_reject_each_changed_source(tmp_path):
    for key in study.PINNED:
        item = tmp_path/key
        item.parent.mkdir(parents=True, exist_ok=True)
        item.write_text("{}")
        with pytest.raises(ValueError, match="changed checkpoint input "+key):
            study.inputs(tmp_path)
        data = (study.ROOT/key).read_bytes().replace(b"\r\n", b"\n")
        item.write_bytes(data.replace(b"\n", b"\r\n"))
    assert study.inputs(tmp_path) == study.inputs(study.ROOT)


def test_claims_and_sign_changes():
    record = json.loads((study.ROOT/study.OUTPUT).read_bytes())
    assert record["inputs_sha256_lf"] == study.PINNED and len(study.PINNED) == 6
    assert record["checkpoint"].startswith("4f774d3b")
    assert not any(record[k] for k in ("physical_spin_derived", "physical_prediction",
                                      "physical_electron_derived", "full_parent_solution",
                                      "pole_balance_established", "stable_electron_bubble_established"))
    r = record["results"]
    assert r["internal"]["bounded_reduced_linear_evolution"]
    assert not r["cap"]["bounded_nonconstant_cycle_for_any_nonnegative_shear"]
    assert not r["joint"]["stationary_local_current_possible_in_this_pair"]
    assert not r["correction"]["higher_order_error_bounded"]
    a = r["transport"]["maxwell_projection"]
    c = r["correction"]
    assert (float(c["truncated_northern_charge_over_q"]) < float(c["free_northern_charge_over_q"])
            < float(a["northern_charge_over_q"]))


@pytest.mark.parametrize("t", ["-1.3", "0", ".5", ".79"])
def test_reconstruct_shape_and_phase_from_three_observables_and_angular_content(t):
    with mp.workdps(42):
        t, c = mp.mpf(t), mp.mpf(".47")
        x, y, h = [mp.mpf(i)/13 for i in (3, -4, 12)]
        u = mp.sqrt(1-c*c)
        q, s = -1, -1
        r = joint.joint(t, c, x, y, h, q, s)
        # At any interior sphere, the ratio of canonical angular content to charge
        # recovers the envelope contrast as long as there is signed separation.
        ratio = 2*q*r["canonical_angular"]/(s*u*u*r["charge"])
        contrast = ratio/(1-3*ratio/4)
        assert mp.almosteq(contrast, t)
        l = mp.sqrt((1-contrast/4)**2-contrast**2*c*c)
        assert mp.almosteq(mp.pi*r["R2_loop"]/(2*q*s*u**2*l), x)
        assert mp.almosteq(-mp.pi*r["R_flux"]/(4*q*u**3*l), y)
        assert mp.almosteq(3*mp.pi*r["charge"]/(4*q*(1+3*contrast/4)*u**3), h)


@pytest.mark.parametrize("mass", ["0", "1e-7", ".1", "1", "20"])
def test_shape_effects_under_variation_of_mass(mass):
    with mp.workdps(45):
        m, z = mp.mpf(mass), mp.mpf(16)
        r = correction.solution(m, z)
        E, x, h = mp.hypot(m, mp.mpf("1.5")), r["x"], r["h"]
        assert mp.almosteq(r["dsep"]*mp.pi**2*z, h*(5*x*x/(24*E)-7*x/16-m*h/4))
        assert r["dloop"] < 0
        assert r["dsep"] == r["dh"] == 0 if m == 0 else r["dsep"] < 0 < r["dh"]
        r2 = correction.solution(m, 2*z)
        for key in ("dx", "dh", "dsep", "dloop", "dQ"):
            assert mp.almosteq(r[key], 2*r2[key])
