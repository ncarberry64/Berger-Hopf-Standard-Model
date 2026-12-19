"""Joint response, affine freedom and optional photon matching across families."""
from fractions import Fraction as Q
import json
from math import log
from pathlib import Path

import pytest

from bhsm.systems.family_concavity import audit, triplet

DATA = Path(__file__).resolve().parents[1]/"artifacts/systems"


def saved():
    return [json.loads((DATA/(s+".json")).read_bytes())
            for s in ("electron", "operation_muon_family_pauli_20261215")]


def test_deficit_ignores_affine_freedom_and_rescales_curvature():
    x = [Q(1, 12), Q(1, 4), Q(5, 4)]
    values = [z*z+5*z-2 for z in x]
    f = triplet(x, values)
    g = triplet([11*z+5 for z in x], [3*v+19*z-27 for z, v in zip(x, values)])
    assert f["required_second_derivative_somewhere"] == 2
    assert g["required_second_derivative_somewhere"] == Q(6, 121)
    assert g["chord_minus_middle"] == 3*f["chord_minus_middle"]
    assert triplet(x, [4-6*z for z in x])["chord_minus_middle"] == 0
    with pytest.raises(ValueError):
        triplet(x[::-1], values)


def test_switching_minima_and_smooth_branch_cannot_reverse_sign():
    x = [Q(0), Q(1, 3), Q(1)]
    switches = [min(z, Q(3, 4)-z) for z in x]
    assert triplet(x, switches)["chord_minus_middle"] < 0
    # Independent simultaneous minimization, Hessian [[2,1],[1,3]].
    results = []
    for z in x:
        a, b = -z/5, -3*z/5
        assert 2*a+b+z == a+3*b+2*z == 0
        results.append(a*a+a*b+3*b*b/2+z*(a+2*b))
    assert triplet(x, results)["required_second_derivative_somewhere"] == -Q(7, 5)


def test_three_family_result_by_independent_spacing_ratios():
    electron, op = saved()
    record = audit(electron, op)
    assert record == audit(electron, op)
    no_photon = record["without_explicit_photon"]
    mu = no_photon["e_mu_tau"]
    a, b, tau = map(float, record["tree_coordinates_e_mu_tau"])
    e, m, _ = map(float, record["reference_e_mu_tau"])
    d = float(op["family_directions"]["tree_spacing_ratio"])
    expected = (d+e)/(1+d)
    assert float(mu["minimum_total_middle_with_other_values_held"]) == pytest.approx(expected)
    assert float(mu["chord_minus_middle"]) == pytest.approx(expected-m)
    assert float(mu["required_second_derivative_somewhere"]) == pytest.approx(.021422072506)
    zero = no_photon["zero_e_mu_if_nonnegative_extension"]
    assert float(zero["minimum_total_middle_with_other_values_held"]) == pytest.approx(m*a/b)
    assert float(zero["required_second_derivative_somewhere"]) == pytest.approx(.7520407755)
    assert float(no_photon["zero_intercept_ceiling_from_mu_tau_alone"]) < 0
    assert float(no_photon["zero_intercept_ceiling_from_e_mu_alone"]) < 0
    assert 0 < a < b < tau == 1
    assert not record["physical_prediction"] and not record["physical_poles_computed"]


def test_common_scale_photon_shift_once():
    e, op = saved()
    row = audit(e, op)
    a, b, _ = map(float, row["tree_coordinates_e_mu_tau"])
    photon = row["photon_at_tree"]
    c = 1.5*float(op["alpha_over_pi"])
    x, y, t = map(float, photon["shifts_e_mu_tau_per_unit_amplitude"])
    assert t == 0
    assert x == pytest.approx(-c*a*log(a))
    assert y == pytest.approx(-c*b*log(b))
    for key, increment, expected in [
            ("e_mu_tau", "extra_muon_deficit_per_unit_amplitude", y-x*(1-b)/(1-a)),
            ("zero_e_mu_if_nonnegative_extension",
             "extra_electron_deficit_per_unit_amplitude_at_zero", x-y*a/b)]:
        before = row["without_explicit_photon"][key]
        after = photon["unit_amplitude_control"][key]
        assert float(photon[increment]) == pytest.approx(expected)
        difference = float(after["chord_minus_middle"])-float(before["chord_minus_middle"])
        assert difference == pytest.approx(expected)
        assert float(after["relative_error_lower_bound_at_fixed_endpoints"]) > float(
            before["relative_error_lower_bound_at_fixed_endpoints"])


def test_conflicting_slots_photon_and_inputs_rejected():
    e, op = saved()
    op["family"]["mu_tau"] = op["post_comparison"]["mu_tau"]
    with pytest.raises(ValueError, match="tree coordinate"):
        audit(e, op)
    e, op = saved()
    op["matching"]["one_loop_log_ratio_shifts"].reverse()
    with pytest.raises(ValueError, match="photon"):
        audit(e, op)
    e, op = saved()
    op["post_comparison"]["inputs_to_projection"] = True
    with pytest.raises(ValueError, match="projection"):
        audit(e, op)
