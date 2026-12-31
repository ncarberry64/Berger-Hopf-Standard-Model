"""Fourth-order motion of an axial zero of a rest block.

The moving endpoint is a locus in the family of initial preparations.
It is not the weight measured at a later time. See docs/induction_node.md.
"""
from math import hypot, pi, sqrt

import numpy as np

from .gap_metric import require, fmt
from .induction_shear import shear
from .induction_winding import data
from .parent_dipole import scales
from .parent_excited import rest, K

X = np.array([[0., 1.], [1., 0.]])
Z = np.diag([1., -1.])


def endpoint(mu, block):
    """Real Taylor coefficients for the implicit zero in the launch parameter."""
    require(block in (0, 1), "upper or lower rest block")
    s = data(mu, 0.)[("lower", "upper")[block]]
    _, b, omega = scales(mu)
    v = b*sqrt(1-s*s)/(24*pi*pi)
    d = shear(mu, s)["upper_spatial_eigenvalue_second_order"]
    total = np.zeros(3)
    for m, k in enumerate(K):
        E = hypot(k, mu)
        H = mu*Z-k*X
        r = (-1)**m*sqrt((1+(-1)**m*s)/2)*rest(k, mu)
        if m == 0:
            derivative = r[block]/(1-s*s)
        # Commutators with the actual multiplication operator t, including
        # modes outside the two launch doublets.
        g = v*(omega*((2*m-1)*r-2*E*X@r)/6+((2*m+3)*X@r+6*E*r)/24)
        propagation = (E*np.eye(2)-H)/12
        radius = propagation@(pi*pi*mu*Z@r)
        shape = propagation@(d*m*X@r)
        total += [g[block], radius[block], shape[block]]
    electric, radial, tensor = -total/derivative
    return {"s_at_launch": s, "static_round_electric": float(electric),
            "radius_per_epsilon": float(radial), "invariant_shear_per_gamma": float(tensor),
            "slope_at_max_round_excursion": float(electric+radial/128)}


def audit(induction, parent, finite):
    mu = float(induction["mu0"])
    require(induction["mu0"] == finite["results"]["screened"]["mu0"] and
            parent["results"]["antipodal"]["launch_momentum_density_zero"]
            and parent["results"]["two_levels"]["radius_fractional_amplitude_ceiling"] == "1/128",
            "launch and radius budget")
    left, right = (endpoint(mu, j) for j in (0, 1))
    for item in (left, right):
        require(.0035 < item["static_round_electric"] < .00354
                and .0035 < item["slope_at_max_round_excursion"] < .00354,
                "positive fourth-order endpoint motion")
    require(left["invariant_shear_per_gamma"] > 0 > right["invariant_shear_per_gamma"]
            and left["radius_per_epsilon"] > 0 > right["radius_per_epsilon"],
            "opposing block signs")
    return {
        "scope": "local zeros of occupied rest blocks along the symmetry axis",
        "assumptions": ["antipodal launch family with zero free transverse data",
                        "smooth round evolution, same radius control and fixed mass",
                        "isolated tensor derivative compared separately at linear order"],
        "lower_edge_A": {k: fmt(v) for k, v in left.items()},
        "upper_edge_B": {k: fmt(v) for k, v in right.items()},
        "shear_contribution_to_axial_window_width_per_gamma": fmt(
            right["invariant_shear_per_gamma"]-left["invariant_shear_per_gamma"]),
        "initially_linked_preparations_with_early_rank_loss_exist_on_round_control": True,
        "rank_loss_at_equal_weights_established": False,
        "degree_after_a_zero_determined": False, "full_metric_evolution_solved": False,
        "physical_prediction": False, "empirical_reference": None, "relative_error": None,
    }
