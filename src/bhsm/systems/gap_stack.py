"""Laplace transmission through two corrugated gaps to second order in height.

Geometry in nm, capacitor response per projected area in SI. All comparisons
are reversible controls. The gate, loading and polarization are imposed.
"""
from dataclasses import dataclass
from math import cos, sin, pi, sqrt, sinh, tanh, isfinite, inf

from .gap_metric import EPSILON_0, J_PER_EV, fmt, require, sheet_moment
from .graphene_registry import A_NM, AB, SP, period_nm, star

ZERO = (0., 0.)
TEST_V = .1
NM = 1.e-9


@dataclass(frozen=True)
class Pattern:
    """Two harmonics from the earlier illustrative interpolation, in nm."""
    H: float
    first: float
    second: float
    order: int

    def __post_init__(self):
        require(self.order in (3, 4) and isfinite(self.H) and
                self.H > 6*(abs(self.first)+abs(self.second)), "separated two-shell surfaces")

    @classmethod
    def saved(cls, model, order):
        h, c1, c2 = [float(x)/1000 for x in model["mean_and_two_amplitudes_pm"]]
        return cls(2*h, c1, c2, order)


def kernel(k, H, g):
    """Return mode kernels and their H, log(k) derivatives at fixed screening g."""
    require(isfinite(k) and k > 0 and H > 0 and isfinite(H) and g >= 0,
            "positive mode and height, passive screening")
    t = k*H/2
    require(1.e-6 < t < 350, "use analytic limits for extreme mode scales")
    a, b = k/tanh(t), k/sinh(t)
    w = b*b/(2*a+g)
    a_H = -b*b/2
    w_H = w*(w-a)
    a_log = a+H*a_H
    w_log = 0. if g == inf else w*(1+H*(w-a)+g/(2*a+g))
    return (a, w), (a_H, w_H), (a_log, w_log)


def ray_derivative(offset, order, fraction):
    """d/dt of a reciprocal star on the straight offset t*offset."""
    u, v = offset
    if order == 3:
        u, v = u-v, u+2*v
    elif order == 4:
        u, v = 2*u, 2*v
    else:
        require(order == 1, "invalid star")
    return -sum(2*pi*x*sin(2*pi*x*fraction) for x in (u, v, u+v))


def response(pattern, angle, offset=ZERO, fraction=1., g=0., voltage=TEST_V):
    """Response to slide fraction t, fixed H, fixed material and applied bias.

    'charge_per_t' times dt/d(time) is a change in electrode charge per area,
    including lead supply. No lead-free dc transport law is assumed.
    """
    require(0 < angle <= 5 and isfinite(voltage) and isfinite(fraction), "small twist and finite drive")
    H = pattern.H
    k0 = 4*pi/(sqrt(3)*period_nm(angle))
    length = A_NM*sqrt(offset[0]**2+offset[0]*offset[1]+offset[1]**2)
    delta = tuple(fraction*x for x in offset)
    r = r_H = r_log = r_t = 0.
    for c, order in [(pattern.first, 1), (pattern.second, pattern.order)]:
        pair, deriv, sweep = kernel(k0*sqrt(order), H, g)
        mismatch = star(delta, order)-3
        def term(vals):
            return c*c*(3*vals[0]+mismatch*vals[1])
        r += term(pair)
        r_H += term(deriv)
        r_log += term(sweep)
        r_t += c*c*pair[1]*ray_derivative(offset, order, fraction)
    scale = EPSILON_0/NM/H**2
    C = scale*(H+r)
    C_H = scale*(-1+r_H-2*r/H)/NM
    C_t = scale*r_t
    C_log = scale*r_log
    require(C_log >= -1.e-16, "transverse energy sign")
    # d(C V²/2)/d ln(k) = 2 U_parallel, with the potential stationary.
    transverse = voltage**2*max(C_log, 0.)/4
    moment = sheet_moment(transverse*1.e-18/J_PER_EV)
    return {
        "C_F_per_m2": C,
        "charge_C_per_m2": voltage*C,
        "charge_per_t_C_per_m2": voltage*C_t,
        "pressure_Pa": voltage**2*C_H/2,
        "slide_traction_Pa": voltage**2*C_t/(2*length*NM) if length else 0.,
        "transverse_J_per_m2": transverse,
        "twist_torque_J_per_m2_per_radian": transverse/tan_half(angle),
        "signed_metric_muB_per_nm2": moment,
    }


def tan_half(angle):
    return sin(pi*angle/360)/cos(pi*angle/360)


def outcomes(pattern, angle, g=0.):
    """Relative to aligned outer sheets, with no refit at either displacement."""
    ref = response(pattern, angle, g=g)
    bond, saddle = (response(pattern, angle, d, g=g) for d in (AB, SP))
    middle = response(pattern, angle, AB, .5, g=g)
    def pack(row):
        return {k: fmt(x) for k, x in row.items()}
    delta = {k: bond[k]-v for k, v in ref.items() if k not in
             ("charge_per_t_C_per_m2", "slide_traction_Pa")}
    if g == inf:
        require(all(x == 0 for x in delta.values()), "screened offset contrast")
        ratios = None
    else:
        require(delta["pressure_Pa"] > 0 > delta["charge_C_per_m2"] and
                delta["transverse_J_per_m2"] > 0, "slide response signs")
        ratios = {key: fmt((saddle[key]-ref[key])/delta[key]) for key in
                  ("charge_C_per_m2", "pressure_Pa", "signed_metric_muB_per_nm2")}
    return {
        "aligned": pack(ref), "bond_minus_aligned": pack(delta),
        "midway_to_bond": pack(middle),
        "saddle_over_bond_changes": ratios,
    }


def audit(registry):
    cases = {}
    for order in (3, 4):
        model = registry["offset_test"]["two_shell_models"][str(order)]
        pattern = Pattern.saved(model, order)
        cases[str(order)] = {
            "fixed_H_nm": fmt(pattern.H),
            "old_local_product_ratio": model["SP_over_AB_moment_change_for_bilinear_response"],
            "transmitting_1deg": outcomes(pattern, 1.),
            "transmitting_2p8deg": outcomes(pattern, 2.8),
            "finite_screening_gH_2": outcomes(pattern, 1., 2/pattern.H),
            "perfect_screen_1deg": outcomes(pattern, 1., inf),
        }
    return {
        "status": "second order in imposed heights, first order in the metric response",
        "inputs": {"voltage_V": fmt(TEST_V), "angles_deg": ["1", "2.8"],
                   "bond_slide_nm": fmt(A_NM/sqrt(3)), "saddle_slide_nm": fmt(A_NM/2)},
        "assumptions": [
            "two saved illustrative shapes, same amplitudes at both angles",
            "flat floating middle sheet, transparent, passive finite or ideal screening",
            "fixed voltage, equal mean gaps, shear at fixed fractional registry, vacuum permittivity",
            "ordinary SI scale and signed electron polarization +1, suppressed direct current",
            "densities per projected area, torsion at fixed shape and fixed physical screening",
        ],
        "models": cases,
        "measured_joint_response": None, "relative_error": None,
        "DC_current_derived": False, "spacetime_compression_measured": False,
    }
