"""Killing charges and a compensated electric contact on a moving S3.

The one-pair obstruction is specific to exact screening at the lowest spatial
level. See docs/parent_recoil.md for the rank argument and its hypotheses.
"""
from cmath import exp
from fractions import Fraction as Q
from math import sqrt

from .finite_state import pair
from .finite_transport import LAMBDA, LINEAR, PAIR, _upper_series
from .gap_metric import fmt, require


def quartet(a, b, d, angle=0):
    """Return (occupation change, spin sign, coefficients) for four orthogonal legs.

    A nonzero angle is a displacement of *initial data* or a free comparison.
    The loaded solution then has components outside this basis.
    """
    add, remove = pair(a, b, d)
    phase = exp(1j*angle)
    moved = tuple(z if j % 2 == 0 else phase*z for j, z in enumerate(remove))
    return (1, 1, add), (-1, -1, moved), (1, -1, add), (-1, 1, remove)


def charges(states):
    """K_phi and K_0 spin-lift charges of axial modes in zero spatial potential."""
    phi = longitudinal = 0
    for weight, h, leg in states:
        plus, minus = [sum(abs(x)**2 for x in leg[k::2]) for k in (0, 1)]
        phi += weight*h*(plus+minus)/2
        longitudinal += weight*h*(plus-minus)/2
    return phi, longitudinal


def doubled_bound(duration, angle, ratio):
    """Four-leg extension of the finite transport majorant, evaluated from above."""
    require(0 < angle <= 1 and duration > 0 and ratio > 0, "slip controls")
    cap = ratio*angle
    # Only one deficit is slipped. Both pairs contribute source errors.
    gain = (LINEAR+PAIR*cap)*LAMBDA*(8*LINEAR+4*PAIR*cap)
    a = Q(21, 10)*LAMBDA*angle/3
    b = LINEAR*LAMBDA*angle/3+gain/3
    c = gain/2
    bound = (a*duration*_upper_series(b*duration/2, 1, 0)
             *_upper_series((c+b*b/4)*duration**2, 2, 1))
    require(bound < cap, "uncontrolled four-leg error")
    return a, b, c, bound


def audit(finite, flow, knot):
    data = finite["results"]
    saved = data["screened"]
    mu = Q(saved["mu0"])
    slip = data["transport"]["phase_offset"]
    require(mu == Q(flow["results"]["winding"]["controls"]["mu"])
            and 0 < mu < Q(1, 2000) and saved["axial_angular_momentum"] == 1
            and saved["integrated_pressure_trace_times_R_over_mu0_between"] == ["0.98", "1"]
            and saved["relative_winding"] == -1 and saved["all_cycles_on_prescribed_surface"]
            and data["transport"]["local_continuity_exact"]
            and Q(knot["results"]["electric_contact"]["q_squared_over_Z"]) == Q(1, 16),
            "moving contact inputs")
    angle = Q(slip["contrast_ceiling"])
    cycles, ratio = 8, Q(3, 50)
    cap = ratio*angle
    require(angle == Q(1, 10000) and LAMBDA == Q(1, 300), "offset normalization")
    a, b, c, estimate = doubled_bound(cycles, angle, ratio)
    signal = Q(99, 100)-12*ratio
    trace_change = angle**2/(7200*mu)+8*cap*(Q(cycles, 4)+Q(9, 8))
    require(signal > 0 and mu/25 > Q(3, 2)*cap and trace_change < Q(1, 6000),
            "degree, electric and pressure margins")
    d = -float(mu)/(2*sqrt(1.5**2+float(mu)**2))
    require(fmt(d) == saved["d"], "same sign probabilities")
    return {
        "status": "conditional recoil test on a prescribed round surface",
        "assumptions": ["uniform positive mass, smooth positive radius, compact spatial section",
                        "one Dirac charge, normalized orthogonal additions and deficits",
                        "zero initial spatial potential, Gauss data, zero free transverse data"],
        "single": {
            "saved_total_J_phi": 1, "saved_total_J_zero": saved["d"],
            "required_environment_J_phi": -1, "required_environment_J_zero": fmt(-d),
            "all_six_charges_vanish": False,
            "one_fully_screened_recoil_free_lowest_pair_has_global_relative_degree": False,
            "absolute_transverse_observation_determinant_at_launch": str(12*mu**2),
        },
        "double": {
            "occupied": 2, "subtracted": 2, "mutually_orthogonal": True,
            "all_six_charges_vanish": True, "pointwise_momentum_vanishes": True,
            "signed_four_current_vanishes": True, "R_trace_over_mu0_between": ["1.96", "2"],
            "pressure_balanced": False, "winding_per_occupied_leg": -1,
        },
        "slip": {
            "cycles": cycles, "offset_ceiling": str(angle),
            "leg_error_over_offset_below": str(ratio),
            "comparison_coefficients_at_ceiling": [str(x) for x in (a, b, c)],
            "comparison_error_at_ceiling_for_display": fmt(float(estimate)),
            "max_abs_signed_density_over_offset_above": str(signal),
            "all_six_total_charges_vanish": True, "pointwise_momentum_cancellation_proved": False,
            "net_signed_electric_charge": 0, "electric_field_nonzero": True,
            "winding_per_occupied_leg": -1,
            "absolute_R_trace_change_over_mu0_below": "1/6000",
            "R_trace_over_mu0_between": ["1.959", "2.001"],
        },
        "reference_population_derived": False, "physical_prediction": False,
        "empirical_reference": None, "relative_error": None,
    }
