"""Checks of radius, scalar and adiabatic work controls on the saved inputs."""
from fractions import Fraction as Q
import json
from math import pi, sqrt
from pathlib import Path

import pytest

from bhsm.systems import passage_geometry as pg


def inputs():
    base = Path(__file__).resolve().parents[1]/"artifacts"/"systems"
    return tuple(json.loads((base/(k+".json")).read_bytes()) for k in ("weak", "transitions"))


def test_geometry_and_action_units():
    weak, transitions = inputs()
    data = pg.audit(weak, transitions)
    assert not data["geometry_dynamically_selected"]
    assert not data["saved_history_reaches_either_match"]
    # Reassemble both caps and the one-family generator trace.
    r, kappa = 1.8, 4.3
    fiber = 2*r
    gravity_coefficient = 2*pi*pi*kappa*fiber**3
    gauge_coefficient = gravity_coefficient*fiber**2/2
    assert 2*2*r*gauge_coefficient/(kappa*r**6*pi**2) == pytest.approx(
        data["alpha_over_kappa1_R6_pi_squared"])
    for key, row in data["channels"].items():
        ref = weak["results"]["levels"]["channels"][key]
        x = sqrt(float(Q(ref["first_MR_squared"])))/float(Q(ref["initial_MR"]))
        for value, label in ((x, "radius_factor_at_free_equality"), (x**6, "alpha_factor")):
            lo, hi = map(Q, row[label])
            assert lo < value < hi
        assert 1+Q(row["closed_Einstein_launch_speed_necessary_above"])**2 < x


@pytest.mark.parametrize("slope", [0.001, 1., 1.e4])
def test_work_difference_on_decreasing_boundary_control(slope):
    """A decreasing algebraic f tests the signs without fitting the physical cap."""
    weak, transitions = inputs()
    result = pg.audit(weak, transitions)
    for key, row in result["channels"].items():
        q3 = sqrt(float(Q(weak["results"]["levels"]["channels"][key]["first_MR_squared"])))
        # Test function f(y)=(8.7-y)/3 and alpha/m=slope*q^4.
        def y(q):
            k = slope*q**4
            return (8.7+3*k)/(1+k)
        def nu_mode(q):
            return (sqrt(y(q))+1.5)/q
        def heavy(q):
            return sqrt(1+2.25/q**2)
        a, b = 1., q3
        for _ in range(58):
            mid = (a+b)/2
            if heavy(mid) > nu_mode(mid):
                b = mid
            else:
                a = mid
        assert heavy(mid) == pytest.approx(nu_mode(mid))
        before, after = sqrt(y(mid))/mid, sqrt(y(q3))/q3
        lo, hi = map(Q, row["adiabatic_retained_mode_energy_fraction"])
        assert lo < after/before < hi
        work_gap = nu_mode(mid)-nu_mode(q3) - (heavy(mid)-heavy(q3))
        lo, hi = map(Q, row["excess_expansion_work_over_heavy_mass"])
        assert lo < work_gap < hi
        dq = q3*1e-5
        pressure = -q3*(sqrt(y(q3+dq))/(q3+dq)-sqrt(y(q3-dq))/(q3-dq))/(2*dq)
        k = slope*q3**4
        assert pressure/after == pytest.approx(1+2*(1-3/y(q3))*k/(k+1), rel=1e-8)


def test_energy_barrier_and_launch_guard():
    weak, transitions = inputs()
    data = pg.audit(weak, transitions)
    ref = float(Q(data["reference_vR"][0]))
    drift = float(Q(data["scalar"]["monotone_expansion_relative_modulus_drift_below"]))
    assert pi**2*ref**4*((1-drift)**2-1)**2/16 > 23
    assert pi**2*(400**2-210**2)**2/16-24 > 8.e9
    weak["results"]["history"]["instantaneous_MR_below"] = "3"
    with pytest.raises(ValueError, match="path"):
        pg.audit(weak, transitions)


def test_invalid_family_and_pole_refused():
    weak, transitions = inputs()
    levels = weak["results"]["levels"]["channels"]
    levels["mu_e"]["initial_MR"] = "1/5"
    with pytest.raises(ValueError, match="common preparation"):
        pg.audit(weak, transitions)
    with pytest.raises(ValueError, match="come first"):
        pg.retained_fraction(Q(10), Q(18))
