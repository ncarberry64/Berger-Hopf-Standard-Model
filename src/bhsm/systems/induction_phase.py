"""Common occupied phase with the antipodal deficits carried along.

See docs/induction_phase.md. The metric test is a first-order scalar
response on one turning slice. The local exchange uses the round control.
"""
from fractions import Fraction as Q
from math import cos, pi, sin

from .gap_metric import fmt, require
from .parent_dipole import scales


def phase(mu, angle):
    """Conformal launch moments and local coefficients. Q=t^2-1/4, U=u^2-1/4."""
    S, b, omega = scales(mu)
    co, si = cos(angle), sin(angle)
    c = (4*b)**2/(18*32*pi*pi)
    C = c*co**2
    power = 6*c*omega*si*co
    return {
        "charge_moment": b*co, "charge_rate": omega*b*si,
        "charge_acceleration": -omega**2*b*co,
        "current_on_v": 4*omega*b*si, "R_Gauss_energy": 3*C/4,
        "R_energy": 2*S+3*C/4, "R_phase_curvature": -1.5*c*cos(2*angle),
        "matter_power_mean": -power/4, "matter_power_Q": power,
        "matter_power_U": 2*power, "field_energy_Q": -C,
        "total_momentum_rate_grad_Q": -3*C,
        "total_energy_Q_second_time_derivative": -24*C,
        "metric_mean_over_gamma": -(2*S+3*C/4)/6, "metric_Q_over_gamma": -C/10,
        "B_rate_Hess_Q_over_gamma": 11*C/10, "B_rate_Q_identity_over_gamma": 13*C/5,
    }


def scalar_check():
    """Coefficients per gamma*C. Curvature of the unit sphere has Ricci 2g."""
    laplacian = -8
    psi = Q(2, -4*laplacian-12)*(-1)
    hessian = -psi+1
    identity = -(laplacian+4)*psi+3
    trace = laplacian*hessian+3*identity
    divergent = (laplacian+2)*hessian+identity
    require(trace == -1 and divergent-trace == -3, "scalar momentum constraint rate")
    return {"Hess_Q": str(hessian), "Q_identity": str(identity),
            "trace_Q": str(trace), "divergence_minus_gradient_trace": str(divergent-trace)}


def audit(induction, parent, finite):
    saved = parent["results"]["antipodal"]
    mu = float(induction["mu0"])
    require(induction["mu0"] == finite["results"]["screened"]["mu0"]
            and saved["phase_on_both_deficits"] == "pi"
            and saved["combined_antipode_and_charge_reversal"]
            and not induction["parent_solved"], "saved charge preparation")
    base = phase(mu, 0)
    require(fmt(base["R_Gauss_energy"]) == saved["R_electric_energy_at_launch"]
            and fmt(base["charge_acceleration"]) == induction["coefficients"]["common_initial_second_derivative"]
            and [fmt(base[k]) for k in ("metric_mean_over_gamma", "metric_Q_over_gamma")]
            == saved["launch_conformal_coefficients_over_kappa_R_over_V"], "same launch normalization")
    samples = {}
    for label, angle in (("0", 0), ("pi/4", pi/4), ("-pi/4", -pi/4)):
        row = phase(mu, angle)
        samples[label] = {k: fmt(v) for k, v in row.items()}
        if angle:
            samples[label]["R_phase_curvature"] = "0"  # cos(±pi/2)
    require(base["R_phase_curvature"] < 0 and samples["pi/4"]["matter_power_mean"].startswith("-"),
            "phase maximum and work sign")
    return {
        "status": "conditional launch and local metric response",
        "assumptions": ["common phase on both occupied higher modes with conjugate antipodal holes",
                        "round turning slice with Gauss electric field and zero transverse data",
                        "linearized Einstein comparison, unit lapse, zero shift and initial mixed curvature increment",
                        "homogeneous reference stress and no other incremental scalar quadrupole"],
        "samples": samples, "B_rate_per_gamma_C": scalar_check(),
        "energy_dipole": 0, "total_momentum_at_launch": 0,
        "charge_rate_phase_slope": fmt(phase(mu, pi/2)["charge_rate"]),
        "matter_power_mean_phase_slope": fmt(-1.5*(-base["field_energy_Q"])*scales(mu)[2]),
        "static_phase_minimum_at_alignment": False, "phase_return_established": False,
        "matter_evolved_on_responding_geometry": False, "parent_solved": False,
        "physical_prediction": False, "empirical_reference": None, "relative_error": None,
    }
