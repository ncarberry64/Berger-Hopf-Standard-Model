"""Directional ESR test on the Ti dimers of Yang et al. (2017).

Compare with the held magnetic overlap at f29a0352. The conversion to an
effective spin Hamiltonian is a hypothesis being tested, not an action input.
"""
from fractions import Fraction as Q
from math import exp, log, sqrt

from .phase_bounds import Ball, box, check

SOURCE = "https://arxiv.org/pdf/1712.04082#page=4"
CELL = 2.88  # angstroms
# Fig. 2(b), in plotted frequency units. No error bars assigned to these labels.
LABELS = {(2, -3): 48, (3, 2): -60, (0, 3): 920}
# Broad envelope around the repeated, near 300-370 MHz Fig. 2(d) points.
# A plot reading, not experimental confidence bounds.
MID_READ = (290, 380)


def geometry(n, m):
    """Squared separation in cell units and squared cosine to in-plane [110]."""
    k = n*n+m*m
    check(k > 0, "nonzero bond required")
    return k, Q((n+m)**2, 2*k)


def calibrated(first=48, second=-60):
    """Coefficients of the linear angular dependence at fixed far separation."""
    a, b = geometry(2, -3)[1], geometry(3, 2)[1]
    slope = (second-first)/(b-a)
    return first-a*slope, slope


def bare(n, m, p):
    """Far-pair exact interpolation transferred to a third bond, no other terms."""
    check(0 < p <= 1, "squared in-plane fraction")
    k, eta = geometry(n, m)
    A, B = calibrated()
    # C' = C/(1+x)^4, x = d_far²/(4L²), C' x = B/(3p).
    cx = B/(3*p)
    scaled = A+2*cx
    x = cx/scaled
    y = x*k/13
    return float(scaled*((1+x)/(1+y))**4*(1-2*y+3*p*eta*y))


def _factor(y, p, k, eta):
    """Scaled residual of knot plus dipole after eliminating the free dipole."""
    t = Q(k, 13)
    ratio = (box(1/t).sqrt()/t).coarse(16)
    s = 1/(1-(1-t)*y)
    v = s*s*s*s
    return (1-y)*(v-ratio)-(2-3*eta*p)*y*(t*v-ratio)


def _bisect(interval):
    mid = (interval.lo+interval.hi)/2
    return Ball(interval.lo, mid), Ball(mid, interval.hi)


def dipole_certificate(padding=5, lower=500):
    """Rational interval proof, including every positive width and both scale signs.

    If all three Fig. 2(b) splittings are within padding, every solution of
    the two-term template has Fig. 2(d) k=10, eta=1/5 splitting > lower.
    """
    check(type(padding) is int and padding >= 0, "nonnegative integer stress allowance")
    def line(v):
        return Ball(v-padding, v+padding)
    f, g, near = [line(LABELS[b]) for b in ((2, -3), (3, 2), (0, 3))]
    A, B = calibrated(f, g)
    # The radial ratios are algebraic. Enclose before any elimination.
    def base(k, eta):
        t = Q(13, k)
        return (t*box(t).sqrt()*(A+B*eta)).coarse(16)
    delta = near-base(9, Q(1, 2))
    check(delta.lo > 0, "nonzero short-bond residual")
    middle = base(10, Q(1, 5))
    pending = [(Ball(0, 1), Ball(Q(1, 2), 1), 0)]
    rejected = positive = depth = 0
    while pending:
        y, p, level = pending.pop()
        depth = max(depth, level)
        short = _factor(y, p, 9, Q(1, 2))
        constraint = (p*A+B/3)*short-p*(1-2*y)*delta
        if constraint.lo > 0 or constraint.hi < 0:
            rejected += 1
            continue
        if short.lo*short.hi > 0:
            value = middle+delta*_factor(y, p, 10, Q(1, 5))/short
            if value.lo > lower:
                positive += 1
                continue
        check(level < 24, "unresolved interval in dipole comparison")
        if y.hi-y.lo >= (p.hi-p.lo)/8:
            pending.extend((part, p, level+1) for part in _bisect(y))
        else:
            pending.extend((y, part, level+1) for part in _bisect(p))
    check(positive > 0 and rejected > 0, "nontrivial cover")
    return {"input_stress_MHz": padding, "tested_lower_MHz": lower,
            "max_depth": depth, "excluded_boxes": rejected, "bounded_boxes": positive}


