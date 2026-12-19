"""Conditional local Pauli coefficients, simultaneous variations and failure modes."""

import json
import math
from pathlib import Path

import numpy as np
import pytest
from mpmath import mp
from scipy.integrate import quad

from bhsm.systems import family_magnetic as fm


def inputs():
    folder = Path(__file__).resolve().parents[1] / "artifacts/systems"
    return tuple(json.loads((folder / (name+".json")).read_bytes()) for name in
                 ("electron", "operation_muon_family_pauli_20261215"))


@pytest.fixture(scope="module")
def result():
    return fm.audit(*inputs())


def test_preserve_inputs_and_repeat_without_comparison_rows(result):
    electron, op = inputs()
    del op["post_comparison"]
    assert fm.audit(electron, op) == json.loads(json.dumps(result, allow_nan=False))
    assert result["C2"][1:] == [op["coefficients"]["C2_"+key] for key in ("mu", "e")]
    assert result["log_ratios_t_u"] == [op["family"][key] for key in ("log_mu_e", "log_mu_tau")]
    assert result["alpha_over_pi"] == op["alpha_over_pi"]
    assert float(result["a_through_two_loops"][1]) == float(op["conditional_local"]["two_loop"]["a"])
    assert float(result["d_a_d_log_alpha_X_Y"][1][2]) == float(
        op["matching"]["invariant_preserving_8_minus_1_sensitivity"])
    assert result["physical_F2"] is result["physical_poles"] is result["empirical_reference"] is None
    assert result["status"] == "conditional" and not result["physical_prediction"]


def test_tau_against_direct_parameter_integrals(result):
    # Independently integrate the original two-dimensional expressions,
    # avoiding the analytic v integration, panel rule and dilogarithms.
    t, u = map(float, result["log_ratios_t_u"])
    for loop, ell in (("e", t-u), ("mu", -u)):
        ratio2 = math.exp(2*ell)
        for key in ("I", "D"):
            def integrand(z):
                def inner(v):
                    w = v*(1-v)
                    y = ratio2*z*z*w/(1-z)
                    return 2*w*(math.log1p(y) if key == "I" else 2*y/(1+y))

                return 2*(1-z)*quad(inner, 0, 0.5, epsabs=1e-11, epsrel=1e-11)[0]

            val = quad(integrand, 0, 1, epsabs=1e-10, epsrel=1e-10)[0]
            assert abs(val-float(result["tau_loops"][loop][key])) < 2e-9
    bounds = result["tau_quadrature"]
    assert float(bounds["max_gap_to_closed_value_or_slope"]) < float(
        bounds["truncation_per_integral"]) < 5.14e-21
    assert float(bounds["C2_tau_truncation"]) < 1.03e-20
    assert not bounds["includes_roundoff_or_physical_errors"]
    assert float(result["C2"][0]) == pytest.approx(2.0439535728388165, abs=1e-15)


def test_simultaneous_changes_and_inverse(result):
    # Differentiate the closed values on all moving slots without using
    # any of the analytic slopes, including a common mass perturbation.
    m = mp.clone()
    m.dps = 72
    t, u = map(m.mpf, result["log_ratios_t_u"])
    alpha_pi = m.mpf(result["alpha_over_pi"])
    universal = m.mpf(inputs()[1]["coefficients"]["universal_two"])
    rates = np.array([0.03, -0.013, 0.027])

    def value(step):
        da, dx, dy = [step*m.mpf(str(v)) for v in rates]
        logm = [step, u+step-35*dx-dy, u-t+step-99*dx-9*dy]
        z = alpha_pi*m.exp(da)
        c = [universal+sum(fm._closed(m, v-w)[0] for j, w in enumerate(logm) if i != j)
             for i, v in enumerate(logm)]
        a = [z/2+z*z*q for q in c]
        return m.matrix([*a, (a[0]-a[2])/(a[1]-a[2])])

    step = m.mpf("1e-12")
    diff = np.array(list((value(step)-value(-step))/(2*step)), dtype=float)
    jac = np.array(result["d_a_d_log_alpha_X_Y"], dtype=float)
    weights = np.array(result["mass_blind_weights"], dtype=float)
    assert np.all(weights > 0) and np.isclose(sum(weights), 1)
    assert np.allclose(jac @ rates, diff[:3], atol=1e-18, rtol=1e-13)
    assert np.allclose(np.linalg.solve(jac, diff[:3]), rates, atol=1e-13, rtol=1e-13)
    assert np.allclose(weights @ jac, [float(result["log_alpha_gain"]), 0, 0], atol=1e-20)
    assert np.isclose(diff[-1], np.array(result["d_ratio_d_X_Y"], float) @ rates[1:])
    for coord in ("t_u", "X_Y"):
        mat = np.array(result["d_C2_d_"+coord], dtype=float)
        det = np.linalg.det(mat[:2]-mat[2])
        assert det > 0 and np.isclose(det, float(result["det_tau_e_mu_e_per_"+coord]))
    assert not result["absolute_mass_visible"]
    assert not result["unrestricted_transverse_terms_preserve_identification"]


def test_reject_mixed_sources_and_inaccurate_quadrature(monkeypatch):
    electron, op = inputs()
    with pytest.raises(ValueError, match="conditional charged family"):
        fm.audit(electron, dict(op, anomaly_input=True))
    with pytest.raises(ValueError, match="tree ratio"):
        fm.audit(electron, dict(op, family=dict(op["family"], mu_tau="0.059")))
    with pytest.raises(ValueError, match="two-loop data"):
        fm.audit(electron, dict(op, coefficients=dict(op["coefficients"], C2_mu="0.7")))
    monkeypatch.setattr(fm, "_tau_integrals", lambda m, logs: ([[0, 0], [0, 0]], m.mpf("1e-21")))
    with pytest.raises(ArithmeticError, match="closed form"):
        fm.audit(electron, op)
