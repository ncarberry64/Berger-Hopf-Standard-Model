"""Must a compensating electromagnetic field move with the detached excitation?"""
from math import exp, isfinite, pi, sqrt

from .gap_metric import fmt, require
from .graphene_registry import period_nm
from .knot_spacing import overlap

AXIS = (0., 0., 1.)


def frozen(d):
    """Axial translation in units of L. q A = 2 alpha_d - alpha_0/2."""
    require(isfinite(d) and d >= 0, "nonnegative detachment")
    x = (d/2)**2
    k = overlap((0., 0., d), AXIS, AXIS)
    loss = x*(3+3*x+x*x)/(1+x)**3
    return {
        "d_over_L": fmt(d), "magnetic_overlap": fmt(k),
        "frozen_relative_field_error": fmt(sqrt(2*loss)/3),
        "frozen_field_energy_in_units_pi_squared_Z_over_Lq2": fmt(17-8*k),
        "frozen_qA_helicity_over_4pi2": fmt(17/4-2/(1+x)**2),
        "required_return_field_change_over_target_norm": fmt(sqrt(2*loss)/3),
    }


def attenuation(k, motion):
    """Frozen planar reflection with round-trip propagation across an empty gap."""
    require(isfinite(k) and k > 0 and isfinite(motion) and motion >= 0, "separation test")
    propagation = exp(-2*k*motion)
    return {
        "k_inverse_nm": fmt(k), "height_change_nm": fmt(motion),
        "frozen_return_over_original": fmt(propagation),
        "relative_miss_of_total_field_after_initial_matching": fmt((1-propagation)/3),
        "return_coefficient_multiplier_needed": fmt(1/propagation),
    }


def scales(a, b):
    """Minimizer of aL+b/L, for a pure two-term dilation comparison."""
    require(a > 0 and b > 0 and isfinite(a+b), "positive scale coefficients")
    return sqrt(b/a), 2*sqrt(a*b)


def audit(materials, gap):
    reg = materials["results"]["graphene_registry"]
    # The measured contrast is a sensitivity scale, not a measured electron excursion.
    step_pm = reg["contrasts"]["Fig4"]["AA_minus_AB_pm"]
    step = float(step_pm)*1.e-3
    screens = {}
    for angle in (1., 2.8):
        k = 4*pi/(sqrt(3)*period_nm(angle))
        screens[str(angle)] = [attenuation(k*j, step) for j in (1, 2)]
    source = gap["results"]["metric"]["electric_energy_bound_muB_per_eV"]
    return {
        "status": "necessary rigid-profile return, no selection law assumed",
        "assumptions": [
            "test split of the saved positive-hand profile into target curvature and remainder",
            "oriented rest spinor preserved up to translation and electromagnetic gauge",
            "planar reflection test is linear, diagonal in k and fixed in material coordinates",
            "1 and 2.8 degrees set geometric wavelengths, charge maps were not measured",
        ],
        "frozen_background": [frozen(d) for d in (0., .5, 1., 2., 4.)],
        "required_field_return_over_geometric_component": "-1/4",
        "conditional_additive_stiffness_over_vacuum": "1/3",
        "ordinary_metric_scale_muB_per_eV_saved": source,
        "height_scale_pm": step_pm, "height_scale_source_doi": reg["source"],
        "assumed_height_change_is_measured_particle_motion": False,
        "sheet_round_trip_test": screens,
        "two_term_test": {
            "inputs": "a=1,b=1 and a=2,b=1/2, synthetic units",
            "initial_length_energy": [fmt(x) for x in scales(1., 1.)],
            "changed_length_energy": [fmt(x) for x in scales(2., .5)],
        },
        "reference_response": None, "relative_error_to_measured_response": None,
        "universal_electron_selected": False,
    }
