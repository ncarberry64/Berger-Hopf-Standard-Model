"""Charged exchange between the first resonant currents on a frozen round cap.

The cap response is evaluated at the actual transfer frequency in radius
units. No physical scale, charged residue or new external state is supplied.
"""
from fractions import Fraction as Q
from math import cos, isclose, pi, sin, sqrt

from flint import arb, ctx
from scipy.integrate import solve_ivp

from .gap_metric import require


def projected(omega, h, transverse):
    """Signed current contractions with external spin and scalar factors removed.

    h multiplies the electric block. transverse is the full inverse on the
    coexact modes, divided by the Higgs entry, in the positive static sign.
    """
    w, h, t = map(Q, (omega, h, transverse))
    d = 1+h*(3-w*w)
    require(w > 0 and d and t, "positive transfer off charged poles required")
    hh = (-2-h*(w+3)**2)/d
    ll = (-2-h*(w-3)**2)/d
    hl = (4+h*(9-w*w))/d
    require(hh*ll-hl*hl == -12/d, "projected determinant")
    return {"hh": hh, "ll": ll, "hl": hl, "aligned_self": 1-1/t,
            "orthogonal_self": -2/t, "opposite_curl_cross": Q(1)}


def infer(omega, response):
    """Recover h and transverse from signed projections and check all entries."""
    w = Q(omega)
    f = Q(response["hl"])/4
    coefficient = f*(w*w-3)+(9-w*w)/4
    k = 1-Q(response["aligned_self"])
    require(coefficient and k, "no finite inverse")
    h = (f-1)/coefficient
    t = 1/k
    require(response == projected(w, h, t), "inconsistent projected currents")
    return h, t


def _step(y, q2, dx, s, c, d, longitudinal, side):
    """Outward Euler step from one endpoint, with a checked whole-step tube."""
    def rhs(x):
        if longitudinal:
            return (1-q2*s*s/3+(d+2*c-3*x)*x)/s
        return (4-q2*s*s-(d+x)*x)/s

    radius = 2*(dx*rhs(y)).abs_upper()+2*dx
    increment = dx*rhs(y+arb(0, radius))
    require(increment.abs_upper() < radius, "increase radial subdivision")
    return side(y+increment)


