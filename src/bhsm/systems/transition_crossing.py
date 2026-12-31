"""Consequences of the same finite cap kernel across size and scalar changes."""
from fractions import Fraction as Q

from .gap_metric import require


def normalized_suppression(factor, floor):
    """Invert an amplitude after removing the kinematic lower endpoint."""
    require(0 < floor < factor < 1, "outside positive finite cap branch")
    return (1-factor)/(factor-floor)


def _band(y, left, right, lo, hi):
    # vR^2 notation avoided here. (v R)^2 = 2(q + 3 sqrt(q))/Y^2.
    require((Q("1.73")**2 < left and right < Q("2.967")**2)
            and (lo*y)**2 < 2*(left+3*Q("1.73"))
            and (hi*y)**2 > 2*(right+3*Q("2.967")), "longitudinal interval")
    return [lo, hi]


def audit(weak, kernel):
    data = weak["results"]
    y = {k: Q(v) for k, v in data["rates"]["inputs_Y"].items()}
    levels = data["levels"]["channels"]
    cap = kernel["enclosure"]
    left, right = map(Q, cap["dressed_longitudinal_pole_q2_open"])
    require(left == 3 and right == Q(cap["longitudinal_Dirichlet_zero_q2_open"][1])
            and right < 9 and not kernel["parent_factor_determined"], "cap pole domain")
    bands = {"tau": _band(y["tau"], left, right, 400, 589),
             "mu": _band(y["mu"], left, right, 6660, 9810)}
    size2 = {}
    for key, row in levels.items():
        h, _ = key.split("_")
        size2[key] = 2*Q(row["first_MR_squared"])/y[h]**2
        require(size2[key] > bands[h][1]**2 and Q(row["initial_MR"])**2 < left,
                "pole must precede the bare three-body resonance")
        # Ratio at an algebraic unit test value only. It never sets alpha.
        entry = kernel["channels"][key]
        c, d = map(Q, (entry["c"], entry["d"]))
        require(normalized_suppression((1+c)/(1+d), c/d) == d,
                "inverse response normalization")
    ll, lu = (-Q(v) for v in reversed(cap["L_open"]))
    require(0 < ll < lu, "negative longitudinal boundary value required")
    d_ratio = Q(kernel["channels"]["mu_e"]["d"])/Q(kernel["channels"]["tau_e"]["d"])
    change = (size2["mu_e"]/size2["tau_e"])**3
    # Both comparisons use the same normalization within each hypothesis.
    require(Q(".0021") < d_ratio*ll/lu and d_ratio*lu/ll < Q(".0062")
            and 45000 < d_ratio*change*ll/lu and d_ratio*change*lu/ll < 131000,
            "response hierarchy no longer distinguished")
    return {
        "scope": "conditional family of frozen round caps, no real-time propagation",
        "assumptions": ["same positive cap normalization rule across both electron channels",
                        "common trace, nonzero charged scalar, away from transverse poles for exchange",
                        "free heavy and neutral external energies, incident positive spatial sign"],
        "heavy_longitudinal_crossing_vR_open": bands,
        "earlier_than_all_free_three_body_equalities": True,
        "normalized_suppression_mu_e_over_tau_e_open": {
            "fixed_radius_v_varied": ["0.0021", "0.0062"],
            "fixed_v_radius_varied_KF5_proportional_to_R5": ["45000", "131000"],
        },
        "earlier_channel_population_derived": False,
        "physical_prediction": False, "empirical_reference": None, "relative_error": None,
    }
