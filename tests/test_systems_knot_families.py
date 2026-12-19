"""Independent checks of the scaled trial and the link with Operation Muon."""
from math import exp, log, pi
import json

import pytest
import sympy as sp

from bhsm.systems.knot_families import common_profile, moment_tensor
from scripts.bhsm_knot_coupling import ROOT, OUTPUT


def record(name):
    return json.loads((ROOT/"artifacts/systems"/name).read_bytes())


def test_scale_cancels_in_magnetic_gain_and_scaled_moment():
    m, d, c, R, Z, q = sp.symbols("m d c R Z q", positive=True)
    D = d*m
    gain = 2*q*q/(Z*D*R)
    assert sp.solve(sp.Eq(gain, c), R) == [2*q*q/(Z*c*d*m)]
    for scale in (.003, 1., 930.):
        row = common_profile(scale, 1.8, 3., .2, .88)
        assert row["scaled_moment"] == pytest.approx(1.76/1.8)
        assert row["gain"] == pytest.approx(.2/5.4)
        assert scale*row["R"] == pytest.approx(3.)
    with pytest.raises(ValueError):
        common_profile(0, 1., 1., 1., 1.)


def test_family_length_invariant_from_reference_ratios():
    op = record("operation_muon_family_pauli_20261215.json")
    comp = op["post_comparison"]
    factors = {k: float(op["family"][k])/float(comp[k]) for k in ("mu_tau", "e_tau")}
    result = json.loads((ROOT/OUTPUT).read_bytes())["results"]["families"]
    product = factors["e_tau"]/factors["mu_tau"]**9
    assert product == pytest.approx(float(result["effective_length_product_relative_to_tree_for_common_gain"]),
                                    abs=1.e-10)
    assert log(product) == pytest.approx(-float(comp["R_ref"]), abs=1.e-13)
    assert result["physical_anomaly"] is None and result["absolute_radius"] is None


def test_fixed_invariant_slope_and_two_loop_difference():
    op = record("operation_muon_family_pauli_20261215.json")
    r = json.loads((ROOT/OUTPUT).read_bytes())["results"]["families"]
    x = float(op["alpha_over_pi"])
    cal = float(op["matching"]["invariant_preserving_8_minus_1_sensitivity"])
    assert float(r["C2_mu_slope_fixed_mass_invariant"])*x*x == pytest.approx(cal, abs=1.e-14)
    w = {k: float(v) for k, v in op["integrals"].items()}
    d = w["mu_e"]+w["mu_tau"]-w["e_mu"]-w["e_tau"]
    assert x*x*d == pytest.approx(float(r["isolated_contrast_times_alpha_over_pi_squared"]), abs=1.e-15)
    assert exp(-54/pi) == pytest.approx(float(op["family"]["mu_e"])*float(op["family"]["mu_tau"])**8,
                                       rel=1.e-13, abs=0.)


def test_tilted_stationary_current_torque_from_closed_loop():
    # Uniform circulation around X=a*cos(t)+b*sin(t), integrated over one period.
    a, b = sp.Matrix([1, 2, -1]), sp.Matrix([3, 1, 4])
    t = sp.symbols("t", real=True)
    x = a*sp.cos(t)+b*sp.sin(t)
    first = sp.integrate(x*x.diff(t).T, (t, 0, 2*sp.pi))
    mu = sp.pi*a.cross(b)
    assert sp.Matrix(moment_tensor(list(mu), sp.zeros(3).tolist())) == first
    assert (first[0, 2], first[1, 2]) == (-mu[1], mu[0])


def test_rate_needed_for_moving_source():
    # A moving unit point charge has Qdot=v X^T+X v^T with zero boundary flux.
    x, v = sp.Matrix([1, 3, -2]), sp.Matrix([4, 1, 2])
    mu = list(x.cross(v)/2)
    rate = v*x.T+x*v.T
    assert sp.Matrix(moment_tensor(mu, rate.tolist())) == x*v.T
    assert sp.Matrix(moment_tensor(mu, [[0]*3]*3)) != x*v.T
    with pytest.raises(ValueError):
        moment_tensor(mu, (x*v.T).tolist())
