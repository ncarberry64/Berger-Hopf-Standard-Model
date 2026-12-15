"""Cross-sector eliminations on the saved family, stress and energy conventions."""
from fractions import Fraction as Q

from .matter import static_boost
from .observable_response import recover
from .phase_bounds import val


def family_audit(baseline, archive):
    """Eliminate both common coefficients from the log of each bare overlap."""
    slots = baseline["family"]["modes"]
    rows = []
    for sector in ("charged_lepton", "up", "down"):
        heavy, *rest = slots[sector]
        if heavy != [0, 0] or len(rest) != 2:
            raise ValueError("family origin or order")
        rows.extend([[k*(k+2), (k-2*j)**2] for k, j in rest])
    # Use up light and down middle as coordinates, never as measured inputs.
    out = recover([rows[3], rows[4]], [0, 0], rows)
    if out["rank"] != 2 or any(r["value"] is None for r in out["individual"]):
        raise ValueError("independent cost directions required")
    weights = [r["equation_weights"] for r in out["determined_basis"]]
    # Relaxing to two arbitrary real exponent shifts can only help the candidate.
    # Test the archived rule downstream. No coefficient is fed back into the model.
    if archive["dressing_rule"] != {"affects_only": "c/t", "factor": 0.5, "status": "CANDIDATE"}:
        raise ValueError("different legacy candidate")
    contrast = [0, 104, 438, -261, 0, 0]
    if any(sum(k*r[i] for k, r in zip(contrast, rows)) for i in range(2)):
        raise ValueError("cost contrast does not cancel both geometric directions")
    lower = Q(contrast[2], sum(map(abs, contrast)))
    witness = [Q(-1, 132), Q(1, 44)]
    error = [a*witness[0]+b*witness[1]-int(i == 2) for i, (a,b) in enumerate(rows)]
    if max(map(abs, error)) != lower:
        raise ArithmeticError("matching upper bound lost")
    return {
        "order": ["mu/tau", "e/tau", "c/t", "u/t", "s/b", "d/b"],
        "cost_rows": rows, "free_common_coefficients": 2,
        "log_weights_on_u_t_and_s_b": weights, "independent_checks": len(rows)-out["rank"],
        "candidate_only": {
            "unit": "log(2) of inverse ratio change", "dual_contrast": contrast,
            "sharp_minimum_max_absolute_log_error": str(lower),
            "unrestricted_linear_witness": list(map(str, witness)),
            "signed_errors": list(map(str, error)),
        },
        "assumptions": "same two geometry coefficients for all bare weights, fixed assignments",
        "physical_mass_prediction": False, "empirical_reference": None,
    }


def mass_magnetic_join(family, lepton):
    """Which changes of common bare costs are invisible in a magnetic projection?"""
    if (family["order"] != ["mu/tau", "e/tau", "c/t", "u/t", "s/b", "d/b"]
            or lepton["order"] != ["tau", "mu", "e"]
            or lepton["physical_poles"] is not None):
        raise ValueError("incompatible family assignment or observable")
    mu, e, _, _, strange, _ = family["cost_rows"]
    # t = log(mu/e), u = log(mu/tau). Let -log(r)=A*x+B*y.
    t = [b-a for a, b in zip(mu, e)]
    u = [-a for a in mu]
    invariant = [-a-8*b for a,b in zip(t, u)]
    if invariant != [216, 0] or strange != [48, 0] or (t[1],u[1]) != (8,-1):
        raise ValueError("changed geometric generator")
    weights = lepton["log_ratio_weight_bounds"]
    lo, hi = map(Q, weights["mu_over_e"])
    low, high = map(Q, weights["mu_over_tau"])
    if not (0 < lo <= hi and 0 < low <= high):
        raise ValueError("invalid projected response")
    coeff = [(a*lo + b*high, a*hi + b*low) for a,b in zip(t,u)]
    gain = coeff[1][0]
    if gain <= 0 or gain != Q(lepton["muon_C2_slope_lower_on_8_minus_1"]):
        raise ArithmeticError("mass direction is unresolved")
    return {
        "status": "differential of the conditional local two-loop coefficient",
        "directions": ["common coefficient of k(k+2)", "common coefficient of (k-2j)^2"],
        "d_t": t, "d_u": u, "d_R": invariant,
        "d_R_over_d_negative_log_s_over_b_on_common_family": "9/2",
        "muon_C2_row_bounds": [list(map(str, w)) for w in coeff],
        "determinant_lower_R_C2": str(invariant[0]*gain),
        "unseen_y_per_unit_C2_uncertainty_at_fixed_R_upper": str(1/gain),
        "independent_transverse_contribution_allowed": "y no longer identifiable from R and C2 alone",
        "physical_moment": None, "empirical_reference": None,
    }


def cell_release(probes, deformation, *, volume, density_rate, net_in):
    """Test identifiability of R in R+F=V rho_dot+B:D for a homogeneous cell.

    Each probe is (direction, response) giving n^T B n, using the *same*
    instantaneous tensor B=E I+integrated stress. D is the symmetric expansion
    rate. All units, frame, stress content, boundary and clock must match.
    """
    if val(volume) <= 0:
        raise ValueError("positive volume required")
    d = tuple(tuple(map(val, row)) for row in deformation)
    if len(d) != 3 or any(len(row) != 3 for row in d) or d != tuple(zip(*d)):
        raise ValueError("symmetric three-axis deformation required")
    a, b = [], []
    for direction, value in probes:
        x, y, z = map(val, direction)
        if x*x+y*y+z*z == 0:
            raise ValueError("zero probe")
        a.append([x*x, y*y, z*z, 2*x*y, 2*x*z, 2*y*z, 0])
        b.append(val(value))
    # Last unknown is internal release. The other six store the symmetric B.
    a.append([-d[0][0], -d[1][1], -d[2][2], -2*d[0][1], -2*d[0][2], -2*d[1][2], 1])
    b.append(val(volume)*val(density_rate)-val(net_in))
    return recover(a, b, [[0, 0, 0, 0, 0, 0, 1]])


def cell_audit(baseline):
    """Reuse the cycle.controls cell and cross-check against a different readout."""
    # Same saved test fixture, c=1. E=V*rho=6 and Sigma=p V I=2 I.
    archived = baseline["cycle"]["expanding_cell"]
    axes = [(1,0,0), (0,1,0), (0,0,1)]
    boost = static_boost(6, [[2*x for x in axis] for axis in axes])
    measured = [(n, boost[i][i]) for i,n in enumerate(axes)]
    # tr(D) = Vdot / V = 1/2. An off-diagonal entry leaves that unchanged.
    d = [[Q(x, 6) for x in axis] for axis in axes]
    args = dict(volume=2, density_rate=0, net_in=1)
    isotropic = cell_release(measured, d, **args)
    d[0][1] = d[1][0] = Q(1, 4)
    shear = cell_release(measured, d, **args)
    extra = cell_release(measured+[((1,1,0), 20)], d, **args)
    if (isotropic["individual"][0]["value"] != archived["net_release_required"]
            or shear["individual"][0]["value"] is not None
            or extra["individual"][0]["value"] != "4"):
        raise ArithmeticError("stress or source accounting changed")
    return {"status": "conditional instantaneous homogeneous work balance",
            "order": ["Bxx", "Byy", "Bzz", "Bxy", "Bxz", "Byz", "release"],
            "isotropic": isotropic, "same_trace_with_shear": shear,
            "shear_plus_diagonal_probe": extra, "global_epoch": None,
            "physical_prediction": False, "empirical_reference": None}