def exchange_model(p):
    """Interpolate the three labels with a dipole and an exponential scalar exchange."""
    A, B = map(float, calibrated())
    check(0 < p <= 1, "nonzero field projection")
    dip = -B/(3*p)
    j_far = A-dip
    j_near = LABELS[(0, 3)]-dip*(13/9)**1.5*(1-1.5*p)
    check(0 < j_far < j_near, "positive decreasing scalar required")
    length = CELL*(sqrt(13)-3)/log(j_near/j_far)
    return j_near, length, dip


def transfer(n, m, p=1):
    """In MHz, in the same high-field model as the calibration."""
    j_near, length, dip = exchange_model(p)
    k, eta = geometry(n, m)
    return (j_near*exp(-CELL*(sqrt(k)-3)/length)
            + dip*(13/k)**1.5*(1-3*p*float(eta)))


def contrast_width():
    """Knot width mimicking a point dipole's angular contrast on just two shells."""
    t = 10/13
    r = t**(-5/8)
    x = (r-1)/(1-r*t)
    return CELL*sqrt(13/x)/2


def comparison(predicted, observed):
    return {"calculated": format(predicted, ".10g"), "reference": observed,
            "relative_error": format(abs(predicted-observed)/abs(observed), ".9g")}


def audit():
    J, length, dip = exchange_model(1)
    certificate = dipole_certificate(20, 600)
    floor = certificate["tested_lower_MHz"]
    check(transfer(3, -1) < MID_READ[1] < floor and bare(0, 3, 1) < 0, "material contrast")
    p_grid = {}
    for p in (1, .96, .9, .8):
        j, d, _ = exchange_model(p)
        p_grid[str(p)] = {"length_A": format(d, ".9g"), "short_J_MHz": format(j, ".9g"),
                          "middle_eta_one_fifth_MHz": format(transfer(3, -1, p), ".9g")}
    return {
        "source": SOURCE,
        "scope": "retrospective label interpolation and cross-geometry screen, no action fit",
        "temperature_K": "1.2", "field_T": "0.9", "cell_A": str(CELL),
        "reference_MHz": {str(k): v for k, v in LABELS.items()},
        "geometry": "oxygen grid, [110] field projection, p is its squared fraction",
        "angular_intercept_slope_MHz": [str(v) for v in calibrated()],
        "bare_in_plane_short_MHz": comparison(bare(0, 3, 1), 920),
        "bare_sign_fails_for_all_nonzero_projections": True,
        "overlap_plus_dipole": {
            "status": "excluded within stated stress window for p in [1/2,1]",
            "controls": "one positive common L and two arbitrary signed scales",
            "stress_is_not_experimental_error": True, **certificate,
            "middle_marker_read_MHz": list(MID_READ),
            "absolute_miss_lower_bound_MHz": floor-MID_READ[1],
            "relative_miss_lower_bound": str(Q(floor-MID_READ[1], MID_READ[1])),
        },
        "exponential_plus_dipole": {
            "status": "three calibrated quantities assuming in-plane field, other tilts shown separately",
            "dipole_far_MHz": format(dip, ".9g"),
            "compared_to_overlapping_published_fit": {
                "short_J_MHz": comparison(J, 970), "length_A": comparison(length, .40)},
            "plot_checks_in_plane_MHz": {
                "k10_eta_one_fifth": comparison(transfer(3, -1), 330),
                "k10_eta_four_fifths": comparison(transfer(3, 1), 200),
                "k18_eta_one": comparison(transfer(3, 3), -50)},
            "reference_status": "rough marker readings, 330 summarizes a spread not one precision datum",
            "tilt_sensitivity": p_grid,
        },
        "angular_contrast_only_width_mimicking_dipole_A": format(contrast_width(), ".9g"),
        "physical_electron_length_measured": False, "physical_prediction": False,
    }
