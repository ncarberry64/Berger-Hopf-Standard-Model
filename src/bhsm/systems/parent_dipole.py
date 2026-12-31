"""First harmonics of the linearized round Einstein constraints.

The excited spinor and Gauss data are treated as a source increment on a
homogeneous background. See docs/parent_dipole.md for the gauge conditions.
"""
from fractions import Fraction as Q
from math import atan2, cos, hypot, sin

from .gap_metric import fmt, require


def scales(mu):
    """Energy sum, positive-spinor overlap and beat frequency."""
    k, l = 1.5, 2.5
    total = hypot(k, mu)+hypot(l, mu)
    overlap = cos((atan2(l, mu)-atan2(k, mu))/2)
    return total, overlap, 4/total


def launch(mu, delta):
    """Energy and gradient momentum moments on (t,u)=(-w3,w0)."""
    total, b, _ = scales(mu)
    loss = 2*sin(delta/2)**2
    D = (total*b*(4-loss)/8, total*b*sin(delta)/8)
    P = (-b*sin(delta)/2, -b*loss/2)
    return D, P


def static(mu, tau):
    """Only for the unslipped pair at constant radius, including both spin copies."""
    total, b, omega = scales(mu)
    return (total*b*cos(omega*tau)/2, 0.), (-2*b*sin(omega*tau), 0.)


def audit(finite, excited):
    """Re-use the finite mass and the excited preparation. No gravity fit."""
    mu = Q(finite["results"]["screened"]["mu0"])
    require(Q(".00044") < mu < Q(".00045")
            and excited["spatial_eigenvalues"] == ["-3/2", "-5/2"]
            and excited["all_six_total_angular_charges_vanish"]
            and excited["offset_interval"] == "(0,1/10000]"
            and excited["total_field_energy_counted_once"], "two-level launch")
    total, overlap, omega = scales(float(mu))
    require(fmt(2*total) == excited["R_times_free_swap_energy_at_launch"],
            "same free energy normalization")
    angle = Q(1, 10000)
    # Each rest Bloch vector is within mu of -X. Their inner product
    # is >= 1-2 mu^2, so the positive spinor overlap is >= 1-mu^2.
    floor = (1-mu**2)*(4-angle**2/2)/2
    require(floor > Q("1.999999"), "strict first harmonic requirement")
    D, P = launch(float(mu), float(angle))
    return {
        "status": "conditional first-order source test in four-dimensional Einstein comparison",
        "assumptions": ["linearization about a round homogeneous background, K_ij=-H g_ij",
                        "one common coupling and clocks, compact section without boundary",
                        "energy and momentum increments in the same normal frame",
                        "at launch R_dot=0, Gauss electric data, zero spatial potential and magnetic field"],
        "harmonics": ["-w3", "w0"], "time_coordinate": "conformal",
        "required_combined_moment": "D-H R P=0",
        "launch_first_R_energy_moment_above": "1.999999",
        "required_other_first_R_energy_moment_below": "-1.999999",
        "largest_offset_display": {"D": list(map(fmt, D)), "P": list(map(fmt, P))},
        "static_screened": {"frequency": fmt(omega), "energy_amplitude": fmt(total*overlap/2),
                            "momentum_amplitude": fmt(2*overlap)},
        "gauss_energy_first_harmonic_zero_at_launch": True,
        "homogeneous_reaction_sufficient": False, "total_source_reconstructed": False,
        "nonlinear_gravity_solved": False, "physical_prediction": False,
        "empirical_reference": None, "relative_error": None,
    }
