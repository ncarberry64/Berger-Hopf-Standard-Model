"""Checks on positive spectral measures and endpoint interpolation."""
from fractions import Fraction
import json
from math import exp, log, sqrt
from pathlib import Path

import numpy as np
import pytest
from scipy.optimize import minimize_scalar

from bhsm.systems import encapsulation_kinetic as kinetic

ROOT = Path(__file__).resolve().parents[1]


def saved():
    muon = json.loads((ROOT/"artifacts/systems/operation_muon_family_pauli_20261215.json").read_bytes())
    old = json.loads((ROOT/"docs/BHSM_COMPLETION_GAP_CLOSURE_V2.json").read_bytes())
    return muon["family"], muon["post_comparison"], old["lepton_eta"]["preferred_candidate"]


def test_two_spectra_and_held_out_reference():
    family, ref, old = saved()
    result = kinetic.audit(family, ref, old["eta_l"])
    assert not result["physical_prediction"]
    for i, key in enumerate(("e_tau", "mu_tau")):
        assert result["before_comparison"]["historical"][i] == pytest.approx(
            old[key+"_prediction"], rel=1.e-11, abs=0)
    again = kinetic.audit(family, dict(ref, e_tau=".001"), old["eta_l"])
    assert result["before_comparison"] == again["before_comparison"]
    assert result["after_comparison"] != again["after_comparison"]
    tree, old_row = [result["after_comparison"][k] for k in ("tree", "historical")]
    assert not tree["universal"]["monotone_convex_possible"]
    assert not old_row["universal"]["monotone_convex_possible"]
    assert tree["two_vertices"]["static_gram_possible"]
    assert tree["two_vertices"]["equal_legs_upper_test_passes"]
    assert tree["two_vertices"]["equal_legs_mu_relative_error_floor_if_e_fixed"] == 0
    row = old_row["two_vertices"]
    assert not row["static_gram_possible"] and not row["equal_legs_upper_test_passes"]
    assert row["equal_legs_mu_tau_floor_if_e_fixed"] == pytest.approx(.0596799873384)
    assert row["equal_legs_mu_relative_error_floor_if_e_fixed"] == pytest.approx(.003640097628)
    assert not old_row["also_screen_vertices"]["equal_legs_upper_test_passes"]
    assert json.loads(json.dumps(result, allow_nan=False)) == result
    with pytest.raises(ValueError, match="held-out"):
        kinetic.audit(family, dict(ref, inputs_to_projection=True), old["eta_l"])
    with pytest.raises(ValueError, match="order"):
        kinetic.audit(dict(family, slots=family["slots"][::-1]), ref, old["eta_l"])


def test_archived_inequality_with_exact_decimal_inputs():
    family, ref, old = saved()
    t, u = [Fraction(family[k]) for k in ("e_tau", "mu_tau")]
    e, m = [Fraction(ref[k]) for k in ("e_tau", "mu_tau")]
    de = Fraction(str(old["e_tau_prediction"]))/e
    dm = Fraction(str(old["mu_tau_prediction"]))/m
    b = (u-t)/(1-t)
    a2 = (1-b)**2*de
    # Even raising the muon ratio by 0.364% is insufficient at fixed e.
    for factor in (1, Fraction("1.00364")):
        h = dm/factor-a2-b*b
        assert h > 0 and h*h > 4*a2*b*b
        assert a2*((factor*m)**2-e**2)**2 < b*b*(1-(factor*m)**2)**2


@pytest.mark.parametrize("fraction", [.013, .34, .87])
def test_joint_spectral_bound_keeps_complex_interference(fraction):
    rng = np.random.default_rng(9901)
    ve, vt = np.array([1., .012]), np.ones(2)
    vm = (1-fraction)*ve+fraction*vt
    for _ in range(50):
        ze, zm = sorted(rng.uniform(.001, .999, 2))
        poles = 1+10**rng.uniform(-6, 3, 6)
        factors = rng.normal(size=(7, 2))+1j*rng.normal(size=(7, 2))

        def norm(z, v):
            return np.linalg.norm((factors@v)/np.sqrt(np.r_[1., poles-z]))

        top = kinetic.one_leg_ceiling((1-fraction)*norm(ze, ve), fraction*norm(1., vt),
                                      zm-ze, 1-zm)
        assert norm(zm, vm) <= top*(1+1.e-13)


@pytest.mark.parametrize("a,b,c,d", [(1., 3., .2, .7), (3., 1., .8, .1)])
def test_single_channel_attains_endpoint_or_interior_bound(a, b, c, d):
    def gain(u):
        return a*sqrt(1+c*u)+b*sqrt(1-d*u)

    optimum = minimize_scalar(lambda u: -gain(u), bounds=(0., 1/d), method="bounded",
                              options={"xatol": 1.e-12})
    assert kinetic.one_leg_ceiling(a, b, c, d) == pytest.approx(
        max(gain(0), -optimum.fun), rel=1.e-12)


def test_chiral_contrast_and_conditional_gap_requirement():
    family, ref, old = saved()
    result = kinetic.audit(family, ref, old["eta_l"])["after_comparison"]["historical"]
    row = result["two_vertices"]
    de, dm, _ = result["required_kinetic_ratios"]
    r = log(row["unequal_legs_lr_ratio_contrast_floor"])/4
    b = row["vertex_weight"]
    a = (1-b)*sqrt(de)
    assert 2.75 < exp(4*r) < 2.76
    assert (a*exp(r)+b)*(a*exp(-r)+b) == pytest.approx(dm, rel=2.e-12)
    ze, zm = float(ref["e_tau"])**2, float(ref["mu_tau"])**2
    assert a*exp(r)*(zm-ze) < b*(1-zm)
    threshold = row["weaker_gap_test"]["gap_ceiling_if_tau_direction_bounded"]
    assert zm < threshold < 1
    assert (a*sqrt((threshold-ze)/(threshold-zm))+b)**2 == pytest.approx(dm, rel=2.e-12)
