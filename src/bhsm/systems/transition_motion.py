"""Unitary contact dynamics in the lowest charged-parent and three-fermion sectors.

See docs/transition_motion.md for the reduction, sweep class and leakage budget.
The bounds apply to the specified projection. No particle lifetimes are inferred.
"""
from fractions import Fraction as Q

from flint import arb as B, ctx

from .gap_metric import require


def _legs(a, y, sign):
    """Conformal energy and left population, with log(vR) derivatives."""
    m2 = (a*y)**2/2
    energy = (m2+B("2.25")).sqrt()
    slope = m2/energy
    left = (1-sign*B("1.5")/energy)/2
    dleft = sign*B("0.75")*slope/energy**2
    return energy, slope, left, dleft


def channel(a, yh, yl, sign):
    """Return (detuning, coupling, self-scattering) and their derivatives.

    The real spatial sign labels the parent. Its charged daughter has the
    opposite sign. Self-scattering is included once in the detuning.
    """
    require(sign in (-1, 1) and a > 0 and yh > yl > 0, "positive ordered masses")
    c = 1/(B.pi()*a)**2
    f, k = (8, -1) if sign == 1 else (2, 2)
    eh, dh, lh, bh = _legs(a, yh, sign)
    el, dl, ll, bl = _legs(a, yl, -sign)
    require(lh > 0 and ll > 0, "left population unresolved")
    self_term = k*c*ll
    self_slope = k*c*(bl-2*ll)
    g = c*(f*lh*ll).sqrt()
    gp = g*((bl/ll+bh/lh)/2-2)
    return (el+3-eh+self_term, g, self_term), (dl-dh+self_slope, gp, self_slope)


def _center(bare, yh, yl, sign):
    """Find a bracket by Newton iteration and prove a sign crossing in it."""
    a = bare.mid()
    for _ in range(4):
        (d, _, _), (dp, _, _) = channel(a, yh, yl, sign)
        a = (a*(1-d/dp)).mid()
    eps = B("1e-40")
    left, right = a*(1-eps), a*(1+eps)
    require(channel(left, yh, yl, sign)[0][0] > 0
            and channel(right, yh, yl, sign)[0][0] < 0, "no dressed crossing")
    return left.union(right)


def _spectator(a, y, h, j, other, sign):
    """Bound the competing tau branch through two complete transfer intervals."""
    (_, g, w), _ = channel(a, y[h], y[j], sign)
    t = B.pi()/(2*g)
    if other is None:
        return g, t, g, B(0)
    (d, b, v), _ = channel(a, y[h], y[other], sign)
    # Cross-scattering squared is the product of the two diagonal shifts.
    u = (b*b+w*v).sqrt()
    gap = abs(d)-u**2*(2*t)
    require(gap > 0, "spectator bound lost")
    leakage = u*(2+g*2*t)/gap
    error = leakage*(1+u*2*t)
    return g, t, (g*g+b*b).sqrt(), error


def _window(a, y, h, j, other, sign, total):
    """Entire log interval, not just the center. Derivatives bound the sweep."""
    window = a*B(0, 16*total).exp()
    (_, g, w), (dp, gp, wp) = channel(window, y[h], y[j], sign)
    require(-5 < dp < -3, "target detuning not monotone")
    row = abs(dp)+2*abs(gp)
    norm, mixing = g, B(0)
    if other is not None:
        (d, b, v), (dq, bp, vp) = channel(window, y[h], y[other], sign)
        mixing = (w*v).sqrt()
        mix_slope = mixing*(wp/w+vp/v)/2
        row = abs(dp).max(abs(dq))+abs(gp)+abs(bp)+abs(mix_slope)
        require(abs(d) > 48*total, "overlapping resonances")
        norm = (g*g+b*b).sqrt()
    require(row < 5 and norm < B("1.01")*total and mixing < total,
            "sweep window estimates")


def _display(x):
    """Rounded summaries only. All pass/fail tests use Arb enclosures."""
    return format(float(x), ".9g")


