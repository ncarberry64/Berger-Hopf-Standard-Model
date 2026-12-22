"""All spatial modes of two signed Maxwell-Dirac legs on a moving round surface.

The proof in docs/finite_transport.md uses an analytic band norm and positive
Volterra comparison. Endpoint decisions below use rational upper bounds.
"""
from fractions import Fraction as Q
from math import factorial

from .gap_metric import fmt, require

SIGMA = Q(21, 20)
LAMBDA = Q(1, 300)
LINEAR = Q(5, 2)
PAIR = Q(3)
LAUNCH_CAP = Q(17, 1000)
ANGLE = Q(1, 10000)
RETURN_RATIO = Q(2, 25)


def _upper_series(x, step, offset, terms=16):
    """Upper bound exp(x) or sinh(sqrt(x))/sqrt(x) by a positive tail."""
    require(x >= 0 and (step, offset) in ((1, 0), (2, 1)), "series")
    n = step*terms+offset
    ratio = x*factorial(n)/factorial(n+step)
    require(ratio < 1, "uncontrolled series tail")
    return (sum(x**k/factorial(step*k+offset) for k in range(terms))
            + x**terms/factorial(n)/(1-ratio))


def comparison(time, mass_error, contrast, cap):
    """If the resulting upper bound is smaller than cap, the bootstrap closes."""
    require(time > 0 and mass_error >= 0 and 0 < contrast <= 1 and cap > 0, "inputs")
    # The current difference has norm <= (10 + 6 cap) e for the signed pair.
    gain = (LINEAR+PAIR*cap)*LAMBDA*(4*LINEAR+2*PAIR*cap)
    a = LINEAR*mass_error+Q(21, 10)*LAMBDA*contrast/3
    b = mass_error+LINEAR*LAMBDA*contrast/3+gain/3
    c = gain/2
    rate2 = c+b*b/4
    bound = a*time*_upper_series(b*time/2, 1, 0)*_upper_series(rate2*time*time, 2, 1)
    require(bound < cap, "interval exceeds proved perturbation budget")
    return a, b, c, bound


def _report(t, mu, contrast, cap):
    a, b, c, bound = comparison(t, mu, contrast, cap)
    return dict(conformal_duration=t, mass_error=str(mu), contrast_ceiling=str(contrast),
                error_budget=str(cap), comparison_coefficients=[str(v) for v in (a, b, c)],
                estimated_upper_for_display=fmt(float(bound)), strict_budget_verified=True)


def _windows(saved):
    """Transfer archived free gaps to pointwise margins, never projected outputs."""
    width = Q(saved["window_half_width"])
    rows = []
    centers = [("pi/6", Q(4, 9)), ("2 atan(7)/3", Q(44, 45)),
               ("pi/2", Q(-4, 9)), ("5 pi/6", Q(4, 9))]
    for item, (label, charge) in zip(saved["windows"], centers, strict=True):
        du, dw = map(Q, item["comparison_upper_lower_gaps"])
        require(du+dw == Q(1, 9) and item["center_tau"] == label, "comparison gaps")
        # sqrt(2) < 3/2. The density error is < 6 times the spinor error.
        margin = Q(2, 3)*(min(abs(du), abs(dw))-3*width)-LAUNCH_CAP
        cap_charge = Q(7, 33)*(abs(charge)-3*width)-3*LAUNCH_CAP
        require(margin > 0 and cap_charge > 0, "node or charge sign unresolved")
        rows.append(dict(center=label, column_norm_above=str(margin),
                         relative_winding=int(dw < 0)-int(du < 0),
                         north_charge_over_q_sign=1 if charge > 0 else -1,
                         absolute_north_charge_over_q_above=str(cap_charge)))
    return rows


def audit(prior, knot, electron):
    old = prior["results"]["winding"]
    mu = Q(old["controls"]["mu"])
    q2 = Q(old["controls"]["q_squared_over_Z"])
    require(not old["raw_local_continuity_exact"] and
            knot["results"]["formation"]["formation"]["upper_jacobian_at_event"] == "-4/27"
            and electron["results"]["surface"]["lowest_R_frequency"] == 2, "same launch")
    require(0 < mu < Q(1, 2000) and q2 == Q(1, 16)
            and q2/(2*Q("3.14")**2) < LAMBDA, "conformal controls")
    require(5*SIGMA**2 < LINEAR**2 and Q(28, 5)*SIGMA**2 < LINEAR**2
            and 14*SIGMA**4/4 < Q(21, 10)**2 and 8 < PAIR**2, "band estimates")
    launch = _report(3, Q(1, 1000), Q(1), LAUNCH_CAP)
    windows = _windows(old)
    degrees = [row["relative_winding"] for row in windows]
    require(degrees == [-1, 0, 1, -1] and Q(1, 27) > LAUNCH_CAP, "winding separation")
    # For any smaller phase angle scale the comparison by the ratio of angles.
    contact = _report(12, Q(0), ANGLE, RETURN_RATIO*ANGLE)
    column = mu/25-RETURN_RATIO*ANGLE
    # z and d are bounded in finite_state. Difference of two first harmonics.
    signal = Q(99, 100)-6*RETURN_RATIO
    require(column > 0 and signal > Q(1, 2) and
            (1-Q(1, 1000)**2)*(1-ANGLE**2/24) > Q(99, 100), "unscreened margin")
    return {
        "status": "conditional continuum bounds in prescribed round motion",
        "assumptions": ["intrinsic Maxwell-Dirac pair, opposite reference subtraction",
                        "smooth positive radius, spatially uniform mass, one scalar potential",
                        "zero initial transverse field and velocity, Gauss imposed"],
        "analytic_weight": str(SIGMA), "dimensionless_source_upper": str(LAMBDA),
        "saved_launch": {**launch, "windows": windows, "sequence": degrees,
                         "at_least_one_global_column_above": str(Q(1, 27)-LAUNCH_CAP),
                         "minimum_further_node_times": 4, "permanent_link": False},
        "phase_offset": {**contact, "cycles": 12, "offset_interval": "(0,1/10000]",
                         "occupied_column_minimum_above": fmt(float(column)),
                         "max_abs_signed_density_over_phase_above": str(signal),
                         "occupied_relative_winding": -1, "nonzero_electric_field": True,
                         "sustained_for_arbitrary_time_proved": False},
        "all_spatial_modes_retained": True, "local_continuity_exact": True,
        "total_signed_charge_over_q": 0, "parent_motion_derived": False,
        "pressure_of_perturbed_pair_closed": False, "physical_prediction": False,
        "empirical_reference": None, "relative_error": None,
    }
