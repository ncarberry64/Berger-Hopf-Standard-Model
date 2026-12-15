"""Independent tests of the conditional profile inverse at the median."""
from fractions import Fraction as Q
import json

import mpmath as mp
import pytest
import sympy as sp

from bhsm.systems import source_inverse as inv


def test_fixed_volume_metric_and_current_derivatives():
    # Derive the local spatial eigenvalue directly from the two lengths.
    s, a, R, c = sp.symbols("s a R c", positive=True)
    A = R*c*sp.exp(-s*c**2/3)
    C = R*c*sp.exp(2*s*c**2/3)
    assert sp.simplify(A*A*C-(R*c)**3) == 0
    p = C/(2*A*A)+(1+a*c**2)/C
    at_round = {s: 0, a: 0}
    assert sp.simplify((-R**2*p.diff(R)).subs(at_round)-3/(2*c)) == 0
    assert sp.simplify((R*p.diff(a)).subs(at_round)-c) == 0
    difference = -sp.Rational(3, 2)*p.diff(s)
    assert difference.subs(at_round) == 0
    assert sp.simplify((R*difference.diff(a)).subs(at_round)-c**3) == 0
    assert sp.simplify((R*difference.diff(s)).subs(at_round)+2*c**3) == 0


def test_moment_inverse_and_sharp_width_bounds():
    surface = inv.readings([(1, 1, 1)])
    assert surface["weighted_mean_sin_squared"] == surface["zero_trace"] == 0
    shell = inv.readings([(Q(3, 5), 1, Q(3, 5))])
    assert shell["spatial"] == 1
    assert shell["weighted_mean_sin_squared"] == Q(16, 25)
    assert shell["weighted_variance_sin_squared"] == 0
    mixture = inv.readings([(1, "0.2", 1), ("0.6", "0.8", 1)])
    assert mixture["spatial"] > 1 > mixture["current"] > mixture["shear"]
    assert mixture["weighted_variance_sin_squared"] > 0
    with mp.workdps(40):
        rms = mp.sqrt(mp.mpf(".8"))*mp.acos(mp.mpf(".6"))
        assert mp.mpf(23)/15 > mp.sec(rms) > 1+rms**2/2


@pytest.mark.parametrize("rows", [
    [], [(0, 1, 1)], [(1, 2, 1)], [(1, -1, 1), ("0.4", 2, 1)],
    [("0.5", 1, 0)], [(1, 1, 2)],
])
def test_invalid_or_singular_input(rows):
    with pytest.raises(ValueError):
        inv.readings(rows)


def test_regular_lapse_by_direct_quadrature():
    with mp.workdps(45):
        control = inv.lapse_control()
        a = 4-32/(3*mp.pi)
        assert mp.almosteq(control["amplitude"], a)
        for name, power in (("spatial", 2), ("lapse_mean", 3), ("current", 4), ("shear", 6)):
            integral = mp.quad(lambda x: 3*mp.cos(x)**power*(1-a*mp.sin(x)**2)/2, [0, mp.pi/2])
            assert mp.almosteq(integral, control[name])
        assert mp.almosteq(control["current"], mp.mpf(1)/2+3*mp.pi/32)
        assert mp.almosteq(control["shear"], mp.mpf(5)/16+15*mp.pi/128)


def test_distinct_densities_have_the_same_first_readings():
    report = inv.indistinguishable_profiles()
    def integral(power):
        # Euler beta integral, independent of the recurrence in the audit.
        v = sp.Rational(power+1, 2)
        return sp.sqrt(sp.pi)*sp.gamma(v)/(2*sp.gamma(v+sp.Rational(1, 2)))

    divisor = report["perturbation_divisor"]
    assert sum(map(abs, inv.POLYNOMIAL)) < divisor
    for power in (2, 3, 4, 6, 8):
        gap = sum(3*a*integral(power+2*j)/divisor for j, a in
                  enumerate(report["perturbation_coefficients_ascending"]))
        expected = sp.pi*sp.Rational(report["next_probe_gap_over_pi"]) if power == 8 else 0
        assert sp.simplify(gap-expected) == 0


def test_audit_is_independent_of_callers_precision():
    with mp.workdps(17):
        first = json.dumps(inv.audit(), sort_keys=True, allow_nan=False)
    with mp.workdps(72):
        assert first == json.dumps(inv.audit(), sort_keys=True, allow_nan=False)
