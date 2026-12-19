"""Relative winding of two rest components on the existing round spinor frame."""
from fractions import Fraction as Q
from math import pi

from .gap_metric import fmt, require


def degrees(through, redirected):
    """Relative degree of the upper column (through I - redirected W) in the lower frame."""
    require(abs(through)+abs(redirected) > 0, "vanishing upper component everywhere")
    if abs(through) == abs(redirected):
        return None
    return 0 if abs(through) > abs(redirected) else -1


def jet(A, b, k=Q(3, 2)):
    """One transverse crossing. Time is proper time divided by the spatial radius."""
    require(2*A*A+b*b == 1 and A > 0 and b != 0 and k == Q(3, 2), "normalized simple crossing")
    det = k*b*A**3
    current = 2*A*b
    density_rate = -4*k*A*b
    require(density_rate+3*current == 0, "charge continuity on the round slice")
    return {
        "upper_amplitude": str(A), "lower_imaginary_amplitude": str(b),
        "center_density_times_volume": str(b*b),
        "charge_cosine_over_q_per_volume": str(-2*A*A),
        "radial_current_sine_over_q_per_volume": str(current),
        "charge_rate_cosine_over_q_per_volume": str(density_rate),
        "upper_jacobian_at_event": str(det), "crossing_is_transverse": bool(det),
        "relative_winding_before": 0 if det < 0 else -1,
        "relative_winding_at_event": None, "relative_winding_after": -1 if det < 0 else 0,
        "northern_charge_over_q": fmt(-8*float(A*A)/(3*pi)),
    }


def audit(flow, bubble, families):
    study = flow["results"]["obstacle"]
    old = bubble["results"]["transport"]
    require(not study["normal_throughput_determines_handedness"]
            and not old["maxwell_projection"]["invariant_subspace_of_loaded_Dirac"]
            and families["order"] == ["tau", "mu", "e"], "formation premises")
    control = study["inclusion_by_inner_coefficient"]["1/4"]
    require(control["through"] == "1/3" and control["diverted"] == "2/3", "saved obstacle")
    A = Q(2, 3)
    return {
        "status": "conditional local passage in a relative spin direction",
        "assumptions": ["two opposite lowest spatial modes in the same round frame",
                        "one normalized charge and a uniform orthogonal reference deficit",
                        "smooth local Dirac evolution and nonzero lower component",
                        "real radial mass, regular electromagnetic potential vanishing spatially at the node",
                        "normal rest frame, no additional derivative at the node in the real crossing direction"],
        "formation": jet(A, -Q(1, 3)), "reverse": jet(A, Q(1, 3)),
        "same_first_jet_for_mass_slots": families["order"],
        "obstacle_fluxes_used_as_amplitudes": False, "preparation_derived": False,
        "upper_degree_is_full_dirac_charge": False, "persistent_link_proved": False,
        "empirical_reference": None, "relative_error": None, "physical_prediction": False,
    }