def _crossing(key, sign, y, saved):
    h, j = key.split("_")
    other = None if h == "mu" else ("mu" if j == "e" else "e")
    bare = (2*B(saved["first_MR_squared"])).sqrt()/y[h]
    (d, g, _), _ = channel(bare, y[h], y[j], sign)
    pair = "+-" if sign == 1 else "-+"
    source = saved["resonant_R_squared_times_spin_summed_matrix_element_squared"]
    require(abs(g*g/B(source[pair])-1) < B("1e-11"), "saved contact magnitude")
    a = _center(bare, y[h], y[j], sign)
    require((a-bare)*sign < 0, "shift direction")
    coupling, t, total, error = _spectator(a, y, h, j, other, sign)
    require(error < B("0.005"), "spectator error exceeds budget")
    require(abs(a/bare-1) < B("1e-6") and total < B("1e-6")
            and a*(-16*total).exp() > B("0.999")*bare,
            "lower edge of the comparison window")
    _window(a, y, h, j, other, sign, total)
    return {
        "relative_center_shift": _display(a/bare-1),
        "coupling_at_shifted_center": _display(coupling),
        "total_parent_coupling_at_center": _display(total),
        "conformal_transfer_duration": _display(t),
        "spectator": other, "single_pair_maximum_at_free_equality": _display(
            4*g*g/(4*g*g+d*d)),
    }


def _short(history):
    """Use saved one-spin estimates, include the whole projected contact."""
    require(not history["physical_prediction"] and not history["decay_probability_or_lifetime"],
            "unexpected initial history")
    rows = history["channels"]
    upper = max(Q(r["single_Born_amplitude_abs_upper_bound"]) for r in rows.values())
    require(0 < upper < Q("8e-10"), "saved path interval")
    # |g| <= 4 C/V and ||W|| <= 2 C/V. The stored upper is 2*T*max C/V.
    remainder = (3*upper)**2/2
    require(remainder < Q("2.88e-18"), "Dyson remainder")
    for key, row in rows.items():
        lower = Q(row["single_Born_amplitude_abs_lower_bound"])
        floor = Q("3e-22") if key == "mu_e" else Q("5e-20")
        require(Q("1.414")*lower > remainder
                and (Q("1.414")*lower-remainder)**2 > floor,
                "no projected transfer lower bound")
    require(2*(Q("1.415")*upper+remainder)**2 < Q("2.6e-18"),
            "projected short-time transfer")
    return {
        "incoming_parent_sign": "+", "amplitude_remainder_below": "2.88e-18",
        "either_direction_probability_above": {
            "mu_e": "3e-22", "tau_e": "5e-20", "tau_mu": "5e-20"},
        "total_projected_parent_escape_probability_below": "2.6e-18",
    }


def audit(weak):
    """Reuse the prior spin sums, mass weights, thresholds and path estimates."""
    x = weak["results"]
    rates, levels = x["rates"], x["levels"]
    family = rates["inputs_Y"]
    require(set(family) == {"tau", "mu", "e"}
            and x["matching"]["single"]["PL_pair_times_v2"] == "2"
            and levels["spin_sums_signs_in_order_pp_pm_mp_mm"] == [0, 8, 2, 0]
            and set(levels["channels"]) == set(x["history"]["channels"])
            == {"mu_e", "tau_e", "tau_mu"}, "retained lowest contacts")
    with ctx.workdps(65):
        y = {k: B(v) for k, v in family.items()}
        crossings = {
            key: {label: _crossing(key, s, y, row) for s, label in ((1, "+"), (-1, "-"))}
            for key, row in levels["channels"].items()
        }
        # Triangle inequalities on amplitudes, probability cost from orthogonal leakage.
        basic = B("0.005")
        sweep = basic+5*B("0.005")+B("0.005")
        require((2*B("1.01")/47)**2 < B("0.002") and 1-sweep**2 > B("0.998")
                and 1-basic**2 > B("0.99997"), "sweep and persistence budgets")
    return {
        "scope": "projected charged contact on lowest modes, no other interactions",
        "assumptions": ["normal ordered canonical currents, unblocked distinct species",
                        "real common scalar for the sweep, unitary transported legs on saved path",
                        "free one-parent and lowest three-body states only"],
        "short_history": _short(x["history"]),
        "centers": crossings,
        "center_cycle": {"amplitude_error_below": "0.005",
                         "transfer_then_return_probability_each_above": "0.99997"},
        "moving": {"outer_log_half_width_over_total_coupling": 16,
                   "center_log_deviation_integral_at_most": "0.005",
                   "combined_wing_offdiagonal_norm_integral_at_most": "0.005",
                   "transfer_or_reverse_formation_probability_above": "0.998",
                   "frozen_endpoints_escape_probability_below": "0.002"},
        "omitted_channel_leakage_controlled": False, "physical_prediction": False,
        "lifetime_inferred": False, "empirical_reference": None, "relative_error": None,
    }
