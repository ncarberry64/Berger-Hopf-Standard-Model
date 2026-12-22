"""Identify which radial moments the round Dirac state and shape probe test.

Conditional comparison of a common positive bilinear with the intrinsic
answer at the median. The lapse ratio and profile are held fixed in each
metric variation. See docs/source_inverse.md for the continuum argument.
"""
from fractions import Fraction as Q

import mpmath as mp

from .phase_bounds import check, val


def readings(rows):
    """Exact finite measure. Each row is cos(depth), probability, lapse ratio."""
    cells = [tuple(map(val, row)) for row in rows]
    check(sum(w for _, w, _ in cells) == 1, "unit temporal residue required")
    check(all(0 < c <= 1 and w >= 0 and n > 0 and (c < 1 or n == 1)
              for c, w, n in cells), "invalid profile or lapse")
    m0, m1, m2 = (sum(w*n*c**power for c, w, n in cells) for power in (-1, 1, 3))
    lapse = sum(w*n for _, w, n in cells)
    # The difference of two regular probes with the same trace.
    zero_trace = sum(w*n*c*(1-c*c) for c, w, n in cells)
    check(m0 >= lapse >= m1 >= m2 > 0 and m1-m2 == zero_trace, "moment ordering")
    check(m0*m1 >= lapse**2 and m0*m2 >= m1**2, "moment positivity")
    return {
        "spatial": m0, "lapse_mean": lapse, "current": m1, "shear": m2,
        "zero_trace": zero_trace, "weighted_mean_sin_squared": 1-m1/m0,
        "weighted_variance_sin_squared": m2/m0-(m1/m0)**2,
    }


def cosine_factor(j):
    """Integral of cos(x)^j on [0, pi/2], relative to 1 (odd) or pi/2 (even)."""
    check(type(j) is int and j >= 0, "nonnegative integer power required")
    value = Q(1)
    for n in range(j, 1, -2):
        value *= Q(n-1, n)
    return value


def lapse_control():
    """Test a smooth lapse that preserves the free spatial coefficient exactly."""
    def integral(j):
        q = cosine_factor(j)
        return (mp.pi/2 if j % 2 == 0 else mp.mpf(1))*q.numerator/q.denominator

    norm = integral(3)
    amplitude = (integral(2)-norm)/(integral(2)-integral(4))

    def read(j):
        return ((1-amplitude)*integral(j)+amplitude*integral(j+2))/norm

    check(0 < amplitude < 1 and mp.almosteq(read(2), 1), "invalid lapse control")
    check(read(2) > read(3) > read(4) > read(6) > 0, "missing lapse mismatch")
    return {"amplitude": amplitude, "spatial": read(2), "lapse_mean": read(3),
            "current": read(4), "shear": read(6), "zero_trace": read(4)-read(6)}


# P(f) is orthogonal to the temporal and three spatial tests under cos^3 x dx.
# The sum of absolute coefficients gives a uniform positivity bound.
POLYNOMIAL = (4, -65, 262, -376, 176)


def indistinguishable_profiles():
    """Check two positive densities with identical readings through shear."""
    def overlap(j):
        return sum(a*cosine_factor(j+2*k) for k, a in enumerate(POLYNOMIAL))

    bound = sum(map(abs, POLYNOMIAL))
    check(all(overlap(j) == 0 for j in (3, 2, 4, 6)), "moment mismatch")
    # Difference of the f^3 probe divided by pi. The normalized measures
    # are cos^3 x (1 +/- P/(bound+1)) dx / integral(cos^3 x).
    gap = overlap(8)/((bound+1)*cosine_factor(3))
    check(gap > 0, "higher probe did not distinguish the profiles")
    return {
        "perturbation_coefficients_ascending": list(POLYNOMIAL),
        "perturbation_divisor": bound+1,
        "equal_moments": ["temporal", "spatial", "current", "shear"],
        "next_probe_gap_over_pi": str(gap),
    }


def audit():
    boundary = readings([(1, 1, 1)])
    check(boundary["spatial"] == boundary["current"] == boundary["shear"] == 1,
          "intrinsic limit")
    with mp.workdps(45):
        control = {k: mp.nstr(v, 18) for k, v in lapse_control().items()}
    return {
        "scope": "conditional round tangential Dirac comparison at fixed profile",
        "assumptions": ["normalized positive common bilinear, positive fixed lapse ratio",
                        "axial connection probe and shape taper f=cos^2 x",
                        "same angular mode, occupation and median units"],
        "intrinsic_limit": {k: str(v) for k, v in boundary.items()},
        "positive_width_implies": "spatial > current > shear",
        "lapse_control": {"probability": "(3/2) cos^3 x dx on one cap",
                          "lapse": "1-amplitude*sin^2 x", **control},
        "finite_data_ambiguity_at_unit_lapse": indistinguishable_profiles(),
        "smooth_profile_matches_all_intrinsic_readings_in_this_class": False,
        "physical_source_selected": False, "physical_prediction": False,
        "empirical_reference": None, "relative_error": None,
    }
