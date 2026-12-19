"""Complete the conditional local two-loop triplet at the saved tree ratios."""

from mpmath import mp


ORDER = ("tau", "mu", "e")
_GAUSS, _BITS = 28, 36


def _closed(m, ell):
    """Real part of Aoyama et al. (6.10) and derivative in log external/loop mass."""
    x, l = m.exp(-ell), -ell
    if x == 1:
        raise ValueError("the unequal-mass formula requires distinct masses")

    def li(y):
        return m.re(m.polylog(2, y))

    b = m.pi**2/2 - l*m.log(abs(1-x)/(1+x)) - li(x) + li(-x)
    c = m.pi**2/3 - 2*l*m.log(abs(1/x-x)) - li(x*x)
    value = -m.mpf(25)/36 - l/3 + x*x*(4+3*l) + x*(1-5*x*x)*b/2 + x**4*c
    # d(b,c)/dl = (2*l*x, 4*l)/(1-x*x). The rational terms cancel.
    slope = m.mpf(1)/3 - x*x*(11+7*l) - x*(1-15*x*x)*b/2 - 4*x**4*c
    return value, slope


def _tau_integrals(m, logs, n=_GAUSS, bits=_BITS):
    """Independent Gauss integration of the two new loops and log derivatives."""
    r2 = [m.exp(2*ell) for ell in logs]
    nodes, weights = m.gauss_quadrature(n, "legendre")
    sums = [[m.zero, m.zero] for _ in r2]
    for i in range(2, bits+1):
        a = m.mpf(2)**(-i)
        for node, weight in zip(nodes, weights):
            for center in (5, 7):
                left = a*(center+node)/4
                for z in (left, 1-left):
                    w = a*weight*(1-z)/4
                    for row, ratio in zip(sums, r2):
                        k = ratio*z*z/(1-z)
                        v = m.sqrt(1+4/k)
                        log = 2*m.asinh(m.sqrt(k)/2)
                        row[0] += w*(4/(3*k)-m.mpf(5)/9+(1-2/k)*v*log/3)
                        row[1] += w*(m.mpf(2)/3-4/k+8*log/(k*k*v))

    # Exact-arithmetic bounds per integral, including both discarded ends.
    delta, r = m.mpf(2)**(-bits), max(r2)
    cap = (m.log1p(9*r/(8*delta)) + m.pi/2)/3
    q = m.mpf(2)/5
    gauss = 2*max(1, 3*cap/2)*q**(2*n)/(1-q)
    low = 2*r*delta**3/45
    high = delta**2*max(m.mpf(1)/3, m.log1p(r/(4*delta))/6 + m.mpf(1)/12)
    return sums, gauss+low+high


def _inputs(m, electron, op):
    """Consume only the conditional branch, never a post-comparison row."""
    retained, f = electron["results"]["families"], op["family"]
    slots = retained["slots"]
    if (not op["passed"] or op["anomaly_input"] or op["measured_lepton_mass_input_to_projection"]
            or op["physical_anomaly"] is not None or retained["physical_poles"] is not None
            or tuple(retained["order"]) != ORDER or tuple(s["family"] for s in slots) != ORDER
            or [[s["k"], s["j"]] for s in slots] != f["slots"]
            or f["slots"] != [[0, 0], [5, 2], [9, 3]]):
        raise ValueError("expected the saved conditional charged family")
    t, u = map(m.mpf, (f["log_mu_e"], f["log_mu_tau"]))
    for key, slot, ell in (("mu_tau", slots[1], u), ("e_tau", slots[2], u-t)):
        lo, hi = map(m.mpf, slot["tree_weight_relative_to_tau"])
        if not (0 < lo <= m.mpf(f[key]) <= hi < 1 and abs(m.log(f[key])-ell) < m.mpf("1e-25")):
            raise ValueError("inconsistent charged tree ratio")
    if not (t > 0 > u and abs(m.log(f["mu_e"])-t) < m.mpf("1e-25")):
        raise ValueError("inconsistent muon/electron ratio")
    z = m.mpf(op["alpha_over_pi"])
    if not (op["calibration"]["source"] == "Rb2020"
            and abs(m.pi*z*m.mpf(op["calibration"]["value_decimal"])-1) < m.mpf("1e-25")):
        raise ValueError("changed charge calibration")
    return t, u, z


