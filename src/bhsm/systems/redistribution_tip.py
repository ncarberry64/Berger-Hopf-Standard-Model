"""Nonround paths of the folded material. See docs/redistribution_tip.md."""
from fractions import Fraction as Q
from math import hypot, isfinite, pi, sqrt

from .gap_metric import fmt, require
from .parent_excited import K
from .recovery_scalar import launch


def launch_response(mu, s, W, L, X, Y, Z, *, effective=False, relax=False):
    """Launch energy and derivative along (δX,δY,δZ)=(1,1,1) at fixed L.

    Direct angular projection reads Z. Effective continuation uses sqrt(XY).
    Fix the round displacement or minimize over it subject to both Gauss laws.
    """
    require(all(isfinite(v) and v > 0 for v in (L, X, Y, Z)) and
            Z <= sqrt(X*Y)*(1+1e-14), "positive compatible angular moments")
    row = launch(mu, s, W)
    p = (1+s)/2
    x1, x2 = (k/hypot(k, mu) for k in K)
    lo, hi = 4*p*x1, 4*(1-p)*x2
    U, J = row["longitudinal"], row["scalar_kinetic"]
    z = sqrt(X*Y) if effective else Z
    dz = (X+Y)/(2*z) if effective else 1.
    spin = lo*(Y+X/2)+hi*(2*z+X/2)
    ds = 1.5*lo+(2*dz+.5)*hi
    scalar = J*X*Y**2/L**2
    dj = J*Y*(2*X+Y)/L**2
    if relax:
        electric = 3*U*X*Y/(2*X+Y)
        de = U*(1+2*((X-Y)/(2*X+Y))**2)
    else:
        electric = U*(X+2*Y)/3
        de = U
    return dict(energy=spin+4*mu*row["z"]*L+electric+scalar,
                spin=ds, neutral=de, scalar=dj, derivative=ds+de+dj)


def launch_floor(mu, s_limit):
    """Rational bound uniform over |s| <= s_limit and compatible positive rulers."""
    require(0 < mu <= Q(".000446") and 0 <= s_limit <= Q(".000061"),
            "launch interval for the bound")
    x1, x2 = (1-mu**2/(2*Q(k)**2) for k in K)
    require(5*x2 > 3*x1, "decreasing lower affine bound")
    spin = 3*x1*(1+s_limit)+5*x2*(1-s_limit)
    field = (1+x1*x2)*(1-s_limit**2)/(90*Q(22, 7)**2)
    return spin+field


def label_tip(b, t, P8, C, *, alpha=0., normal=0.):
    """Local coefficients with g(F) held fixed, after global moment removal.

    b, t are the leading slopes in f and tau. P8 multiplies rho^8 in P,
    alpha is the first relative correction in sqrt(P), normal is kappa0*chi.
    C multiplies 1/rho in the angular probability derivative.
    """
    require(min(b, t, P8) > 0 and all(isfinite(v) for v in (b, t, P8, C, alpha, normal)),
            "simple collapse and finite leading data")
    q3 = -24*P8*normal/t
    q4 = P8*(C-56*normal*alpha)/t
    return dict(q3=q3, q4=q4, fifth=-t*q3/(2*b), sixth=-2*t*q4/(5*b))


def carrier_split(b, P8, C):
    """Sixth-order coefficients for either smooth historical material weight."""
    require(min(b, P8) > 0 and all(isfinite(v) for v in (b, P8, C)), "carrier coefficients")
    direct = 2*P8*C/b
    return dict(direct=direct, adjoint=-6*direct/5)


def audit(cycle, recovery, restoration, induction, parent, finite):
    previous = cycle["results"]["moving_material"]
    scalar = recovery["results"]["scalar"]
    shape = restoration["results"]["shape_response"]["undisturbed_response_per_gamma"]
    mu = Q(induction["mu0"])
    W = float(scalar["W_over_R0"])
    center = launch_response(float(mu), 0., W, 1., 1., 1., 1.)
    zeta = float(finite["results"]["return"]["zeta"])
    require(parent["results"]["antipodal"]["launch_momentum_density_zero"] and
            fmt(center["derivative"]) == scalar["equal_weights"]["trace"] and
            fmt(center["neutral"]) == scalar["equal_weights"]["longitudinal"] and
            fmt(4*K[1]/hypot(K[1], float(mu))) == shape["invariant_pressure_strength"],
            "same antipodal state, shear and two neutral fields")
    limit = Q(".000061")
    require(all(abs(Q(row["s_at_launch"])) < limit for row in scalar["edges"].values())
            and launch_floor(mu, limit) > Q("8.00212"), "positive launch load")
    t = 4/pi
    P8 = 5*t**3/6
    unit = label_tip(.5, t, P8, 1/zeta)["sixth"]
    split = carrier_split(.5, P8, 1/zeta)
    require(abs(unit-float(previous["force_gradient_sixth_per_trace_at_identity"])) < 2e-9
            and abs(sum(split.values())-unit) < 1e-13, "round reduction and carrier variation")
    return {
        "scope": "necessary local material equation on smooth reflected axial caps at launch",
        "assumptions": [
            "regular simple collapse, positive lapse, smooth moving join and fixed material endpoints",
            "same two charged levels at fixed canonical data with one intrinsic neutral sector",
            "angular projection with the common effective scalar and electric metric",
            "localized join, odd rotation and dressed normal cost with smooth even leading coefficients",
        ],
        "source": {
            "direct_high_inverse_length": "Z = mean(n/a)",
            "effective_high_inverse_length": "sqrt(XY)",
            "equal_only_for_constant_c_over_a": True,
            "absolute_s_at_most": ".000061",
            "angular_coefficient_times_B0_over_n0_above": "8.00212",
            "round_equal_weights": {k: fmt(v) for k, v in center.items() if k != "energy"},
        },
        "sixth_gradient_over_P8_C_over_b": "-2/5",
        "direct_part_over_P8_C_over_b": "2",
        "carrier_part_over_P8_C_over_b": "-12/5",
        "smooth_geometry_alone_sufficient": False,
        "tied_label_required_56_kappa0_chi_alpha_over_C": "1",
        "modified_label_derived": False,
        "independent_normal_state_excluded": False,
        "parent_solved": False, "physical_prediction": False,
        "empirical_reference": None, "relative_error": None,
    }
