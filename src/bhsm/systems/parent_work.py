"""Normal momentum storage and reciprocal angular response of the moving contact."""
from fractions import Fraction as Q
from math import cos, exp, pi, sin, tan

import mpmath as mp

from .finite_balance import ZETA, factors, integral
from .gap_metric import fmt, require


def trial_work(y):
    """Return the two b=cos²(x) weighted radial pressures per original trace.

    The angular probe is a(x)=R cos(x) exp(y cos²(x)), with radial B unchanged.
    The total solution uses zero radial momentum rate. The second pressure is
    the part already present in the projected matter Hamiltonian.
    """
    def load(x):
        c = cos(x)
        return tan(x)*exp(-y*c*c)*(1+2*y*c*c)

    def total(x):
        _, beta, F, _, _ = factors(x)
        return (pi/4)*F*beta*load(x)

    def matter(x):
        P = factors(x)[0]
        # F_b - <b> F = sin(x) cos³(x)/pi for b=cos²(x).
        return P*sin(x)*load(x)/(4*ZETA)

    return integral(total), integral(matter)


def response_kernel(x):
    """Mixed probe density after eliminating both radial cumulative integrals."""
    P, _, F, _, _ = factors(x)
    return P*sin(x)*(pi*F-sin(x)*cos(x))/(4*ZETA)


def work_floor():
    """Directed lower sum for W, with the last positive cell discarded."""
    iv = type(mp.iv)()
    iv.dps = 28
    n = 4096
    dx = iv.pi/(2*n)
    zeta = 512*(43264-3675*iv.pi**2)/(11025*iv.pi**5)
    total = iv.mpf(0)
    for j in range(1, n-1):
        x, r = j*dx, (j+1)*dx
        F = (2*r+iv.sin(2*r))/iv.pi
        total += x*iv.sin(x)*(1-F*F)**2
    require(total*dx*15/(2*iv.pi*zeta) > iv.mpf(".1352"), "radial work lower sum")
    return Q(".1352")


def audit(finite, recoil, material, excited):
    saved = finite["results"]["return"]
    work = Q(saved["radial_work_per_trace"])
    require(work > work_floor(), "radial work versus directed lower sum")
    require(Q(".135") < work < Q(".136") and not saved["return_from_material_action_derived"]
            and not material["material_channel_sufficient"], "mean work inputs")
    slip = recoil["slip"]
    require(slip["all_six_total_charges_vanish"] and slip["electric_field_nonzero"]
            and slip["R_trace_over_mu0_between"] == ["1.959", "2.001"], "paired pressure")
    mu = Q(finite["results"]["screened"]["mu0"])
    # For zero additional total energy and radial momentum flux at the pole,
    # a nonconstant breathing cycle would require this much virial drift.
    floor = Q(".135")*Q(slip["R_trace_over_mu0_between"][0])*slip["cycles"]*mu
    require(floor > Q(".00094"), "eight period drift")
    positive_trace = Q(excited["R_times_displaced_pressure_trace_above"])
    new_floor = Q(".135")*positive_trace*excited["displaced_cycles"]
    require(new_floor > Q("4.319") and positive_trace > 7, "excited state work")
    D = integral(response_kernel)
    held = trial_work(0)
    require(.0671 < D < .0672 and held[0] > held[1], "mixed work")
    return {
        "status": "conditional work constraints on the projected charged state",
        "assumptions": ["round zero-shift caps, uniform lapse, same normalized profile",
                        "no net radial energy flux through the closed parent",
                        "stored energy test fixes integrated energy to the intrinsic value",
                        "reciprocity test freezes the canonical state and tests an open metric family"],
        "radial_weight": "cos(x)^2", "angular_weight": "cos(x)^2",
        "weight_integrals_per_trace_total_and_projected": list(map(fmt, held)),
        "necessary_mixed_angular_work_per_trace": fmt(D),
        "equal_cross_derivatives_with_no_angular_response": False,
        "no_extra_energy_eight_cycle_drop_above": "0.00094",
        "excited_no_extra_energy_four_cycle_drop_above": "4.319",
        "excited_R_times_radial_work_for_no_storage_above": "1.079",
        "no_extra_energy_drift_estimate_lower": fmt(float(floor)),
        "same_momentum_at_both_ends_possible_under_drift_hypotheses": False,
        "zero_breathing_excluded_from_drift_argument": True,
        "nonlocal_dynamic_reaction_excluded": False, "parent_action_derived": False,
        "empirical_reference": None, "relative_error": None, "physical_prediction": False,
    }