def _complete(m, op, t, u, z):
    """Check the saved coefficients and fill the missing entries."""
    old, saved = op["coefficients"], op["integrals"]
    universal = m.mpf(old["universal_two"])
    if not (universal < 0 and 0 < z < -1/(4*universal)):
        raise ValueError("outside the common monotone charge interval")
    logs = (t-u, -u)
    tau, err = _tau_integrals(m, logs)
    check = [_closed(m, ell) for ell in logs]
    gap = max(abs(a-b) for row, ref in zip(tau, check) for a, b in zip(row, ref))
    if not gap <= err < m.mpf("1e-18"):
        raise ArithmeticError("tau check against the unequal-mass closed form failed")

    # Keep both saved C2 values and muon derivatives. Only the electron
    # derivatives and the two tau loops were missing from Operation Muon.
    c = [universal+tau[0][0]+tau[1][0], m.mpf(old["C2_mu"]), m.mpf(old["C2_e"])]
    p, q = tau[0][1], tau[1][1]
    r, s = m.mpf(saved["D_mu_e"]), m.mpf(saved["D_mu_tau"])
    em, et = _closed(m, -t), _closed(m, u-t)
    h, j = em[1], et[1]
    old_err = m.mpf(op["quadrature"]["fine"]["total_per_integral"])
    if not (0 < old_err < m.mpf("1e-18")
            and abs(em[0]-m.mpf(saved["e_mu"])) <= old_err
            and abs(et[0]-m.mpf(saved["e_tau"])) <= old_err
            and all(abs(c[i]-universal-sum(m.mpf(saved[k]) for k in keys)) < m.mpf("1e-25")
                    for i, keys in ((1, ("mu_e", "mu_tau")), (2, ("e_mu", "e_tau"))))
            and all(abs(z*z*d-m.mpf(a)) < m.mpf("1e-30") for d, a in
                    zip((r, s), op["matching"]["log_ratio_weights_a"], strict=True))
            and all(0 < d < m.mpf(1)/3 for d in (p, q, r, s, h, j))
            and c[0] > c[1] > c[2] > universal):
        raise ValueError("incompatible conditional two-loop data")

    g = m.matrix([[p, -p-q], [r, s], [-h-j, j]])
    # Positive minors of the two log-ratio columns. Their sum equals
    # det d(C_tau-C_e, C_mu-C_e)/d(t,u).
    minors = [r*j+s*(h+j), h*(p+q)+j*q, p*s+r*(p+q)]
    return c, g, minors, tau, err, gap


def audit(electron, op):
    """Return one response for all three slots, leaving absolute masses open."""
    m = mp.clone()
    m.dps = 64
    t, u, z = _inputs(m, electron, op)
    c, g, minors, tau, err, gap = _complete(m, op, t, u, z)
    old = op["coefficients"]
    costs = g*m.matrix([[64, 8], [-35, -1]])
    det = sum(minors)
    weights = [d/det for d in minors]
    charge = [z/2+2*z*z*v for v in c]
    gain = sum(a*b for a, b in zip(weights, charge))
    if not (gain > 0 and max(abs(sum(weights[i]*g[i, k] for i in range(3)))
                             for k in range(2)) < m.mpf("1e-55")):
        raise ArithmeticError("inconsistent common-charge projection")
    ratio = (c[0]-c[2])/(c[1]-c[2])

    def fmt(v):
        return m.nstr(v, 18)

    def rows(matrix):
        return [[fmt(matrix[i, k]) for k in range(matrix.cols)] for i in range(3)]

    return {
        "status": "conditional", "order": list(ORDER),
        "assumptions": ["one canonical photon and local charged-lepton loops only",
                        "saved tree ratios as mass arguments", "through (alpha/pi)^2"],
        "log_ratios_t_u": [op["family"]["log_mu_e"], op["family"]["log_mu_tau"]],
        "alpha_over_pi": op["alpha_over_pi"], "calibration": op["calibration"]["source"],
        "tau_loops": {name: {"I": m.nstr(row[0], 25), "D": m.nstr(row[1], 25)}
                      for name, row in zip(("e", "mu"), tau)},
        "tau_quadrature": {"order": _GAUSS, "collar_power": _BITS, "decimal_precision": m.dps,
                           "truncation_per_integral": fmt(err), "C2_tau_truncation": fmt(2*err),
                           "max_gap_to_closed_value_or_slope": fmt(gap),
                           "includes_roundoff_or_physical_errors": False},
        "C2": [m.nstr(c[0], 25), old["C2_mu"], old["C2_e"]],
        "a_through_two_loops": [fmt(z/2+z*z*v) for v in c],
        "d_C2_d_t_u": rows(g), "d_C2_d_X_Y": rows(costs),
        "det_tau_e_mu_e_per_t_u": fmt(det), "det_tau_e_mu_e_per_X_Y": fmt(216*det),
        "ratio_tau_minus_e_over_mu_minus_e": fmt(ratio),
        "d_ratio_d_X_Y": [fmt((costs[0, k]-costs[2, k]-ratio*(costs[1, k]-costs[2, k]))
                              / (c[1]-c[2])) for k in range(2)],
        "d_a_d_log_alpha_X_Y": [[fmt(charge[i]), *[fmt(z*z*costs[i, k]) for k in range(2)]]
                                 for i in range(3)],
        "mass_blind_weights": list(map(fmt, weights)), "log_alpha_gain": fmt(gain),
        "conditional_rank": 3, "absolute_mass_visible": False,
        "unrestricted_transverse_terms_preserve_identification": False,
        "empirical_reference": None, "relative_error": None,
        "physical_poles": None, "physical_F2": None, "physical_prediction": False,
    }