def enclosure(q2_min, q2_max, n=4096):
    """Endpoint enclosures for u/z and sin(rho) U'/U. See transition_kernel.md."""
    lo, hi = map(Q, (q2_min, q2_max))
    require(0 <= lo <= hi <= Q("9.14") and n >= 1024 and n % 8 == 0, "cap domain")
    with ctx.workprec(86):
        qlo = arb(lo.numerator)/lo.denominator
        qhi = arb(hi.numerator)/hi.denominator
        p = arb.pi()
        dx = p/(2*n)
        minus, plus = arb(3)/2, arb(2)
        zlo, zhi = arb(9)/10, arb(11)/10
        for i in range(n//8, n):
            a, b = i*dx, (i+1)*dx
            rho = a.union(b)
            s, c = rho.sin(), rho.cos()
            # t = rho - sin(rho) cos(rho) increases on the entire interval.
            t = (a-(2*a).sin()/2).union(b-(2*b).sin()/2)
            d = 2*s**3*(p-2*t)/(t*(p-t))
            # Both Riccati vector fields decrease in q^2, without a sign
            # assumption on the dependent variable.
            minus = _step(minus, qhi, dx, s, c, d, True, arb.lower)
            plus = _step(plus, qlo, dx, s, c, d, True, arb.upper)
            zlo = _step(zlo, qhi, dx, s, c, d, False, arb.lower)
            zhi = _step(zhi, qlo, dx, s, c, d, False, arb.upper)
        return minus.union(plus), zlo.union(zhi)


def certificate():
    """Use widened rational inequalities so output is independent of ball printing."""
    with ctx.workprec(86):
        for n in (4096, 8192):
            ratio, transverse = enclosure(9, "9.14", n)
            require(ratio < 0 and -8 < 1/(3*ratio) < -arb(47)/10
                    and -arb(405)/100 < transverse < -arb(369)/100, "frozen cap bounds")
        left, _ = enclosure("8.6", "8.6")
        right, _ = enclosure("8.8", "8.8")
        base, _ = enclosure(3, 3)
        require(base > 0 and left > 0 and right < 0, "longitudinal Dirichlet crossing")
    return {
        "omega_R_squared": ["9", "9.14"], "L_open": ["-8", "-4.7"],
        "N_open": ["-4.05", "-3.69"], "longitudinal_Dirichlet_zero_q2_open": ["8.6", "8.8"],
        "dressed_longitudinal_pole_q2_open": ["3", "8.8"],
        "subdivisions": [4096, 8192], "working_precision_bits": 86,
    }


def shooting(q2, epsilon, step):
    """Independent linear system for the unnormalized cap. Numerical check only."""
    def rhs(x, y):
        u, z, v, dv = y
        s, c = sin(x), cos(x)
        t = x-s*c
        logw = 2*s*s*(pi-2*t)/(t*(pi-t))
        return ((1-q2*s*s/3)*z/s, 3*u/s-(logw+2*c/s)*z,
                dv, (4/s**2-q2)*v-(logw+c/s)*dv)

    data = (1., (sqrt(37)-5)/2, epsilon, 1.)
    sol = solve_ivp(rhs, (epsilon, pi/2), data, method="DOP853",
                    max_step=step, rtol=1.e-11, atol=1.e-13)
    require(sol.success, "radial integration")
    u, z, v, dv = sol.y[:, -1]
    require(u and v, "radial Dirichlet pole")
    return z/(3*u), dv/v


def _channel(yh, yl, r, x):
    """First crossing on the saved spectrum. Keep parent strength unspecified."""
    require(yh > yl > 0 and r == (yl/yh)**2, "changed pair")
    w = (1-r)*x/6
    require(w > 3 and (w+Q(3, 2))**2 == x+Q(9, 4)
            and (w-Q(3, 2))**2 == r*x+Q(9, 4)
            and 9 < w*w < Q("9.14"), "wrong frequency or crossed spectrum")
    g = 2*yh*yh/x  # 4 / (v R)^2
    c, d = g*(w*w-9)/4, g*(w*w-3)
    require(0 < c < d and c == yl**2/(1+r)
            and c/d == 3*r/(2*(1+4*r+r*r)), "exchange ratio")
    # Compare the linear shooting problem against both mesh refinement
    # and the outward nonlinear bounds. No numerical value enters the proof.
    coarse = shooting(float(w*w), .001, .025)
    fine = shooting(float(w*w), .0001, .01)
    require(all(isclose(a, b, rel_tol=1.e-8) for a, b in zip(coarse, fine))
            and -8 < fine[0] < -4.7 and -4.05 < fine[1] < -3.69, "cap shooting")
    return {
        "omega_R": str(w), "four_over_vR_squared": str(g),
        "c": str(c), "d": str(d), "plus_minus_amplitude_factor_open": [str(c/d), "1"],
        "minus_plus_amplitude_factor": "1",
        "transverse_pole_parent_factor_open": [str(1/(g*Q("4.05"))), str(1/(g*Q("3.69")))],
        "shooting_L_N": [format(v, ".8g") for v in fine],
    }


def audit(weak):
    """Read the already computed family weights, first levels and spin selections."""
    saved = weak["results"]
    rates, levels = saved["rates"], saved["levels"]
    require(not weak["physical_prediction"] and not levels["physical_prediction"]
            and saved["matching"]["single"]["PL_pair_times_v2"] == "2"
            and levels["spin_sums_signs_in_order_pp_pm_mp_mm"] == [0, 8, 2, 0]
            and levels["channels"].keys() == rates["channels"].keys()
            == {"tau_mu", "mu_e", "tau_e"}, "saved weak basis")
    channels = {}
    for key, rate in rates["channels"].items():
        yh, yl = [Q(rates["inputs_Y"][k]) for k in key.split("_")]
        x = Q(levels["channels"][key]["first_MR_squared"])
        channels[key] = _channel(yh, yl, Q(rate["r"]), x)
    return {
        "scope": "conditional frozen round AE3 cap with intrinsic AE3.1 doublet and current",
        "assumptions": ["one shared trace, reflection, finite weighted energy",
                        "stationary linear lossless response, no other matter insertions",
                        "positive unspecified parent coefficient, away from a transverse pole"],
        "enclosure": certificate(), "channels": channels,
        "shooting_checks": {"cutoffs": ["0.001", "0.0001"], "max_steps": ["0.025", "0.01"],
                            "relative_discrepancy_below": "1e-8"},
        "parent_factor_determined": False, "physical_prediction": False,
        "empirical_reference": None, "relative_error": None,
    }
