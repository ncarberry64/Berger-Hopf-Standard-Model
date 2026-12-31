"""Conditional comparisons after solving the response, never select a branch here."""
from math import exp, log, sqrt

from .gap_metric import require


def geometry(modes):
    """Can the two lepton responses identify the operator? Use labels only."""
    def difference(k, j):
        return k*(k+2)-3*(k-2*j)**2-8*j*j

    require(modes["charged_lepton"] == [[0, 0], [5, 2], [9, 3]], "retained labels")
    return {sector: [difference(*pair) for pair in rows] for sector, rows in modes.items()}


def costs(family, eta):
    """Use internal labels for the historical alternative, never spatial winding."""
    require(family["slots"] == [[0, 0], [5, 2], [9, 3]], "historical slots")
    return [exp(-eta*((k-2*j)**2+j*j)) for k, j in reversed(family["slots"])]


def compare(weights, target):
    e, m, t = weights
    ratios = [e/t, m/t, m/e]
    return dict(ratios=ratios, relative_error=[a/b-1 for a, b in zip(ratios, target, strict=True)])


def audit(family, reference, eta, stationary, returns):
    """Compare the two normalized couplings and flight overlaps separately."""
    require(reference["inputs_to_projection"] is False, "comparison only")
    e, m = (float(reference[k]) for k in ("e_tau", "mu_tau"))
    target = [e, m, m/e]
    tree = [float(family["e_tau"]), float(family["mu_tau"]), 1.]
    cases = {}
    for name, labels, multiplier in [
        ("tree", ("e", "mu", "tau"), [1.]*3),
        ("historical", ("old_e", "old_mu", "tau"), costs(family, eta)),
    ]:
        weights = [a*b for a, b in zip(tree, multiplier)]
        rows = [stationary[k] for k in labels]
        needed = [e/weights[0], m/weights[1], 1.]
        # If p_i=y_i*C_i/(y_tau*C_tau), C_i<=1 implies C_tau<=1/max(needed).
        upper = [d/max(needed) for d in needed]
        probes = dict(alignment=[r["alignment"] for r in rows],
                      normalized=[r["normalized"] for r in rows])
        for i in (0, 1):
            probes["turn_"+str(1153+i)] = [returns[k]["flights"][i]["alignment"] for k in labels]
        responses = {}
        for key, gain in probes.items():
            shifted = [a*b for a, b in zip(weights, gain)]
            responses[key] = dict(**compare(shifted, target), gain=gain,
                                  relative_mu_e_change=gain[1]/gain[0]-1)
        cases[name] = dict(input=compare(weights, target), responses=responses,
                           required_relative_factors=needed,
                           alignment_upper_to_match=upper,
                           mismatch_lower_to_match=[sqrt(1/a**2-1) for a in upper],
                           all_stationary_floors_compatible=all(
                               r["alignment_floor"] <= b for r, b in zip(rows, upper)))
    le, lm = log(tree[0]/e), log(tree[1]/m)
    a, b = (4*le-9*lm)/27, (9*lm-le)/27
    require(abs(9*(a+b)-le)+abs(a+4*b-lm) < 1.e-15, "log projections")
    return dict(status="post-comparison diagnostics only", empirical_reference=target,
                order="electron/tau, muon/tau, muon/electron for ratios and errors",
                modes="electron, muon, tau for row quantities",
                required_log_suppression=[le, lm],
                q_squared_required=a, j_squared_required=b,
                relative_to_historical=[a/eta-1, b/eta-1],
                required_j_over_q=b/a,
                **cases, physical_prediction=False)


def scalar_channels(family, stationary, pole, reference):
    """Compare two computed channel shapes with the necessary interference.

    Only the shape of the UV Gram matrix is used. No finite spectral weight
    or conversion from the mechanical curvature to a propagator is posited.
    """
    kernel = pole["scalar_vertex_Gram_matrix"]
    require(pole["validation_passed"] and not kernel["measured_lepton_mass_used"]
            and kernel["positive_definite"] and kernel["field_basis"][:2] ==
            ["H_intrinsic", "H_HS_e"], "two independent scalar directions")
    y = float(family["yukawa"][0])
    e, m = float(family["e_tau"]), float(family["mu_tau"])
    g = kernel["Gram_matrix"]
    require(abs(g[0][0]/y**2-(1+e**2+m**2)) < 1.e-12 and
            abs(g[0][1]/y-(1+e+m)) < 1.e-12 and g[1][1] == 3., "scalar Gram trace")
    uv = g[0][1]/(y*g[1][1])
    weights = [stationary[k]["curvature"] for k in ("e", "mu", "tau")]
    require(min(weights) > 0, "positive returned stationary curvatures")
    center = sum(w*t for w, t in zip(weights, (e, m, 1.)))/sum(weights)
    pressure = stationary["mu"]["pressure_slope_norm"]/stationary["e"]["pressure_slope_norm"]
    # Inverse test only, after computing the two centers.
    de = e/float(reference["e_tau"])
    require(de > 1, "enhanced electron kinetic factor required")
    minimum = (sqrt(de)+e)/(sqrt(de)+1)
    return dict(status="conditional inverse-channel shape test on tree inputs",
                assumptions=["positive sums of inverses of the stated channel forms",
                             "nonnegative diagonal additions and gapped positive kinetic response",
                             "no conversion of a UV divergence into a measured kinetic term"],
                equal_trace_center=uv, returned_center=center,
                mu_e_pressure_derivative_ratio=pressure,
                tree_center_required_at_least_one_leg=minimum,
                equal_light_weights_tau_weight_floor=(2*minimum-e-m)/(1-minimum),
                relative_shortfall=1-max(center, uv)/minimum,
                empirical_reference="Operation Muon post-comparison electron/tau",
                physical_prediction=False)
