"""Joint charged numerator and kinetic bounds, with no fitted pole inputs."""
from fractions import Fraction as Q

from .phase_bounds import box, check


def _ranges(**values):
    """Enclose exact held-out decimal arithmetic on an 18-place grid."""
    return {key: box(value).decimal(18) for key, value in values.items()}


def _pair(data):
    a, b = (Q(data[key]) for key in ("e_tau", "mu_tau"))
    check(0 < a < b < 1, "ordered electron and muon ratios")
    return a, b


def _forward(family, channels):
    """Use only the saved hierarchy and two computed channel shapes."""
    check(family["slots"] == [[0, 0], [5, 2], [9, 3]], "charged family order")
    a, b = _pair(family)
    w = (b-a)/(1-a)
    trace = Q(str(channels["equal_trace_center"]))
    returned = Q(str(channels["returned_center"]))
    check(abs(3*trace-(1+a+b)) < Q(1, 10**10), "shared intrinsic vertices")
    check(0 < min(trace, returned) <= max(trace, returned) < Q(1, 2), "low centers")
    record = _ranges(e_tau=a, mu_tau=b, vertex_weight=w,
                     trace_center=trace, moving_center=returned)
    return a, b, w, record


def _sharp_center(a, b, w, e, m, gap):
    """Minimum center of the mean of the two tau-normalized endpoint forms."""
    t = m*(1-b)+(1-w)*e*(1-a)
    u = m*b*(1-b)+(1-w)*e*a*(1-a)
    # Smaller root of gap*(1-B)^2 = (2B-1)*T - U, without cancellation.
    radical = box(t*t+gap*(t-u)).sqrt()
    center = (t+u+gap)/(t+gap+radical)
    check(b < center.lo < center.hi < 1, "interior center above both light slots")
    # Equality test only. The rank-one extremizer is not used in the action.
    left, right = (center-a)/(1-center), (center-b)/(1-center)
    residual = m*right*right+(1-w)*e*left*left-w
    check(residual.lo <= 0 <= residual.hi and residual.hi-residual.lo < Q(1, 10**55),
          "sharp signed endpoint inequality")
    return _ranges(average_center_floor=center,
                   equal_light_weights_tau_floor=(2*center-a-b)/(1-center))


def audit(family, reference, channels):
    """Necessary tests on complex chirality-changing terms and unequal kinetic legs."""
    a, b, w, forward = _forward(family, channels)
    check(reference["inputs_to_projection"] is False, "held-out comparison only")
    e, m = _pair(reference)
    combined = m+(1-w)*e
    gap = w-combined
    check(gap > 0, "outside the saved positive affine gap")
    odd_cost = (b-a)*(1-b)
    dispersive_cost = m*m+(1-w)*e*e+w
    return dict(
        status="conditional joint bounds on the original charged weights",
        assumptions=[
            "fixed slot assignment, common state and clock, stable rest poles",
            "positive kinetic contractions on each leg, nondecreasing forms through tau",
            "complex affine odd numerator for the exclusion and center threshold",
            "saved inverse-channel shapes for the low-center budgets",
            "optional dispersive bound requires one positive block spectral measure above tau",
        ],
        before_comparison=forward,
        empirical_reference=dict(source="Operation Muon post-comparison",
                                 **_ranges(e_tau=e, mu_tau=m)),
        low_centers=_ranges(
            signed_gap=gap, mu_tau_floor_if_e_exact=m+gap,
            mu_relative_error_floor_if_e_exact=gap/m,
            max_relative_error_floor=gap/combined,
            normalized_nonaffine_floor=gap,
            quadratic_cost=odd_cost, quadratic_only_floor=gap/odd_cost),
        sharp=_sharp_center(a, b, w, e, m, gap),
        optional_spectral=_ranges(
            dispersive_cost=dispersive_cost,
            spectral_fraction_per_gap_mass_floor_if_static_affine=gap/dispersive_cost,
            gap_mass_ceiling_if_static_affine=dispersive_cost/gap),
        relative_error=None, physical_prediction=False, physical_poles_derived=False)
