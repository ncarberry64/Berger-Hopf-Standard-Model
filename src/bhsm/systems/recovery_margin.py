"""Whole-sphere rank estimate under prescribed coefficient bounds.

The absorption argument and precise norm are given in docs/recovery_margin.md.
No angular truncation or empirical fit enters these rational checks.
"""
from fractions import Fraction as Q

from .gap_metric import fmt, require


def budgets(T=Q(1, 40), W=Q(4, 100000), M=Q(1, 100), field0=Q(9, 1000), A0=Q(1, 100000)):
    """Return conservative bootstrap ceilings, or fail if they do not close."""
    field, error = Q(1, 100), Q(12, 10**6)
    rate = Q(1, 300)
    require(T > 0 and min(W, M, field0, A0) >= 0, "input bounds")
    # sigma(t)=1.05 exp(-t) must stay strictly above one.
    require(Q(21, 20)*(1-T) > 1 and 9*M < 1 and 6*W < 1, "radius or loss")
    require(Q(5, 2)+3*error < Q("2.51"), "multiplier")
    source = (1+3*W)*(10+(20+12*error)*error)
    field_upper = field0+T*(9*M*field+rate*source)
    integral_A = A0*T+(1+3*M)*field*T**2/2
    error_upper = Q("2.51")*(T*W+(1+3*W)*integral_A)
    require(field_upper < field and error_upper < error, "insufficient bootstrap margin")
    return {
        "duration": str(T), "Dirac_disturbance": str(W),
        "Maxwell_disturbance_with_one_derivative": str(M),
        "initial_displacement_and_magnetic": str(field0), "initial_connection": str(A0),
        "field_ceiling": str(field), "spinor_error_ceiling": str(error),
        "field_majorant": str(field_upper), "spinor_majorant": str(error_upper),
    }


def margin(mu, T, error):
    """Singular-value and electric dipole bounds for |s| <= mu/30."""
    require(Q(".00044") < mu < Q(".00045"), "mass scale")
    gap = 1/(Q(3, 2)+mu**2/3)-Q(2, 5)-4*T/128
    require(gap > Q(".265") and Q("1.42")**2 > 2, "frequency gap")
    free = (gap-(2+2*mu)/30)/(4*Q("1.001"))
    remainder = free-Q("1.42")*error/mu
    dipole = (1-(mu/30)**2)*(1-mu**2-T)-(20+12*error)*error
    require(remainder > Q(".010") and dipole > Q(".974"), "rank or dipole margin")
    require(Q(".974")/(32*Q(22, 7)**2) > Q(".0035")*Q(".867")
            and Q(".867")**2 > Q(3, 4), "Gauss lower bound")
    return {
        "abs_weight_at_most": "mu0/30", "relative_degree": -1,
        "least_block_singular_value_over_mu0_above": "0.010",
        "rank_lower_bound_over_mu0_for_display": fmt(float(remainder)),
        "signed_dipole_above": "0.974", "displacement_rms_above": "0.0035",
    }


def launch_check(gamma_limit, W, M, field0):
    """Linear metric data at the initial slice, not a bound on later metrics."""
    sigma = Q(21, 20)
    # 1/(32 pi^2), times (4/3) grad(t) with RMS sqrt(3)/2 in band one.
    rate = 1/(32*Q("3.14")**2)
    field2 = sigma**2*5*(4*rate/3)**2*Q(3, 4)
    require(field2 < field0**2, "launch field")
    # Constant plus degree-two launch scalar. Q=t^2-1/4 has norm 1/4 in L2.
    require(14*sigma**4/16 < Q("1.04")**2, "quadratic weight")
    require((2*Q("4.0001")+2*rate/3)/6 < Q("1.334")
            and 8*rate/90 < Q(".0003"), "metric coefficients")
    coeff = Q("1.334")+Q("1.04")*Q(".0003")
    deriv = 3*Q("1.04")*Q(".0003")
    dirac = gamma_limit*(Q(9, 2)*coeff+Q(3, 2)*deriv)
    constitutive = 3*gamma_limit*(coeff+2*Q("1.04")*Q(".0003"))
    require(0 < dirac < W and constitutive < M, "linear launch too large")
    return {"linear_launch_gamma_at_most": str(gamma_limit),
            "linear_metric_Dirac_ceiling": str(dirac),
            "linear_metric_Maxwell_ceiling": str(constitutive),
            "future_bounds_on_responding_solution_verified": False}


def audit(restoration, induction, parent, finite):
    """Read only the saved conditional inputs and test the extended interval."""
    short = restoration["results"]["weights"]["short_interval"]
    old = parent["results"]["antipodal"]
    screened = finite["results"]["screened"]
    mu = Q(induction["mu0"])
    require(mu == Q(screened["mu0"]) and Q(screened["q_squared_over_Z"]) == Q(1, 16)
            and old["phase_on_both_deficits"] == "pi" and old["net_electric_charge"] == 0
            and short["linked_for_abs_s_at_most_mu0_over"] == 30
            and short["duration"] == old["round_transport_interval_in_periods"] == "1/2000",
            "same disturbed charge preparation")
    limits = budgets()
    time = Q(limits["duration"])
    return {
        "scope": "conditional full spatial Maxwell-Dirac transport with a prescribed metric and real mass",
        "assumptions": ["temporal gauge, zero shift, positive lapse, common spatial frame",
                        "same four half-density legs with opposite-side deficits",
                        "physical initial Maxwell constraints, analytic band bounds on coefficients",
                        "the field is evolved, the geometry and real scalar response are inputs"],
        "limits": limits, "duration_factor_vs_saved_interval": int(time/Q(short["duration"])),
        "margin": margin(mu, time, Q(limits["spinor_error_ceiling"])),
        "launch": launch_check(Q(1, 200000), Q(limits["Dirac_disturbance"]),
                               Q(limits["Maxwell_disturbance_with_one_derivative"]),
                               Q(limits["initial_displacement_and_magnetic"])),
        "angular_cutoff_used": False, "physical_gamma_selected": False,
        "full_period_established": False, "parent_solved": False, "physical_prediction": False,
        "empirical_reference": None, "relative_error": None,
    }
