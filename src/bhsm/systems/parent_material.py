"""Test the mean return against the localized eta energy and odd Hopf energy.

This is a restricted material variation on the identity join. The inverse
comparison permits even arbitrary strengths, without changing the action.
See docs/parent_material.md for the geometric map and pole expansion.
"""
from fractions import Fraction as Q
from math import pi

from .gap_metric import fmt, require


def shape():
    """Folded inertia integral, material pressure moment and projected ruler."""
    weight = 22528/(4725*pi**2)
    moment = 3675*pi**2/(43264-3675*pi**2)-5
    zeta = 512*(43264-3675*pi**2)/(11025*pi**5)
    return weight, 2/3-weight, moment, zeta


def energies(radius, kappa):
    """Instantaneous energies and coefficients of the two radial profiles.

    Unit lapse and static identity material, unit target Hopf generator.
    Radius is the join radius, twice the round quotient radius.
    """
    require(radius > 0 and kappa > 0, "positive join controls")
    weight = shape()[0]
    X = 7/radius**2
    density = kappa*X/2+X**4/8
    inertia_density = kappa+X**3
    measure = (pi**4/2)*radius**7*weight
    eta, rot = measure*density, 1/(8*measure*inertia_density)
    direct = (eta*(X*inertia_density/(7*density)-1)
              + rot*(1-6*X**3/(7*inertia_density)))/weight
    response = 2*(eta-rot)/weight
    return eta, rot, direct, response


def pole_coefficients(t, zeta):
    """Terms at order seven after removing the leading multiple of tau."""
    require(t > 0 and zeta > 0, "nondegenerate material slope and projection")
    beta = 5*t**3/(6*zeta)
    radial = beta/7
    projected = beta/5
    return radial, projected, radial-projected


def audit(finite, flow, knot):
    """Read the prior radial work, then check the independent pressure profiles."""
    saved = finite["results"]["return"]
    positive = saved["electric_perturbation"]["R_trace_over_mu0_between"]
    source = flow["results"]["pole_pressure"]
    weight, tail, moment, zeta = shape()
    require(finite["results"]["screened"]["relative_winding"] == -1
            and 0 < Q(positive[0]) < Q(positive[1])
            and saved["combined_radial_order_per_depth"] == 7
            and not saved["return_from_material_action_derived"]
            and abs(float(saved["zeta"])-zeta) < 1.e-8
            and abs(float(saved["required_pole_coefficient_per_trace"])-4*moment/pi) < 1.e-9
            and abs(float(source["material_factor"])-moment) < 1.e-12
            and knot["results"]["electric_contact"]["common_electric_field_retained"],
            "same pressure target and material normalization")
    # Lower bound on 8 I_H H_eta for all positive kappa and join radii.
    ratio_floor = (Q(22528, 9450)**2)*Q("3.14159")**4*7**7
    require(ratio_floor > 455000000, "eta term dominates the absolute Hopf energy")
    work = float(saved["radial_work_per_trace"])
    a, b = work/weight, -moment/tail
    residual = (8*a/3+b)/pi
    radial, projected, required = pole_coefficients(4/pi, zeta)
    require(a > 0 and b < 0 and residual < -.085
            and required < 0 and abs(required+64/(21*pi**3*zeta)) < 1.e-14,
            "independent order-six and order-seven checks")
    return {
        "status": "conditional analytic exclusion of the two localized material terms alone",
        "assumptions": [
            "round join, identity material at rest, common clock and unit Hopf generator",
            "unit relative variation of the radial length on the join and quotient",
            "normalized carrier transported on material labels, no extra angular stress",
            "positive mean intrinsic pressure trace, no radial momentum rate",
        ],
        "inertia_shape_integral": fmt(weight), "complement_integral": fmt(tail),
        "eta_energy_over_odd_rotational_energy_above": 455000000,
        "frozen_parent_increment": 0,
        "inverse_coefficients_per_trace": {"direct": fmt(a), "response": fmt(b)},
        "order_six_trial_minus_required_per_trace": fmt(residual),
        "order_seven_per_trace_after_tau_removal": {
            "required_total_radial": fmt(radial), "projected_material": fmt(projected),
            "required_return": fmt(required), "available_return": "0",
        },
        "nondegenerate_smooth_material_required_seventh_coefficient": "-t^3/(21 zeta)",
        "mean_and_pole_match_imply_local_balance": False,
        "material_channel_sufficient": False, "full_parent_geometry_excluded": False,
        "empirical_reference": None, "relative_error": None, "physical_prediction": False,
    }
