"""Necessary geometric and work budgets for the two charged crossings."""
from fractions import Fraction as Q
from math import isqrt

from .gap_metric import require


def _root(x):
    """Enclose the square root of a nonnegative rational."""
    require(x >= 0, "negative square")
    n = isqrt(int(x*10**30))
    return Q(n, 10**15), Q(n+1, 10**15)


def _outward(lo, hi, scale=100000):
    require(0 <= lo <= hi, "interval order")
    return [str(Q(lo*scale//1, scale)), str(Q(-((-hi*scale)//1), scale))]


def scalar_budget(weights, a2):
    """Dilation work bounds from the homogeneous scalar control with quartic 1/8."""
    delta = Q("7e-5")
    # V_i v0^2/R_i = 2 pi² A_i². The initial scalar momentum has modulus <= 3.
    d_max = 2*sum(_root(Q(9, 4)+a2*y*y*(1+delta)**2/2)[1] for y in weights.values())
    pi_lo = Q("3.14")
    require(len(weights) == 3 and d_max+9/(4*pi_lo**2*a2) < Q("10.31")
            and 2*Q("10.31")+Q(9, 4) < 23, "three-swap energy bound")
    u0 = pi_lo**2*a2**2/16
    require(u0*(2*delta-delta**2)**2 > 23, "scalar barrier")
    # A_tau,field > 400 is also the weaker lower bound on the muon match.
    a_needed = Q(400**2)/a2
    d_400 = 2*sum(_root(Q(9, 4)+400**2*y*y/2)[1] for y in weights.values())
    require(a_needed > (1+delta)**2 and d_400 < 13
            and u0*(a_needed-1)**2-24 > 8*10**9,
            "fixed-radius work shortfall")
    return {"monotone_expansion_relative_modulus_drift_below": str(delta),
            "first_fixed_radius_match_additional_work_times_Ri_above": 8*10**9,
            "assumptions": ["homogeneous scalar and three occupation swaps, quartic 1/8",
                            "no exchange with gauge or other channels in the drift bound"]}


def retained_fraction(y_upper, x3):
    """Energy still in one adiabatically transported longitudinal mode, E3/EL."""
    # u is its conformal frequency at the heavy match.
    lo, hi = _root(Q(3))[0], _root(y_upper)[1]
    require(hi*(hi+3) < x3, "longitudinal match must come first")
    # y3-3 > (u²-3)(R_L/R_3)^4. Interval lower sum on u.
    left = Q("1.732")
    step = Q(1, 512)
    require(left <= lo and left+640*step >= hi, "incomplete frequency cover")
    lower = Q(1)
    for i in range(640):
        u = left+i*step
        y3 = 3+max(0, u*u-3)*(u*(u+3)/x3)**2
        lower = min(lower, y3*(1+3/(u+step))/x3)
    upper = hi*(hi+3)/x3
    require(Q(".668")**2 < lower <= upper < Q(".992")**2, "adiabatic work bound")
    return _outward(_root(lower)[0], _root(upper)[1])


def audit(weak, transitions):
    data = weak["results"]
    follow = transitions["results"]
    require(not weak["physical_prediction"] and not transitions["physical_prediction"]
            and follow["crossing"]["earlier_than_all_free_three_body_equalities"]
            and min(b[0] for b in follow["crossing"]["heavy_longitudinal_crossing_vR_open"].values()) >= 400,
            "saved scopes or first match changed")
    weights = {k: Q(v) for k, v in data["rates"]["inputs_Y"].items()}
    require(set(weights) == {"tau", "mu", "e"} and weights["tau"] > weights["mu"] > weights["e"] > 0,
            "family order")
    a2 = Q(9, 2)/weights["tau"]**2
    mr = Q(data["history"]["instantaneous_MR_below"])
    poles = list(map(Q, follow["kernel"]["enclosure"]["dressed_longitudinal_pole_q2_open"]))
    require(poles == [3, Q("8.8")] and mr**2 < poles[0], "saved path reaches a crossing")
    results = {}
    for key, row in data["levels"]["channels"].items():
        yh = weights[key.split("_")[0]]
        xi, x3 = Q(row["initial_MR"])**2, Q(row["first_MR_squared"])
        require(2*xi == a2*yh*yh and xi <= mr**2, "common preparation")
        q2 = x3/xi
        qlo, qhi = _root(q2)
        w3 = Q(follow["kernel"]["channels"][key]["omega_R"])
        require(w3 > 3 and w3*(w3+3) == x3, "bare exit energy")
        gap_lo = (w3-_root(poles[1])[1])/_root(x3)[1]
        gap_hi = (w3-_root(poles[0])[0])/_root(x3)[0]
        require(gap_lo > Q(".0079"), "branch work gap")
        results[key] = {
            "radius_factor_at_free_equality": _outward(qlo, qhi),
            "alpha_factor": _outward(q2**3, q2**3, 1000),
            "closed_Einstein_launch_speed_necessary_above": str(Q(_root(qlo-1)[0]*1000//1, 1000)),
            "adiabatic_retained_mode_energy_fraction": retained_fraction(poles[1], x3),
            "excess_expansion_work_over_heavy_mass": _outward(gap_lo, gap_hi),
        }
    require(set(results) == {"mu_e", "tau_e", "tau_mu"}, "three channels")
    return {
        "scope": "separate geometric controls, adiabatic one-quantum work and launch tests",
        "assumptions": ["round parent, fixed v, K_F5 proportional to R^5 for pair comparisons",
                        "unit occupancy on the isolated charged branch for retained fractions",
                        "closed Einstein speed test only for zero cosmological term and E3 <= Ei"],
        "alpha_over_kappa1_R6_pi_squared": 128, "reference_vR": _outward(*_root(a2)),
        "saved_history_reaches_either_match": False, "channels": results,
        "scalar": scalar_budget(weights, a2),
        "geometry_dynamically_selected": False, "physical_prediction": False,
        "empirical_reference": None, "relative_error": None,
    }
