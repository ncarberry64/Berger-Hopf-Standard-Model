"""Relative degree, moving cut and pressure on the intrinsic round three-sphere.

A kinematically transported comparison with a self-consistent Maxwell field.
The Dirac equation and parent constraints are separate tests.
"""
from fractions import Fraction as Q
from math import cos, isfinite, pi, sin, sqrt

from .gap_metric import fmt, require


def required_volume(stretch, magnetic, *, degree=1):
    """Minimum physical volume carrying that much signed winding at given ceilings."""
    require(isfinite(stretch) and stretch > 0 and isfinite(magnetic) and magnetic >= 0
            and degree != 0, "spatial derivative and magnetic ceilings")
    return 2*pi*pi*abs(degree)/(stretch**3+stretch*magnetic)


def flux_ceiling(stretch, material_rate, magnetic_normal, electric_tangent):
    """Absolute winding crossing per unit area and time in the moving-cut coordinates."""
    require(all(isfinite(v) and v >= 0 for v in
                (stretch, material_rate, magnetic_normal, electric_tangent)), "flux bounds")
    return (material_rate*(stretch**2+magnetic_normal)+stretch*electric_tangent)/(2*pi*pi)


def amplitudes(C, d, chi):
    """Positive upper and lower moduli, with volume factor removed."""
    require(0 < d < 1-abs(C) and 0 <= chi <= pi, "nonvanishing rest columns")
    density = 1+C*cos(chi)
    A = sqrt((density+sqrt(density*density-d*d))/2)
    return A, d/(2*A)


def enclosed(C, chi):
    """Winding, occupied probability and signed charge over q inside a latitude."""
    require(abs(C) < 1 and 0 <= chi <= pi, "latitude or density")
    volume = (chi-sin(chi)*cos(chi))/pi
    charge = 2*C*sin(chi)**3/(3*pi)
    return -volume, volume+charge, charge


def loading(C, d, coupling):
    """Snapshot Maxwell energies times R, and shell-mean radial momentum flux."""
    amplitudes(C, d, 0)
    require(isfinite(coupling) and coupling > 0, "positive Maxwell coupling")
    require(C != 0 and abs(3*d/C) < 1, "subluminal moving cut")
    g = coupling/pi**2
    return {
        "electric_R_energy": g*C*C/48,
        "magnetic_R_energy": 0.,
        "equatorial_R4_Tnn": -g*C*C/(72*pi**2),
        "maximum_normal_speed": abs(3*d/C),
    }


def contracted_cap(delta):
    """Volume fraction and bare Dirichlet cost for a Lipschitz unit-degree cap.

    The round Lipschitz cone f=pi*chi/delta inside the cap is constant outside.
    This is the unweighted map cost on the unit sphere, not a particle energy.
    """
    require(1.e-5 <= delta <= pi, "resolved cap angle")
    k = pi/delta
    volume = (delta-sin(delta)*cos(delta))/pi
    return volume, k*k*volume+2*delta/pi


def audit(prior, knot, electron):
    event = knot["results"]["formation"]["formation"]
    old = prior["results"]["winding"]
    controls = old["controls"]
    C = Q(event["charge_cosine_over_q_per_volume"])
    surface = electron["results"]["surface"]
    require(C == Q(-8, 9) and event["northern_charge_over_q"] ==
            old["corrected_northern_charge_over_q"] and
            old["relative_winding_sequence"] == [-1, 0, 1, -1] and
            not old["raw_local_continuity_exact"] and surface["lowest_R_frequency"] == 2
            and Q(surface["charged_leg_structural_charge"]) == -1, "saved compact comparison")
    coupling = Q(controls["q_squared_over_Z"])
    require(coupling == Q(1, 16), "structural electric control")
    d = (1-abs(C))/2
    w, p, q = enclosed(float(C), pi/2)
    fields = loading(float(C), float(d), float(coupling))
    rate = 3*d/C
    require(fmt(q) == event["northern_charge_over_q"] and rate == Q(-3, 16)
            and fields["equatorial_R4_Tnn"] < 0, "enclosure pressure")
    shrink = {}
    for n in [1, 4, 16, 64]:
        volume, cost = contracted_cap(pi/n)
        shrink[str(n)] = {"volume_fraction": fmt(volume), "mean_gradient_squared": fmt(cost)}
    return {
        "status": "conditional kinematics and Maxwell solution with Dirac residual",
        "assumptions": [
            "round spatial three-sphere with arbitrary positive time-dependent radius",
            "one common electromagnetic connection, zero contact gap",
            "new rest columns with the archived initial signed density only",
            "constant current product at half the strict positivity ceiling",
            "no direct material or gravitational stress added",
        ],
        "signed_density_cosine": str(C), "twice_amplitude_product": str(d),
        "coupling": str(coupling), "north_winding": fmt(w), "north_probability": fmt(p),
        "north_charge_over_q": fmt(q), "total_winding": -1, "total_signed_charge": 0,
        "moving_latitude_winding_flux": "0", "net_shell_charge_flux": "0",
        "local_continuity_in_comparison": True, "electric_contact": True,
        "maxwell": {k: fmt(v) for k, v in fields.items()},
        "dipole_rotation_per_conformal_time": str(rate),
        "required_equatorial_R4_stress_for_zero_total": fmt(-fields["equatorial_R4_Tnn"]),
        "required_opposite_axial_momentum": "-1",
        "transverse_Dirac_residual_at_ring_conformal_units": "3/2",
        "lipschitz_concentration_pi_over_n": shrink,
        "unit_degree_requires": "(R K)^3+(R K)(R^2 B) >= 1",
        "fixed_pattern_solves_Dirac": False, "physical_gradient_ceiling_derived": False,
        "closed_parent_balance": False, "physical_prediction": False,
        "empirical_reference": None, "relative_error": None,
    }
