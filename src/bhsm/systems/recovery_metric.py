"""Scalar launch metric and the two axial zeros. See docs/recovery_metric.md."""
from math import exp, hypot

from .gap_metric import fmt, require
from .induction_winding import data
from .parent_dipole import scales
from .parent_excited import K


def geometry(mu, s):
    """Return -psi/gamma = mean + quadrupole*(t**2-1/4)."""
    state = data(mu, s)
    return state["R_energy"]/6, (4/3)*state["electric_cost"]/10


def node(mu, block, gamma=0.):
    """Exact launch jet on the prescribed exponential conformal extension.

    Only its derivative at gamma=0 uses the linearized constraint.
    """
    require(block in (0, 1), "rest block")
    s = data(mu, 0.)[("lower", "upper")[block]]
    mean, quadrupole = geometry(mu, s)
    z = 1-2*block
    pole = mean+.75*quadrupole
    a = exp(gamma*pole)
    a2 = -2*gamma*a*quadrupole
    omega = scales(mu)[2]
    # Stable difference (E2-z*mu)/k2 - (E1-z*mu)/k1.
    k1, k2 = K
    gap = z*mu*(1/k1-1/k2)+mu**2*(
        1/(k2*(hypot(k2, mu)+k2))-1/(k1*(hypot(k1, mu)+k1)))
    factor = (1-s*s)*omega
    return dict(s_at_launch=s, minus_psi_pole_per_gamma=pole,
                angular_rate=a*omega, proper_speed=omega,
                angular_rate_per_gamma_at_zero=pole*omega,
                quadratic=factor*a*((1-a)*z*mu+a2*gap/2),
                mean_per_gamma=-factor*mean*z*mu,
                quadrupole_per_gamma=-factor*quadrupole*(.75*z*mu+gap),
                quadratic_per_gamma=-factor*(pole*z*mu+quadrupole*gap))


def audit(restoration, induction, parent, finite):
    saved = parent["results"]["antipodal"]
    mu = float(induction["mu0"])
    phase = restoration["results"]["phase"]["samples"]["0"]
    require(induction["mu0"] == finite["results"]["screened"]["mu0"]
            and saved["combined_antipode_and_charge_reversal"]
            and saved["launch_momentum_density_zero"]
            and [fmt(-v) for v in geometry(mu, 0.)] ==
            [phase["metric_mean_over_gamma"], phase["metric_Q_over_gamma"]] ==
            saved["launch_conformal_coefficients_over_kappa_R_over_V"],
            "antipodal turning-slice constraint")
    edges = {}
    slopes = []
    for j, key in enumerate(("lower_edge_A", "upper_edge_B")):
        old = restoration["results"]["moving_nodes"][key]
        row = node(mu, j)
        q = row["quadratic_per_gamma"]
        require(fmt(row["s_at_launch"]) == old["s_at_launch"]
                and row.pop("quadratic") == 0
                and (2*j-1)*q > 0 and (2*j-1)*row["quadrupole_per_gamma"] > 0,
                "opposite outward motion of axial zeros")
        require(row["angular_rate"] == row["proper_speed"], "round speed")
        slopes.append(q)
        edges[key] = {k: fmt(v) for k, v in row.items()}
    lower = restoration["results"]["moving_nodes"]["lower_edge_A"]
    return {
        "scope": "linear scalar gravity response of axial zeros at fixed initial spinor half-density",
        "assumptions": ["unit lapse and zero shift at a homogeneous turning slice",
                        "fixed rest mass, no other scalar source, free mean radius",
                        "zero extrinsic curvature and no free radiation at launch"],
        **edges,
        "axial_separation_quadratic_per_gamma": fmt(slopes[1]-slopes[0]),
        "lower_edge_balance_gamma_over_time_squared": {
            key: fmt(-float(lower[field])/slopes[0]) for key, field in (
                ("static", "static_round_electric"), ("epsilon_1_over_128", "slope_at_max_round_excursion"))},
        "change_in_initial_proper_speed": 0,
        "global_absence_of_rank_loss_established": False, "parent_solved": False,
        "physical_prediction": False, "empirical_reference": None, "relative_error": None,
    }
