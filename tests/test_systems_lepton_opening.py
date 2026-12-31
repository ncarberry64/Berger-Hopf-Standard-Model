"""Checks of two cross-limit inversions. No family or spectral solve."""
import json
from math import exp, hypot, log, sqrt
from pathlib import Path

import pytest
from scipy.integrate import quad

from bhsm.systems import lepton_opening as op


def inputs():
    path = Path(__file__).resolve().parents[1]/"artifacts"/"systems"
    return [json.loads((path/(name+".json")).read_bytes())
            for name in ("weak", "operation_muon_family_pauli_20261215")]


def test_symmetric_integral_monotone_and_invertible():
    ratios = [0., .0001, .02, .3, .5, .75, .88, .99, 1.-1.e-10, 1.]
    previous = 2.
    for r in ratios:
        def integrand(s):
            c = (1-r)/(1+r)
            return 24*(1-r*r)*(s*(1-s))**2 / (1-(c*(2*s-1))**2)

        b = op.opening(r)
        assert previous > b >= 0
        assert b == pytest.approx(quad(integrand, 0., 1., epsabs=1.e-13,
                                       epsrel=1.e-13)[0], abs=2.e-13)
        assert op.invert_opening(b) == pytest.approx(r, abs=2.e-14)
        previous = b
    assert op.opening(0.) == 1 and op.opening(1.) == 0


@pytest.mark.parametrize("ratio", [1.001, 2., 12., 200.])
def test_opposite_chirality_strengths_and_curl(ratio):
    r = ratio**-2
    zm, ze, harmonic = op.crossing(r)
    p = 1.5
    heavy = sqrt(18*(1+r))/(1-r)
    e_mu, e_e = hypot(heavy, p), hypot(heavy/ratio, p)
    assert e_mu-e_e == pytest.approx(2*p)
    assert zm == pytest.approx(p/e_mu)
    assert ze == pytest.approx(p/e_e)
    assert harmonic == pytest.approx(e_mu/e_e)
    # Left probabilities at the two opposite spatial signs.
    pm = 8*(1-zm)*(1+ze)/4
    mp = 2*(1+zm)*(1-ze)/4
    assert pm/mp == pytest.approx((ratio+1/ratio)**2, rel=1.e-10)
    assert 1 < harmonic < 3 and harmonic < ratio


def test_inverse_conditioning_and_archived_readouts():
    row = op.audit(*inputs())
    slope = row["d_log_B_d_log_orbit_ratio"]
    t = log(row["orbital_slope_ratio_e_over_mu"])
    h = .0001
    derivative = (log(op.opening(exp(-2*(t+h))))-log(op.opening(exp(-2*(t-h)))))/(2*h)
    assert derivative == pytest.approx(slope, rel=1.e-6)
    assert row["inverse_log_sensitivity"] > 10000
    assert row["orbital_ratio_from_rounded_weak_inputs"] == pytest.approx(202.072907, abs=1.e-6)
    assert row["free_crossing"]["inverse_log_sensitivity"] < .501
    assert row["free_crossing"]["orbital_ratio_from_strengths"] == pytest.approx(
        row["orbital_slope_ratio_e_over_mu"], rel=1.e-10)
    assert row["archived_C2_mu_minus_e"] == pytest.approx(1.08693999885)
    assert not row["reverse_free_channel_open"] and not row["electron_stability_proved"]
    assert row["physical_lifetime"] is row["physical_anomaly"] is None
    assert not row["physical_prediction"]


def test_reject_wrong_branch_or_modified_controls():
    for bad in (-.1, 1.1, float("nan")):
        for fn in (op.opening, op.invert_opening, op.crossing):
            with pytest.raises(ValueError):
                fn(bad)
    weak, muon = inputs()
    muon["anomaly_input"] = True
    with pytest.raises(ValueError, match="Operation Muon"):
        op.audit(weak, muon)
    weak, muon = inputs()
    levels = weak["results"]["levels"]["channels"]["mu_e"]
    levels["resonant_R_squared_times_spin_summed_matrix_element_squared"]["+-"] = "1e-18"
    with pytest.raises(ValueError, match="spin ratio"):
        op.audit(weak, muon)
    weak, muon = inputs()
    weak["results"]["rates"]["channels"]["mu_e"]["partial_width_over_M"] = "2e-18"
    with pytest.raises(ValueError, match="width disagree"):
        op.audit(weak, muon)
