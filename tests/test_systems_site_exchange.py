"""Test the distance-law obstruction and strain examples independently."""
from fractions import Fraction as Q
import json

import numpy as np
import pytest
import sympy as sp

from bhsm.systems import knot_spacing, site_exchange as sites


def test_source_and_scope():
    record = sites.audit()
    assert json.loads(json.dumps(record, allow_nan=False)) == record
    assert record["rows"]["nitrogen"]["signed_table_J_meV"] == "-2.0"
    assert record["rows"]["vacancy"]["signed_table_J_meV"] == "-0.22"
    assert len(record["rows"]) == 5
    assert all(not record[k] for k in ("isolated_host_contribution_identified",
                                       "physical_prediction", "physical_exchange_law_derived",
                                       "equilibrium_spacing_derived"))
    assert float(record["printed"]["equal_length"]["ratio"]) == pytest.approx(100/11)
    assert float(record["display_sensitivity"]["equal_length"]["absolute_error_floor_meV"]) == .8625
    assert float(record["illustrative_tolerance"]["equal_length"]["absolute_error_floor_meV"]) == .79


@pytest.mark.parametrize("hi,lo", [(Q(2), Q(22, 100)), (Q(5), Q(5)), (Q(8, 5), Q(3, 4))])
def test_sharp_minimax_intervals(hi, lo):
    data = sites.equal_distance(hi, lo)
    ea = data["absolute_error_floor_meV"]
    er = data["relative_error_floor"]
    assert hi-ea == lo+ea == data["absolute_minimax_common_meV"]
    assert hi*(1-er) == lo*(1+er) == data["relative_minimax_common_meV"]
    assert hi-ea+Q(1, 1000) > lo+ea-Q(1, 1000)
    assert hi*(1-er+Q(1, 1000)) > lo*(1+er-Q(1, 1000))


def test_ratio_branches_and_uncertainty():
    x = sp.Symbol("x", positive=True)
    g = lambda t: (1-t)/(1+t)**4
    ratio = g(sp.Rational(5, 2)*x)/g(2*x)
    assert sp.simplify(ratio.subs(x, sp.Rational(1, 4))-sp.Rational(3, 4)*(sp.Rational(12, 13))**4) == 0
    # Above the node, x³ times the magnitude increases.
    assert sp.simplify(sp.diff(-x**3*g(x), x)-x*x*(5*x-3)/(1+x)**5) == 0
    for rounding in [False, True]:
        t = sites.trace_test(rounding)
        assert t["both_branches_excluded"]
        assert t["C_over_D_upper_if_C_at_or_above_node"] == Q(9, 8)**3
        assert t["relative_error_floor"] > Q(69, 1000)
    assert sites.trace_test()["relative_error_floor"] > Q(108, 1000)


@pytest.mark.parametrize("beta,amplitude", sites.WITNESSES)
def test_against_full_vector_overlap_and_finite_strain(beta, amplitude):
    # Trace the old bilinear field directly in a rotated frame.
    first = np.array([2., 2., 1.])/3
    second = np.array([1., -2., 2.])/3
    data = sites.example(beta, amplitude)
    assert data["max_absolute_error_meV"] < Q(1, 10)
    for site, row in data["rows"].items():
        n, v, j = sites.PRINTED[site]
        offset = 2*np.sqrt(float(beta))*(float(n)*first+float(v)*second)

        def scalar(strain):
            tr = sum(knot_spacing.overlap((1+strain)*offset, a, a) for a in np.eye(3))
            return abs(tr)*float(amplitude)/3

        assert scalar(0) == pytest.approx(float(row["template_meV"]))
        assert scalar(0)-abs(float(j)) == pytest.approx(float(row["residual_meV"]))
        slope = (scalar(1.e-6)-scalar(-1.e-6))/2.e-6
        assert slope == pytest.approx(float(row["change_per_unit_axial_strain_meV"]), abs=1.e-8)


def test_reject_nonpositive_inputs_and_node():
    with pytest.raises(ValueError):
        sites.equal_distance(1, 0)
    with pytest.raises(ValueError):
        sites.example(0, 1)
    with pytest.raises(ValueError):
        sites.example(Q(1, 4), 1)
