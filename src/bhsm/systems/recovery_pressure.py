"""Compare smooth pole stress and width balance for the same material label."""
from fractions import Fraction as Q
from math import pi

from .gap_metric import fmt, require
from .recovery_scalar import inertia, launch


def moments(x):
    """x is pi squared. All four expressions result from analytic integration."""
    pole = 10*(2205*x-21632)/(43264-3675*x)
    width = (2547456-229075*x)/(385*(43264-3675*x))
    normal_pole = -25*(120*x-539)/(24*x*x)
    normal_width = -75/(2*x)+1463/(96*x*x)
    return pole, width, normal_pole, normal_width


def separate():
    """Disjoint rational enclosures, without assigning a normal energy scale."""
    lo, hi = Q("3.1415926")**2, Q("3.1415927")**2
    small, big = 43264-3675*hi, 43264-3675*lo
    pole = (10*(2205*lo-21632)/big, 10*(2205*hi-21632)/small)
    width = ((2547456-229075*hi)/(385*big), (2547456-229075*lo)/(385*small))
    n = (25*(120*lo-539)/(24*hi**2), 25*(120*hi-539)/(24*lo**2))
    w = (75/(2*hi)-1463/(96*lo**2), 75/(2*lo)-1463/(96*hi**2))
    require(0 < small and min(pole+width+n+w) > 0, "positive ratios")
    require(Q(".02703") < pole[0]/n[1] < pole[1]/n[0] < Q(".02704")
            and Q(".02921") < width[0]/w[1] < width[1]/w[0] < Q(".02922"),
            "overlapping material conditions")
    require(width[0]-Q(".02704")*w[1] > Q(".0079")
            and pole[1]-Q(".02921")*n[0] < Q("-.0149"), "residual signs")
    return True


def audit(restoration, induction, parent, finite, baseline):
    mu = float(induction["mu0"])
    require(parent["results"]["antipodal"]["net_electric_charge"] == 0
            and not restoration["results"]["odd_contact"]["pole_stress_resolved"]
            and not finite["results"]["return"]["pointwise_parent_solved"],
            "open material test")
    pressure = launch(mu, 0., inertia(mu, baseline))["trace"]
    A, B, J, D = moments(pi*pi)
    tip, width = -A/J, -B/D
    return {
        "scope": "necessary derivatives for the folded material-label continuation",
        "assumptions": ["identity material and normalized carrier on both sides",
                        "intrinsic angular energy reads the common inverse radius",
                        "the only other profile derivative is through the dressed normal form",
                        "explicit local stresses regular at the tips"],
        "normal_derivative_over_trace_needed_at_tip": fmt(tip),
        "normal_derivative_over_trace_needed_at_stationary_width": fmt(width),
        "width_derivative_over_trace_if_tip_regular": fmt(B+tip*D),
        "tip_moment_over_trace_if_width_stationary": fmt(A+width*J),
        "incompatible_for_nonzero_trace": separate(),
        "example_if_same_projected_trace": {
            "R0_pressure": fmt(pressure),
            "R0_width_derivative_if_tip_regular": fmt(pressure*(B+tip*D)),
        },
        "normal_law_selected": False, "dynamic_width_excluded": False,
        "physical_prediction": False, "relative_error": None, "empirical_reference": None,
    }
