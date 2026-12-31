"""Analytic bounds on the saved homogeneous path, with no new time steps."""
from fractions import Fraction as Q
from math import isqrt

from .gap_metric import require
from .weak_rates import inputs, pairs


def _floor_root(x):
    scale = 10**15
    return Q(isqrt(int(x*scale**2)), scale)


def reference_bounds(y, path):
    """Bound the responding homogeneous scalar by closing a displacement trial."""
    logs = list(map(Q, path["log_radius"][1:-1]))
    grid = list(map(Q, path["u"][1:-1]))
    require(len(logs) == len(grid) == 369 and all(Q("-.006") < x < 0 for x in logs)
            and all(b > a for a, b in zip(grid, grid[1:])), "saved radius path")
    time = Q(path["duration"])*(grid[-1]-grid[0])
    require(0 < time < Q(".00015"), "history length")
    # exp(x) >= 1+x. Bound v0² from the fixed tau preparation.
    radius = Q(".994")
    v2lo = Q(9, 2)/y["tau"]**2
    v2hi = v2lo/radius**2
    wlo, whi = 750000, 950000
    require(200**2 < v2lo < v2hi < 215**2
            and 2*Q("9.8")*radius**3*v2lo > wlo and 20*v2hi < whi, "scalar inertia")
    d = Q("1e-9")
    pmax = Q("1.51")
    require(Q(3, 2)/radius < pmax, "mass and momentum upper bound")
    force = whi*(v2hi/8)*(2*d+d*d)*(1+d)+2*pmax*sum(y.values())/y["tau"]
    require(time*(3+time*force)/wlo < d, "homogeneous scalar trial failed")
    # H = m(a X + b Y) + p Z. Both charged legs have norm < 2.14.
    require(pmax**2*(1+(1+d)**2) < Q("2.14")**2, "Dirac generator")
    require(pmax*(1+d) < Q("1.511"), "instantaneous mass times radius")
    return time, wlo, whi, d


def audit(baseline, matching, state, path, levels):
    y, p = inputs(baseline, matching)
    require("quartic=1/8" in " ".join(state["results"]["shared_background"]["assumptions"]),
            "fixed scalar stiffness")
    t, wlo, whi, d = reference_bounds(y, path)
    drift = t*(2*Q("2.14")+2*Q("1.51"))
    require(drift < Q(".0011"), "phase drift")
    rows = {}
    for key, big, small in pairs(y):
        require(Q(levels["channels"][key]["first_MR_squared"]) > Q("1.511")**2,
                "instantaneous equality reached")
        # Incoming positive spatial sign, outgoing charged negative spatial sign.
        # sqrt(1+z²) >= floor_root(...), hence a lower left population.
        left2 = (1-1/_floor_root(1+(big/y["tau"])**2))/2
        start = _floor_root(left2/2)  # outgoing left population >= 1/2
        require(start > drift, "possible cancellation of the chosen matrix element")
        # Conditional first-order Dyson coefficient for a single nonzero spin tuple.
        lo = 2*p*t*(start-drift)/(whi*(1+d)**2)
        hi = 2*p*t/(wlo*(1-d)**2)
        require(0 < lo < hi < Q("8e-10"), "one finite-time amplitude")
        rows[key] = {
            "initial_left_amplitude_product_at_least": str(start),
            "single_Born_amplitude_abs_lower_bound": str(lo),
            "single_Born_amplitude_abs_upper_bound": str(hi),
        }
    return {
        "scope": "reference path interior only, conditional contact probe",
        "assumptions": ["unperturbed shared Higgs path without applied gauge fields",
                        "instantaneous local coefficient 2/(v0^2 |a+i b|^2)",
                        "unblocked external test legs transported unitarily, one spin tuple"],
        "time": str(t), "scalar_distance_from_initial_below": str(d),
        "instantaneous_MR_below": "1.511", "four_factor_drift_below": "0.0011",
        "channels": rows, "decay_probability_or_lifetime": False,
        "physical_prediction": False, "empirical_reference": None, "relative_error": None,
    }
