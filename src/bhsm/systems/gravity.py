"""Conditional exterior compatibility of three gravity responses.

All lengths in the portable control are in units of a positive R1 screening
radius. No source or parameter of a microscopic BHSM action is supplied here.
"""
from fractions import Fraction as Q
from math import comb


def _rational(value):
    if type(value) not in (int, str, Q):
        raise TypeError("use exact rational values")
    return Q(value)


def _sum(*rows):
    return tuple(sum(row[i] for row in rows if len(row) > i)
                 for i in range(max(map(len, rows))))


def _mul(x, y):
    out = [Q(0)] * (len(x) + len(y) - 1)
    for i, a in enumerate(x):
        for j, b in enumerate(y):
            out[i + j] += a * b
    return tuple(out)


def _D(row):
    """R*d/dR acting on polynomials in t = (1 + (rV/r)^3)^(-1/2)."""
    return _mul((0, Q(3, 2), 0, Q(-3, 2)),
                tuple(i * c for i, c in enumerate(row) if i))


def _positive_coefficients(poly):
    """Coefficients after t=(6/7+u)/(1+u), clearing (1+u)^degree."""
    out = [Q(0)] * len(poly)
    for i, value in enumerate(poly):
        for j in range(i + 1):
            for k in range(len(poly) - i):
                out[j+k] += (value * comb(i, j) * Q(6, 7)**(i-j)
                             * comb(len(poly)-1-i, k))
    return tuple(out)


def invariant_certificate():
    """Exact polynomial certificate for 18 <= R^2 (Delta Y)'/Y' <= 35."""
    # For each ray component y of the exterior surface density, D y = -a y.
    # p = D^2 y/y, n = -(D-2) D^2 y/y. Radial Delta = R^(-2) D^2.
    a = (Q(1, 2), Q(3), Q(3, 2))
    p = _sum(_mul(a, a), _mul((-1,), _D(a)))
    n = _sum(_mul(_sum(a, (2,)), p), _mul((-1,), _D(p)))
    lower = _positive_coefficients(_sum(n, _mul((-18,), a)))
    upper = _positive_coefficients(_sum(_mul((35,), a), _mul((-1,), n)))
    if min(lower + upper) < 0 or lower[0] <= 0 or upper[0] <= 0:
        raise ArithmeticError("failed sign certificate")
    return {"lower": list(map(str, lower)), "upper": list(map(str, upper))}


def annular_gap(inner, outer, rv=1, support=1):
    """Bound the normalized weak residual on two compact annuli.

    All radii and the maximum matter/tracer support are in the same units.
    Return a conservative gap. A zero gap leaves this test inconclusive.
    """
    a, b = map(_rational, inner)
    c, d = map(_rational, outer)
    rv, support = _rational(rv), _rational(support)
    if not (0 <= support < a < b < c < d and rv > 0):
        raise ValueError("positive length and disjoint exterior annuli required")
    if 36*rv**3 > 13*a**3:
        raise ValueError("exterior certificate requires t >= 6/7")
    invariant_certificate()
    p, q = 18/b**2, 35/c**2
    return {"inner_inverse_length_squared_min": str(p),
            "outer_inverse_length_squared_max": str(q),
            "max_absolute_normalized_residual_min": str(max(Q(0), (p-q)/(p+q))),
            "separated": p > q}


def response():
    """A dimensionless conditional theorem. No empirical or native coefficients."""
    inner, outer = ("3/2", "8/5"), ("5", "11/2")
    return {
        "status": "conditional_exterior_incompatibility",
        "physical_prediction": False,
        "sources": [
            "Project NightCrawler, A Unified Geometric Field Equation for Laboratory Gravity "
            "and Cosmological Structure, equations 3 and 17",
            "Cubic-Galileon Scalar-Metric Bridge, conditional R1 action",
            "R1 local coupling derivation, regular spherical branch",
        ],
        "assumptions": [
            "R1 isolated spherical positive mass, weak metric, leading quasi-static "
            "cubic response with positive enhancement and no extra scalar source",
            "same motion and light potential, ideal full straight-ray projection",
            "screened alternative with a single finite positive length, "
            "compact source, constant metric slip and no independent force term",
            "same projected exterior density up to constant gain and sheet",
        ],
        "control": {"length_unit": "R1 screening radius", "support_max": "1",
                    "inner": list(inner), "outer": list(outer)},
        "sign_certificate": invariant_certificate(),
        "bounds": annular_gap(inner, outer),
        "empirical_reference": None,
        "relative_error": None,
        "blocked": [
            "microscopic state, reduced action, stress, clock and optical normalization",
            "material and environmental evolution, outer matching and projection errors",
            "independent tracer and projected density with joint error bounds",
        ],
    }
