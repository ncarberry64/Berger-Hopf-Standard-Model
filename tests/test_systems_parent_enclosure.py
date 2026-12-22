"""Independent geometry and material-motion checks for the parent cut."""
from fractions import Fraction as Q

import mpmath as mp
import pytest

from bhsm.systems.parent_enclosure import audit, axis_lift, homothetic, lift, median_rate


def test_homothetic_rates_are_distinct_from_crossing():
    row = homothetic(2, "1/3", trace="9/2")
    assert row["proper_normal_speed"] == "0" and row["proper_depth_speed_over_pi"] == "1/6"
    assert row["M4_volume_speed_over_2pi2"] == "4"
    assert row["parent_area_speed_over_4pi4"] == "512"
    assert row["fiber_squared"] == "16"
    assert row["M4_work_rate"] == "-3/4"
    assert row["M4_log_load_A"] == row["M4_log_load_B"] == "9/4"
    assert "M4_work_rate" not in homothetic(1, -1)


def test_independent_quotient_and_work():
    # A=5, B=15/4 gives R=3. Differentiate AB/sqrt(A²+B²).
    a, b = Q(5), Q(15, 4)
    da, db = Q(1, 7), Q(-3, 11)
    s = a*a+b*b
    dr = 3*(da/a+db/b-(a*da+b*db)/s)
    row = lift(3, dr, b/a, db/b-da/a, 7)
    assert row["log_A_rate"] == da/a and row["log_B_rate"] == db/b
    assert row["A_squared"] == a*a and row["B_squared"] == b*b
    assert row["M4_log_load_A"]+row["M4_log_load_B"] == 7
    assert row["M4_work_rate"] == -7*dr/3
    assert row["log_fiber_rate"] == (a*da+b*db)/s
    assert not audit()["homogeneous_scalar_gives_regular_local_M4_cut"]


def test_moving_median_invariance_under_coordinate_drift():
    # At fixed new coordinate y=chi+w*t the left mass derivative
    # loses w*density. Shift in the plus convention loses w too.
    density, c, n, shift, w = Q(2, 5), 2, 3, Q(1, 5), Q(2, 7)
    da, db = Q(1, 3), Q(1, 4)
    chi, v = median_rate(da, db, density, c, n, shift)
    y, vy = median_rate(da-w*density, db+w*density, density, c, n, shift-w)
    assert y == chi+w and v == vy


def test_opposite_eta_velocities_same_intrinsic_radius():
    # Solve the integral median on both full profiles independently.
    with mp.workdps(50):
        mid = mp.pi/4

        def median(t):
            def density(x):
                f = x + t*mp.mpf("0.15")*mp.sin(2*x)
                return 2*(mp.sin(f)*mp.cos(f))**2
            half = mp.quad(density, [0, 2*mid])/2
            return mp.findroot(lambda x: mp.quad(density, [0, x])-half, mid)

        t = mp.mpf("1e-13")
        a, b = median(t), median(-t)
        assert abs(a+b-2*mid) < mp.mpf("1e-40")
        assert abs(mp.sin(2*a)-mp.sin(2*b)) < mp.mpf("1e-40")
        assert abs((a-b)/(2*t)+mp.mpf("0.1")) < mp.mpf("1e-24")
        inside = lambda x: mp.quad(lambda z: 2**7*(mp.sin(z)*mp.cos(z))**3, [0, x])
        rate = (inside(a)-inside(b))/(2*t)
        plus, minus = audit()["opposite_eta_rates"]
        assert abs(rate+mp.mpf("1.6")) < mp.mpf("1e-24")
        assert plus["outward_tracer_rate_over_4pi4"] == "8/5"
        assert minus["outward_tracer_rate_over_4pi4"] == "-8/5"


def test_axis_lift_reduces_to_homothetic_and_retains_shape_work():
    round_row = homothetic(3, "1/5", 11)
    axis = axis_lift(3, 3, "1/15", "1/15", 3, 5)
    for name in axis.keys() & round_row.keys():
        assert axis[name] == round_row[name]
    assert axis["fiber_cubed"] == "216" and not axis["anisotropy_in_metric_or_rate"]
    for row in (audit()["volume_preserving_axis_test"], axis_lift(2, 2, "1/5", "-2/5", 3, 5)):
        assert row["anisotropy_in_metric_or_rate"] and row["mean_work_rate"] == "0"
        assert row["M4_work_rate"] == row["shape_work_rate"] == "4/5"
        assert Q(row["axial_minus_transverse_cross_entry_rate"]) != 0
    with pytest.raises(ValueError):
        axis_lift(-1, 1, 0, 0, 1, 1)


def test_horizontal_pullback_and_volume():
    # Build the actual 6D boundary metric and recover both factors.
    import sympy as s

    a, c, f = 3, s.Rational(8, 9), 4
    h, k = s.Rational(1, 5), -s.Rational(2, 5)
    i = s.eye(3)
    pi = i.row_join(-i)
    vertical = i.col_join(i)
    horizontal = i.col_join(-i)/2
    fiber_form = i.row_join(i)/2
    g = s.diag(a*a, a*a, c*c)
    dg = s.diag(2*a*a*h, 2*a*a*h, 2*c*c*k)
    full = f*f*fiber_form.T*fiber_form+pi.T*g*pi
    assert vertical.T*full*vertical == f*f*i
    assert horizontal.T*full*horizontal == g
    assert vertical.T*full*horizontal == s.zeros(3)
    row = axis_lift(a, c, h, k, 3, 5)
    assert s.sqrt(full.det()) == Q(row["parent_area_over_4pi4"])
    assert full[2, 5]-full[0, 3] == Q(row["axial_minus_transverse_cross_entry"])
    stress = s.diag(3, 3, 5)
    assert -s.trace(stress*g.inv()*dg)/2 == Q(row["M4_work_rate"])


def test_reject_degenerate_or_nontimelike_cuts():
    for args in ((0, 0, 0, 1), (0, 1, 1, 2), (0, -1, 1, 2), (0, 0, 1, 1, 0)):
        with pytest.raises(ValueError):
            median_rate(*args)
    with pytest.raises(ValueError):
        homothetic(0, 1)
    with pytest.raises(ValueError):
        lift(1, 0, 0, 0, 2)
