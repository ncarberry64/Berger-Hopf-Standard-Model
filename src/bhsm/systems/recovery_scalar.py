"""Neutral constraint and local scalar response of the two-level launch.

All energies and derivatives use the launch radius as unit. See recovery_scalar.md.
"""
from fractions import Fraction
from math import hypot, isfinite, pi, sqrt

from .gap_metric import fmt, require
from .induction_winding import data
from .parent_excited import K


def inertia(mu, baseline):
    """Dimensionless W_H/R0 from the same electron Yukawa and mass control."""
    family = baseline["results"]["family"]["kernel"]["inputs"]
    require(family["order"] == ["tau", "mu", "e"], "family order")
    y = float(Fraction(family["Y"][2]))
    require(y > 0 and mu > 0, "positive electron coupling and mass")
    return 4*pi*pi*(mu/y)**2


def launch(mu, s, W):
    """Uniform scalar momentum and separate longitudinal T3,Y fields."""
    require(W > 0 and isfinite(W+mu), "positive finite scalar inertia and mass")
    row = data(mu, s)
    p = (1+s)/2
    e1, e2 = (hypot(k, mu) for k in K)
    x = p*K[0]/e1+(1-p)*K[1]/e2
    z = p*mu/e1+(1-p)*mu/e2
    d, electric = row["charge_dipole"], row["electric_cost"]
    phase = 2*x/W
    inward = -4*mu*z/W
    acceleration = phase**2+inward
    kinetic = 2*x*x/W
    # Neutral loads -rho/4 and -3rho/4 split against kinetic fractions 3:5.
    longitudinal = electric*((1/4)**2/(3/8)+(3/4)**2/(5/8))
    matter = 4*(p*e1+(1-p)*e2)
    energy = matter+longitudinal+kinetic
    return dict(x=x, z=z, d=d, phase_rate=phase, radial_acceleration=acceleration,
                real_acceleration=inward, scalar_kinetic=kinetic, matter_energy=matter,
                electric=electric, longitudinal=longitudinal, trace=energy-4*mu*z+2*kinetic,
                energy=energy, mass_second_order=mu*acceleration/2,
                momentum=2*x, critical_momentum=2*sqrt(mu*z*W),
                critical_inertia=x*x/(mu*z), photon_only_energy_dipole=-x*d/(2*W))


def edge(mu, block, W):
    """Motion in the initial weight s and in the axial angle at the pole."""
    require(block in (0, 1), "upper or lower rest block")
    s = data(mu, 0.)[("lower", "upper")[block]]
    state = launch(mu, s, W)
    beta = state["phase_rate"]
    g1, g2 = (-k/(hypot(k, mu)+mu) for k in K)
    if block:
        g1, g2 = 1/g1, 1/g2
    angular = beta*(g1-g2)/2
    fixed = -(1-s*s)*angular*(-1)**block*mu
    aligned = fixed-(1-s*s)*angular*beta*(g1+g2)/4
    return dict(s_at_launch=s, phase_rate=beta, aligned_angular_rate_change=angular,
                temporal_s_second_order=fixed, aligned_s_second_order=aligned,
                mass_second_order=state["mass_second_order"])


def audit(restoration, induction, parent, finite, baseline):
    mu = float(induction["mu0"])
    require(induction["mu0"] == finite["results"]["screened"]["mu0"]
            and parent["results"]["antipodal"]["launch_momentum_density_zero"],
            "same antipodal launch and mass")
    W = inertia(mu, baseline)
    center = launch(mu, 0., W)
    require(abs(center["d"]-float(induction["coefficients"]["charge_moment_at_launch"])) < 1e-9,
            "charge normalization")
    require(center["real_acceleration"] < 0 < center["radial_acceleration"]
            and center["photon_only_energy_dipole"] < 0, "neutral launch signs")
    nodes = {}
    for j, key in enumerate(("lower_edge_A", "upper_edge_B")):
        saved = restoration["results"]["moving_nodes"][key]
        item = edge(mu, j, W)
        require(abs(float(saved["s_at_launch"])-item["s_at_launch"]) < 1e-13,
                "same initial weight interval")
        # Only the partial derivative with respect to the quadratic mass term.
        item["amplitude_only_s_fourth_order"] = (float(saved["radius_per_epsilon"])
                                                *item["mass_second_order"]/(mu*pi*pi))
        nodes[key] = item
    lower, upper = nodes.values()
    width = upper["aligned_s_second_order"]-lower["aligned_s_second_order"]
    require(width < 0 and lower["aligned_s_second_order"] < 0
            and lower["amplitude_only_s_fourth_order"] > 0 > upper["amplitude_only_s_fourth_order"],
            "aligned edge motion and partial amplitude signs")
    return {
        "scope": "local neutral scalar launch on the round antipodal preparation",
        "assumptions": ["unit initial amplitude at rest, no other weak charge carriers",
                        "uniform scalar phase momentum and separate neutral Gauss fields",
                        "structural kinetic weights 3:5, no free transverse fields"],
        "W_over_R0": fmt(W), "longitudinal_energy_ratio": "16/15",
        "equal_weights": {k: fmt(v) for k, v in center.items()},
        "edges": {key: {k: fmt(v) for k, v in item.items()} for key, item in nodes.items()},
        "aligned_width_second_order": fmt(width),
        "homogeneous_scalar_with_pure_photon_satisfies_local_gauss": False,
        "complete_fourth_order_edge_motion": False, "full_metric_evolution_solved": False,
        "physical_prediction": False, "empirical_reference": None, "relative_error": None,
    }
