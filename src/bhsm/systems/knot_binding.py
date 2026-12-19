"""Necessary conditions for a stationary localized state of the shared neutral field."""
from math import e, isfinite, pi, sqrt

from .gap_metric import fmt, require


def binding(g, strength, quartic):
    """One normalized Dirac leg. The constants use no measured lepton mass or radius."""
    require(all(isfinite(x) and x > 0 for x in (g, strength, quartic)),
            "positive scalar coupling, electromagnetic strength and quartic")
    # Newton kernel sup <= ||grad psi|| / (4 pi). All field bounds use this same density.
    b = (2*strength+g*g)/(4*pi)
    require(b < 1, "uncontrolled first derivative bound")
    p_max = 2/(1-b)
    r = strength*p_max/(4*pi)
    zeta = g*g*p_max/(4*pi)
    require(2*r < 1 and zeta < 1, "strong fields outside the sufficient estimates")
    screen = (1-zeta)*(2-zeta)
    kinetic = (1-r)*(1-b)**2
    scalar = 2*g**3/(pi*e*sqrt(screen))
    return {
        "yukawa_over_sqrt_two": fmt(g),
        "g_squared": fmt(g*g),
        "maximum_gradient_over_tree_mass": fmt(p_max),
        "maximum_electric_energy_over_tree_mass": fmt(r),
        "maximum_relative_radial_departure": fmt(zeta),
        "residual_Coulomb_fraction_must_be_below": fmt(g*g/strength),
        "sufficient_quartic_strictly_above": fmt((scalar/kinetic)**2),
        "minimum_attraction_in_gradient_energy_units": fmt(max(0., kinetic-scalar/sqrt(quartic))),
        "excludes_nonnegative_electric_energy_at_control": kinetic > scalar/sqrt(quartic),
    }


def audit(electron, op, prior, state):
    """The first comparison is structural. The second reuses the archived ordinary scale."""
    slots = electron["results"]["families"]["slots"]
    neutral = state["results"]["shared_background"]["assumptions"]
    require(any("quartic=1/8" in row for row in neutral), "missing archived scalar control")
    strengths = prior["results"]["inverse"]["causal_one_leg"]
    require(float(electron["results"]["hopf"]["local_static"]["kinetic_control_Z"]) == 16
            and float(strengths["structural_unit_charge_Z16"]["q_squared_over_Z"]) == 1/16,
            "inconsistent structural control")
    gs = {}
    for slot, y in zip(slots, op["family"]["yukawa"], strict=True):
        require(abs(float(y)/float(slot["kernel_Y_12_significant_digits"])-1) < 5.e-12,
                "charged scalar weights changed")
        gs[slot["family"]] = float(y)/sqrt(2)
    require(list(gs) == ["tau", "mu", "e"] and gs["tau"] > gs["mu"] > gs["e"],
            "family order")
    samples = {}
    for name in ("structural_unit_charge_Z16", "ordinary_low_energy_scale"):
        strength = float(strengths[name]["q_squared_over_Z"])
        rows = {key: binding(g, strength, 1/8) for key, g in gs.items()}
        require(all(r["excludes_nonnegative_electric_energy_at_control"]
                    and float(r["residual_Coulomb_fraction_must_be_below"]) < .001
                    for r in rows.values()), "shared support test")
        samples[name] = {"q_squared_over_Z": fmt(strength), "families": rows}
    return {
        "scope": "static direct fields on one flat chart, real nonnegative neutral amplitude",
        "assumptions": ["one normalized H1 spinor with 0 <= E <= asymptotic mass",
                        "scalar tends to its positive vacuum, only this leg drives the radial equation",
                        "electric potential energy and charge-weighted vector potential bounded by a G*n",
                        "no support work, gauge and boundary fixed at infinity"],
        "quartic_control": "1/8", "controls": samples,
        "shape_or_sign_of_D_assumed": False, "physical_prediction": False,
        "empirical_reference": None, "relative_error": None, "physical_stability": None,
    }
