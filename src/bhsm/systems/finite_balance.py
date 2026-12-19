"""A mean pressure reconstruction for the linked return, including electric slip.

All functions are per signed pair and summed over both caps in the folded
coordinate. No microscopic material law is selected by this inverse problem.
"""
from fractions import Fraction as Q
from math import cos, pi, sin, tan

from scipy.integrate import quad

from .gap_metric import require, fmt

END = pi/2
ZETA = 512*(43264-3675*pi*pi)/(11025*pi**5)


def factors(x):
    """Positive normalization and its material label, with a stable pole tail."""
    require(0 <= x <= END, "depth")
    c = cos(x)
    d = 2*(END-x)
    if d < .1:
        gap = d**3*(1/6-d*d*(1/120-d*d*(1/5040-d*d*(1/362880-d*d/39916800))))/pi
    else:
        gap = (d-sin(d))/pi
    f = 1-gap
    tau = 4*c*c/pi
    g = 15*(gap*(1+f))**2/8
    return tau*g, tau*g/(ZETA*c), f, tau, g*tan(x)/(ZETA*c)


def integral(fun, a=0, b=END):
    return quad(fun, a, b, epsabs=2.e-13, epsrel=1.e-12)[0]


def radial(x, moment):
    """Total pressure, projected material component, and required response per trace."""
    I = integral(lambda y: factors(y)[1]*tan(y), x)
    A = factors(x)[3]*(integral(lambda y: factors(y)[4], x)-moment)
    return I, A, I-A


def split(x, moment, energy, trace):
    """Per-depth pairs (energy, radial pressure) for a mean inverse solution."""
    P, beta = factors(x)[:2]
    I, A, reaction = radial(x, moment)
    return {"projected": (P*energy+(beta-P)*trace, A*trace),
            "reaction": (I*energy+(beta-P)*(energy-trace), reaction*trace),
            "total": ((beta+I)*energy, I*trace), "angular_trace": beta*trace}


def bounds(mu, angle, ratio, cycles):
    """Uniform changes relative to the perfectly screened return over the proved time."""
    require(0 < mu < Q(1, 2000) and 0 < angle <= Q(1, 10000)
            and 0 < ratio <= Q(2, 25) and cycles == 12, "transport comparison")
    scalar = 4*ratio*angle
    variation = Q(cycles, 4)*mu
    initial_gauss = angle*angle/7200
    energy = initial_gauss+variation*scalar
    trace = energy+Q(9, 8)*mu*scalar
    require(trace < mu/7000, "preserved positive pressure")
    return {"max_change_in_scalar_expectation": str(scalar),
            "max_change_in_R_energy_upper": fmt(float(energy)),
            "max_change_in_R_trace_over_mu0_upper": "1/7000",
            "R_trace_over_mu0_between": ["0.979", "1.001"],
            "max_return_drift_in_R_energy_upper": fmt(float(variation*scalar))}


def audit(prior, electron, state, transport):
    old = electron["results"]["electron"]
    ctrl = transport["phase_offset"]
    mu = Q(state["mu0"])
    require(state["integrated_pressure_trace_times_R_over_mu0_between"] == ["0.98", "1"]
            and ctrl["occupied_relative_winding"] == state["relative_winding"] == -1
            and transport["local_continuity_exact"] and ctrl["nonzero_electric_field"]
            and abs(ZETA-float(old["zeta"])) < 1.e-12, "same moving contact")
    charge = bounds(mu, Q(ctrl["contrast_ceiling"]),
                    Q(ctrl["error_budget"])/Q(ctrl["contrast_ceiling"]), ctrl["cycles"])
    moment = integral(lambda x: factors(x)[2]*factors(x)[4])
    require(abs(moment-float(prior["results"]["pole_pressure"]["material_factor"])) < 1.e-12,
            "unchanged normalization moment")
    mid = radial(0, moment)
    work = integral(lambda x: x*factors(x)[1]*tan(x))
    require(.135 < work < .136 and .303 < mid[0] < .304 and mid[2] > 0, "mean reaction")
    return {
        "status": "inverse mean Ward balance on the two caps",
        "assumptions": ["same proper clock, R_parent=zeta R, angular averaging",
                        "projected spinor and intrinsic Maxwell energy, no extra bulk gauge copy",
                        "zero total radial momentum, no added angular stress, zero pole traction",
                        "no independent time-constant energy in the reconstructed response"],
        "zeta": fmt(ZETA), "electric_perturbation": charge,
        "median_total_projected_response_per_trace": list(map(fmt, mid)),
        "radial_work_per_trace": fmt(work), "mean_energy_multiplier": fmt(1+work),
        "required_pole_coefficient_per_trace": fmt(4*moment/pi),
        "combined_radial_order_per_depth": 7, "bounded_combined_mean_radial_stress": True,
        "separately_bounded_material_increments": False,
        "screened_mean_work_per_return": "0", "mean_force_and_work_balance": True,
        "return_from_material_action_derived": False, "pointwise_parent_solved": False,
        "empirical_reference": None, "relative_error": None, "physical_prediction": False,
    }
