"""One shared stationary energy affine in the retained Yukawa coordinate.

All inequalities are rational on the saved decimal records. No action
coefficient or interpolating function is estimated from the comparison.
"""
from fractions import Fraction as Q


def _check(condition, message):
    if not condition:
        raise ValueError(message)


def triplet(abscissae, energies):
    """Secants and concavity deficit. A positive deficit rules out concavity."""
    x0, x1, x2 = map(Q, abscissae)
    y0, y1, y2 = map(Q, energies)
    _check(x0 < x1 < x2, "three increasing coordinates required")
    t = (x1-x0)/(x2-x0)
    left, right = (y1-y0)/(x1-x0), (y2-y1)/(x2-x1)
    gap = (1-t)*y0+t*y2-y1
    curvature = 2*(right-left)/(x2-x0)
    _check(2*gap == curvature*(x1-x0)*(x2-x1), "secant identity")
    return {
        "right_weight": t, "left_secant": left, "right_secant": right,
        "chord_minus_middle": gap, "required_second_derivative_somewhere": curvature,
    }


def _fmt(value):
    return format(float(value), ".13g")


def _comparison(points, values, reference):
    """Middle ordinate supplied by the endpoint chord, before comparison."""
    row = triplet(points, values)
    gap = row["chord_minus_middle"]
    _check(reference > 0 and gap > 0, "archived concavity obstruction changed")
    return {
        **{key: _fmt(x) for key, x in row.items()},
        "reference_middle_over_tau": _fmt(reference),
        "minimum_total_middle_with_other_values_held": _fmt(reference+gap),
        "relative_error_lower_bound_at_fixed_endpoints": _fmt(gap/reference),
        "status": "excluded in the stated concave class at the supplied endpoints",
    }


def _case(a, b, e, m, photon_e, photon_mu):
    # Subtract the explicit additive term once, including in the auxiliary
    # zero test, where the extrapolation of y log y tends to zero.
    E, M = e-photon_e, m-photon_mu
    _check(0 < E < M < 1, "positive ordered residual energies required")
    return {
        "e_mu_tau": _comparison((a, b, 1), (E, M, 1), m),
        "zero_e_mu_if_nonnegative_extension": _comparison((0, a, b), (0, E, M), e),
        "zero_intercept_ceiling_from_e_mu_alone": _fmt((b*E-a*M)/(b-a)),
        "zero_intercept_ceiling_from_mu_tau_alone": _fmt((M-b)/(1-b)),
    }


def audit(electron, op):
    """Compare frozen family coordinates with archived endpoint ratios only."""
    rows = electron["results"]["families"]["slots"]
    f = op["family"]
    ref = op["post_comparison"]
    _check([r["family"] for r in rows] == ["tau", "mu", "e"] and
           [[r["k"], r["j"]] for r in rows] == f["slots"], "common retained slots")
    _check(op["passed"] and not op["anomaly_input"] and
           not op["measured_lepton_mass_input_to_projection"] and
           not ref["inputs_to_projection"] and op["physical_anomaly"] is None and
           op["physical_g_mu"] is None, "comparison must be separate from projection")
    a, b = Q(f["e_tau"]), Q(f["mu_tau"])
    for row, y in zip(rows, (1, b, a), strict=True):
        lo, hi = map(Q, row["tree_weight_relative_to_tau"])
        _check(lo <= y <= hi, "tree coordinate outside saved interval")
    _check(0 < a < b < 1, "ordered tree coordinates")
    # Operation Muon used t=log(mu/e), u=log(mu/tau).
    dt, du = map(Q, op["matching"]["one_loop_log_ratio_shifts"])
    c = 3*Q(op["alpha_over_pi"])/2
    _check(0 < c < 1 and dt < 0 < du and
           abs(dt+c*Q(f["log_mu_e"])) < Q(1, 10**25) and
           abs(du+c*Q(f["log_mu_tau"])) < Q(1, 10**25),
           "same-scale one-photon shifts")
    pe, pm = a*(du-dt), b*du
    delta = -triplet((a, b, 1), (pe, pm, 0))["chord_minus_middle"]
    delta0 = -triplet((0, a, b), (0, pe, pm))["chord_minus_middle"]
    _check(delta > 0 and delta0 > 0, "photon must increase both deficits")
    e, m = Q(ref["e_tau"]), Q(ref["mu_tau"])
    _check(0 < e < m < 1, "ordered comparison ratios")
    return {
        "status": "conditional finite-difference exclusion on archived ratios",
        "assumptions": [
            "one positive normalization, y = Y/Y_tau, F = energy/M_tau",
            "common domain with energy affine in y before minimization",
            "global minimum or one stable smooth minimizing branch spanning all slots",
            "only the zero-e-mu test assumes nonnegative continuation to zero",
            "optional frozen photon term uses first-order ratio shifts once",
        ],
        "tree_coordinates_e_mu_tau": [_fmt(v) for v in (a, b, 1)],
        "reference_e_mu_tau": [_fmt(v) for v in (e, m, 1)],
        "without_explicit_photon": _case(a, b, e, m, 0, 0),
        "photon_at_tree": {
            "conversion_coefficient": _fmt(c),
            "shifts_e_mu_tau_per_unit_amplitude": [_fmt(v) for v in (pe, pm, 0)],
            "extra_muon_deficit_per_unit_amplitude": _fmt(delta),
            "extra_electron_deficit_per_unit_amplitude_at_zero": _fmt(delta0),
            "unit_amplitude_control": _case(a, b, e, m, pe, pm),
            "positive_amplitude_repairs_concavity": False,
        },
        "physical_prediction": False, "physical_poles_computed": False,
        "zero_continuation_derived": False, "new_family_law_selected": False,
    }
