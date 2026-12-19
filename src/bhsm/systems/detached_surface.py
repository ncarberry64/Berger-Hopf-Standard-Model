"""Free separation, supported contact and sheet-mode tests for a detached knot."""
from math import exp, isfinite, pi, sqrt, tanh

from .gap_metric import fmt, require
from .graphene_registry import AB, SP, period_nm, star


def separation_test(height, k, second, fundamental):
    """Energy, opening force and trace of the translation Hessian.

    Each mode describes a *fixed* source in a homogeneous empty gap.
    Inputs are tuples (amplitude at height zero, dimensionless wave number ratio).
    """
    require(isfinite(height) and height > 0 and isfinite(k) and k > 0, "positive gap and k")
    energy = force = normal = 0.
    for amplitude, ratio in (fundamental, second):
        require(isfinite(amplitude) and isfinite(ratio) and ratio > 0, "invalid harmonic")
        wavenumber = k*ratio
        u = amplitude*exp(-wavenumber*height)
        energy += u
        force += wavenumber*u
        normal += wavenumber**2*u
    return energy, force, normal, -normal


def pressure_mode(stack, order, angle):
    """Isolate the fundamental from archived differences without recomputing any map."""
    require(order in (3, 4) and angle in (1, 2.8), "unsupported profile")
    model = stack["models"][str(order)]
    sweep = model["transmitting_"+str(angle).replace(".", "p")+"deg"]
    bond = sweep["bond_minus_aligned"]
    ratios = sweep["saddle_over_bond_changes"]
    delta_cap = float(bond["C_F_per_m2"])
    delta_pressure = float(bond["pressure_Pa"])
    # For family 3, AB leaves the extra wave unchanged. For 4, SP does.
    offset = AB if order == 3 else SP
    require(abs(star(offset, order)-3) < 1.e-12 and star(offset, 1) < 0, "harmonic selection")
    if order == 4:
        delta_cap *= float(ratios["charge_C_per_m2"])
        delta_pressure *= float(ratios["pressure_Pa"])
    k = 4*pi/(sqrt(3)*period_nm(angle))
    H = float(model["fixed_H_nm"])
    V = float(stack["inputs"]["voltage_V"])
    delta_energy = -.5*V**2*delta_cap
    slope = 1.e-9*delta_pressure/delta_energy
    check = 2/H+k/tanh(k*H)
    require(abs(slope-check) < 2.e-7, "saved constant voltage response")
    return {
        "selected_offset": "bond" if order == 3 else "saddle",
        "nominal_angle_deg": str(angle), "H_nm": fmt(H),
        "fixed_detached_mode_inverse_nm": fmt(k),
        "archived_voltage_model_inverse_nm": fmt(slope),
        "voltage_model_formula_inverse_nm": fmt(check),
        "ratio_to_frozen_mode": fmt(slope/k),
        "fractional_miss_using_voltage_model_reference": fmt(abs(k-slope)/slope),
        "additional_negative_log_slope_inverse_nm": fmt(slope-k),
        "status": "model-to-model comparison only, forces conjugate to different controls unless identified",
    }


def support_floor(moment_over_q, weighted_radius):
    """Required integrated kinetic budget from a measured or imposed axial moment."""
    require(isfinite(moment_over_q) and isfinite(weighted_radius) and weighted_radius > 0,
            "finite moment and positive integral of rho r_perp²/D")
    return moment_over_q**2/weighted_radius


def audit(gap):
    stack = gap["results"]["stack"]
    # k=1, constant coefficients such that the normal force vanishes at h=1.
    energy, force, normal, lateral = separation_test(
        1., 1., (.5*exp(2.), 2.), (-exp(1.), 1.))
    require(abs(force) < 1.e-14 and normal > 0 and lateral < 0, "translation saddle")
    return {
        "status": "conditional detached layer tests, no detached solution asserted",
        "assumptions": [
            "source-free homogeneous static interval, fixed separated sources",
            "common translation of a rigid knot, no self-energy or boundary change",
            "archived constant-voltage pressure is a comparison, not observed pressure",
        ],
        "normal_equilibrium_control": {
            "inputs": "k=h=1, modal values -1 and 1/2, second harmonic",
            "energy": fmt(energy), "normal_force": "0", "normal_curvature": fmt(normal),
            "lateral_trace": fmt(lateral), "free_minimum": False,
        },
        "frozen_to_responding_comparison": {
            str(order): [pressure_mode(stack, order, t) for t in (1, 2.8)]
            for order in (3, 4)},
        "gap_energy_bound": "integral rho*(E-qPhi-m) >= (mu_z/q)^2 / integral rho*r_perp^2/D",
        "compact_upper_rim_residual_over_sqrt_P0_in_R1_D1": "8",
        "empirical_detachment_height": None, "measured_force": None, "relative_error": None,
        "support_selected": False, "physical_prediction": False,
    }
