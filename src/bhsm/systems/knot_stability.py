"""Fixed-density, degree-preserving variations of a Pauli spinor including its self field."""
from math import isfinite, pi, sqrt

from .gap_metric import fmt, require


def lift_cost(c):
    """R² times the oriented gradient cost for the previous compact lift at width c R."""
    require(isfinite(c) and c > 0, "positive core ratio")
    return 12*c/(1+c)**3


def trace_test(k, gain):
    """Upper bound on m R² times the sum of four constrained orientation curvatures.

    k is a lower bound on the dimensionless weighted gradient norm squared.
    The fractional bound improves as k grows. Use the output only in this regime.
    """
    require(isfinite(k) and k > 0 and isfinite(gain) and gain >= 0, "orientation test data")
    c = sqrt(k/(2*pi*pi))
    n = 1/sqrt(8*pi*pi)
    threshold = k/(4*(c+n)*(c+n/2))
    fraction = gain/threshold
    return {"gain": fmt(gain), "gain_exclusion_strictly_below": fmt(threshold),
            "maximum_fraction_of_required_curvature": fmt(fraction),
            "strict_descent_at_any_critical_point": fraction < 1,
            "additional_trace_required_in_m_R2_units_at_least": fmt(k*max(0., 1-fraction))}


def audit(prior):
    """Revisit the compact lift using a smooth exterior and mass-scaled widths."""
    p = prior["results"]
    require(p["saved_lift"]["fixed_seed"]["W_at_infinity"] == "-I"
            and p["saved_lift"]["fixed_seed"]["qA_over_compact_connection"] == "3/2",
            "unexpected seed")
    # This family is a smooth compactified orientation at every radius. Its density
    # is the archived flat density, not the compact trial with a spin collar.
    profiles = []
    for c in (.25, .5, 1., 2.):
        k = lift_cost(c)
        floor = 2*k/3
        require(floor > .59, "orientation lower bound")
        profiles.append({"core_over_R": fmt(c), "representative_cost": fmt(k),
                         "any_phase_cost_floor": fmt(floor),
                         "gain_exclusion_strictly_below": trace_test(floor, 0)[
                             "gain_exclusion_strictly_below"]})
    scales = p["inverse"]["causal_one_leg"]
    controls = {}
    for label in ("structural_unit_charge_Z16", "ordinary_low_energy_scale"):
        a = float(scales[label]["q_squared_over_Z"])
        # K >= 16/27 for every c in [1/4,2], including between tabulated points.
        controls[label] = {"q_squared_over_Z": fmt(a),
                           "formal_mR_one": trace_test(16/27, a),
                           "slow_mR_ten": trace_test(16/27, a/10)}
    return {
        "status": "constrained second variation in the leading Pauli functional",
        "assumptions": ["one normalized occupied leg, no external vector potential",
                        "environmental terms fixed by density or held independent of orientation",
                        "free compactly supported spinor variations at fixed normalization and degree",
                        "static Maxwell response in Coulomb gauge, no imposed angular constraint"],
        "core_interval": ["1/4", "2"], "profiles": profiles, "controls": controls,
        "density_only_can_stabilize_nonconstant_spinor_without_magnetism": False,
        "momentum_or_J_fixed": False, "physical_prediction": False,
        "empirical_reference": None, "relative_error": None,
        "dynamical_instability_inferred": False, "relativistic_stability": None,
    }
