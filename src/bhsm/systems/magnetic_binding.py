"""Magnetic work, boost and clock test for a matched bound-state gap.

Each triple is ordered (-B, 0, B), with fixed state labels. All arithmetic
is exact. The finite-field inverse is conditional on an affine *difference*
of generalized moments in one fixed work ensemble.
"""

from fractions import Fraction as Q

from bhsm.systems.matter import static_boost


def _q(x):
    if type(x) not in (int, Q, str):
        raise TypeError("use rational strings, integers or Fraction")
    return Q(x)


def reversal(readings):
    """Extract odd and even shifts, invariant under a constant additive offset."""
    minus, zero, plus = map(_q, readings)
    return (plus - minus)/2, (plus + minus)/2 - zero


def work(field, moment, susceptibility):
    """Integrate -[moment + susceptibility * B] dB into odd and even shifts."""
    b, m, chi = map(_q, (field, moment, susceptibility))
    if b <= 0:
        raise ValueError("positive reversal magnitude required")
    return -m*b, -chi*b*b/2


def residual(readings, expected):
    """Subtract the independently supplied odd and even work or clock shifts."""
    odd, even = map(_q, expected)
    a, b = reversal(readings)
    return a - odd, b - even


def rescale(shifts, lapse_ratio, field_ratio):
    """Transport a pair to a second clock and local field magnitude."""
    a, b = map(_q, shifts)
    n, s = map(_q, (lapse_ratio, field_ratio))
    if n <= 0 or s <= 0:
        raise ValueError("positive lapse and local field ratios required")
    return n*s*a, n*s*s*b


def recover_ratios(first, second):
    """Infer (lapse ratio, local field ratio) from two reversal triples."""
    a, b = reversal(first)
    c, d = reversal(second)
    if (bool(a), bool(b)) != (bool(c), bool(d)) or a*c < 0 or b*d < 0:
        raise ValueError("incompatible with positive station ratios")
    if not a or not b:
        raise ValueError("a single parity cannot separate clock and field ratios")
    odd, even = c/a, d/b
    return odd*odd/even, even/odd


def _boost_residual(energy, stress, expected):
    """Compare all nine entries of three measured or computed boost tensors."""
    rows = [static_boost(e, t) for e, t in zip(energy, stress, strict=True)]
    return max(abs(r) for i in range(3) for j in range(3)
               for r in residual([row[i][j] for row in rows], expected if i == j else (0, 0)))


def audit(saved):
    """Test a dimensionless synthetic matched energy gap. No spectrum is used."""
    if (saved["mass_magnetic"]["physical_moment"] is not None
            or saved["lepton"]["physical_F2"] is not None
            or saved["matter_cycle"]["physical_prediction"] is not False
            or saved["motion_light"]["physical_prediction"] is not False):
        raise ValueError("review changed magnetic, matter or metric assumptions")

    # Independent rational control. The complete matched gap is 7 - B - B².
    # At the second station the local field is stronger by 3/2.
    b = Q(1, 8)
    local = (Q(455, 64), 7, Q(439, 64))
    expected = work(b, 1, 2)
    zero = ((0, 0, 0),) * 3
    boost_error = _boost_residual(local, [zero]*3, expected)

    def readings(strength, lapse):
        return [lapse*(7 - x - x*x) for x in (-strength, 0, strength)]

    second = readings(3*b/2, Q(99, 100))
    n, s = recover_ratios(local, second)
    # Keep both doubled-field triples out of the inversion.
    doubled = readings(2*b, 1)
    remote = readings(3*b, Q(99, 100))
    control = residual(remote, rescale(reversal(doubled), n, s))
    if (any(residual(local, expected)) or boost_error or any(control)
            or any(residual(doubled, rescale(reversal(local), 1, 2)))
            or any(residual(remote, rescale(reversal(second), 1, 2)))
            or (n, s) != (Q(99, 100), Q(3, 2))):
        raise ArithmeticError("matched work, boost or clock check failed")

    endpoint = residual(local, (expected[0], -2*b*b))
    drift = residual(second, rescale(expected, n, 1))
    if not endpoint[1] or not all(drift):
        raise ArithmeticError("negative control lost sensitivity")

    return {
        "status": "conditional",
        "assumptions": ["matched complete stationary assembly", "affine moment difference",
                        "static lapse and common calibrated clock units"],
        "synthetic_gap": "7 - B - B^2",
        "local_field": str(b),
        "work_odd_even": list(map(str, expected)),
        "max_boost_residual": str(boost_error),
        "recovered_lapse_ratio": str(n),
        "recovered_local_field_ratio": str(s),
        "doubled_field_residual": list(map(str, control)),
        "endpoint_product_even_residual": str(endpoint[1]),
        "equal_field_assumption_residual": list(map(str, drift)),
        "physical_binding_response": None,
        "physical_prediction": False,
        "empirical_reference": None,
        "relative_error": None,
    }
