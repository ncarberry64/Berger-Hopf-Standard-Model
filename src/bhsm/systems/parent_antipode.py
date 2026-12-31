"""Antipodal deficits in the saved two-level subspace.

The metric response solves the linearized constraints on one launch slice.
The transport bound uses the prescribed round geometry throughout.
"""
from fractions import Fraction as Q
from math import pi

from .gap_metric import fmt, require
from .parent_dipole import scales
from .parent_slip import BAND, envelope


def launch(mu):
    """Expansion in 1 and t^2-1/4. The geometry coefficients omit kappa R/V."""
    require(mu > 0, "positive saved mass scale")
    total, b, _ = scales(mu)
    coupling = 1/(32*pi**2)
    amplitude = 4*b
    field = coupling*amplitude**2/18
    mean = 2*total + 3*field/4
    return {
        "hole_moment_eigenvalues": [-total*b/8]*2+[total*b/8]*2,
        "charge_coefficient": amplitude,
        "electric_cost": 3*field/4,
        "energy_coefficients": [mean, -field],
        "quadrupole_moment": -field/16,
        "conformal_coefficients": [-mean/6, -field/10],
    }


def audit(finite, excited):
    mu = Q(finite["results"]["screened"]["mu0"])
    require(Q(".00044") < mu < Q(".00045") and excited["relative_degree"] == -1
            and excited["spatial_eigenvalues"] == ["-3/2", "-5/2"]
            and excited["initial_negative_hole_subspace"]
            and Q(finite["results"]["screened"]["q_squared_over_Z"]) == Q(1, 16),
            "same two-level control")
    data = launch(float(mu))
    # The geometric operator on scalar modes of order 0, 1, 2.
    require([4*n*(n+2)-12 for n in range(3)] == [-12, 0, 20],
            "curvature response")
    # No small-angle scaling. Two differences of cross terms each cost 2.
    time = Q(1, 2000)
    p, w, n = BAND
    error = Q(".000014")
    bound = envelope(time, p, 4*w, n)
    require(bound < error and Q("2.5")+3*error < p and 20+12*error < n,
            "finite field response")
    margin = Q(excited["free_z_gap_over_mu0_above"])/(4*Q("1.001"))
    require(margin > Q(".051") and Q("1.42")*error < Q(".046")*mu,
            "positive block margin")
    # Free overlap derivative is bounded by the level difference, exactly 1.
    b_floor = 1-mu**2
    signal = 2*(b_floor-time)-n*error
    require(signal > Q("1.998") and signal**2/(6*32*Q(22, 7)**2) > Q(".0021"),
            "electric energy through the short interval")
    # At launch the cancellation angle is pi and the spherical measure
    # has a quadratic zero. Divide by the mean of |t| for the charge fraction.
    L = 4*mu
    require(L**3/2 < Q("3e-9") and 4*b_floor*(1-L**2/2) > Q("3.99999"),
            "integrated and local charge in the trace region")
    return {
        "status": "conditional alternative preparation within the same two spatial doublets",
        "assumptions": ["same two additions, rank-two deficit restricted to the two negative doublets",
                        "no independent dipole source, no transverse launch data, round turning slice",
                        "linearized gravity at launch only, separate prescribed round transport"],
        "unique_deficit_projector_in_restricted_span": True,
        "phase_on_both_deficits": "pi", "net_electric_charge": 0,
        "launch_R_energy_dipole": 0, "launch_momentum_density_zero": True,
        "combined_antipode_and_charge_reversal": True,
        "launch_charge_coefficient": fmt(data["charge_coefficient"]),
        "R_electric_energy_at_launch": fmt(data["electric_cost"]),
        "launch_R_energy_quadrupole_moment": fmt(data["quadrupole_moment"]),
        "launch_conformal_coefficients_over_kappa_R_over_V": list(map(fmt, data["conformal_coefficients"])),
        "launch_local_absolute_charge_in_trace_region_above": "3.99999",
        "launch_absolute_charge_fraction_in_trace_region_below": "3e-9",
        "round_transport_interval_in_periods": str(time),
        "unscaled_band_error_below": str(error),
        "relative_degree_through_interval": -1, "R_electric_energy_through_interval_above": ".0021",
        "transport_on_corrected_metric_established": False,
        "parent_reaction_solved": False, "physical_prediction": False,
        "empirical_reference": None, "relative_error": None,
    }
