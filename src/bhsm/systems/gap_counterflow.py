"""Closed-form stripe comparison with momentum, charge and stress from one source."""
from math import cos, exp, isfinite, pi, sin

from .gap_metric import fmt, require


def stripe(k, height, phase, lower, upper, *, Z, kappa, q, spin):
    """Pair interaction per projected area. Signed charges are fixed, not biased.

    The source carries the same signed spin per charge on both layers.
    The vector constraint correction excludes scalar gravity and support work.
    """
    require(k > 0 and height > 0 and Z > 0 and kappa >= 0 and q != 0 and spin in (-1, 1)
            and all(map(isfinite, (k, height, phase, lower, upper, Z, kappa, q))),
            "nondegenerate stripe, spin and normalization")
    scale = lower*upper*exp(-k*height)/(4*Z)
    pressure, shear = scale*cos(phase), scale*sin(phase)
    lam = kappa*spin/(2*q)
    top = lam*Z*shear
    vector = kappa*Z*k*k/(8*q*q)
    return {
        "electric_cross_energy": pressure/k,
        "electric_opening_pressure": pressure,
        "electric_pattern_shear": shear,
        "vector_energy_fraction": vector,
        "vector_opening_pressure": vector*pressure,
        "vector_pattern_shear": vector*shear,
        "advected_top_y": top,
        "advected_bottom_y": -top,
        "mean_shift_ZBx_inside": top,
        "mean_advected_ZBx_inside": -top,
        "mean_combined_ZBx_inside": 0.,
        "shift_interaction_integral_Mz": lam*Z*(1+k*height)*pressure/k,
    }


def audit():
    # Controlled dimensionless inputs. No conversion of a measured atomic
    # shift to the translation of a charge pattern is supplied by the model.
    kwargs = dict(k=1., height=.7, lower=1., upper=.6, Z=1., kappa=.02, q=-1., spin=1)
    def pack(phase):
        row = stripe(phase=phase, **kwargs)
        return {k: fmt(x) for k, x in row.items()}
    return {
        "status": "analytic fixed-charge comparison, leading shift, not the fixed-voltage stack",
        "inputs": {k: fmt(x) for k, x in kwargs.items()},
        "assumptions": [
            "common Pauli axis normal to two plane sheets, signed charge waves in x",
            "zero normal-observer spatial current for the advection comparison",
            "coordinate-pinned alternative omits advection",
            "projected area averages with no added uniform magnetic field",
            "vector pressure at fixed canonical momentum profiles, full support unknown",
        ],
        "aligned": pack(0.), "phase_pi_over_3": pack(pi/3),
        "empirical_reference": None, "relative_error": None,
        "physical_periodic_state_selected": False, "normal_transport_current": 0,
    }
