"""Compatibility of normal and angular derivatives along a finite width push.

The potential drop and turning point refer to the reversible, single-coordinate
comparison only. No new energy coefficient or mass is assigned by this test.
"""
from flint import acb, arb, ctx

from .gap_metric import fmt, require


def _integrand(x, analytic, d, mode):
    """Pole-regular expressions in the original depth. See docs/cycle_width.md."""
    pi = arb.pi()
    s, c = x.sin(), x.cos()
    H = c*c+d*d*s*s
    h = H.sqrt(analytic=analytic)
    F = 2*(x+s*c)/pi
    L = 1-F*F
    C = 15/(2*pi)
    if mode == "radius":
        return C*c*L*L*h
    if mode in ("width", "width_rate"):
        width = C*c*L*L*d*d*s*s/h
        return width if mode == "width" else width*(2-d*d*s*s/H)
    u = (d-1)*s*c/(c*c+d*s*s)
    if analytic and not abs(u) < 1:
        return acb("nan")
    y = x+u.atan()
    if mode == "transfer":
        return C*d*y*s*L*L*h
    T = H*y+d*s*c
    dT = 2*(d*d*s*s*y+d*s*c)
    if mode in ("tip", "tip_rate"):
        # Removable endpoint quotient L/c.
        Lc = (1+F)*2*(1/(pi/2-x).sinc()-s)/pi
        scale = C/2*d*s*h*Lc*Lc
        return scale*T if mode == "tip" else scale*(dT+T*(1+d*d*s*s/H))
    # Cancel the singular factors before taking a ball containing the pole.
    j, k = H/d, 2*(d-1/d)
    Lp = -8*F*c*c/pi
    gp = -s*L+c*Lp
    D = -32*c**3/pi**2+32*F*s/pi
    Dp = 224*c*c*s/pi**2+32*F*c/pi
    b0 = D*gp-(-2*s*D+c*Dp)*L
    P = s*(-2*c*L*L+2*c*c*D*L)+(c*L-s*Lp)*gp
    b1 = -2*P+2*s*c*L*L
    b2 = -2*s*s*c*L*gp-s*c*(c*c-s*s)*L*L
    Q = j*j*b0+j*k*b1+k*k*b2
    if mode == "normal":
        return C/2*T*j*Q
    dj, dk = d*s*s-c*c/d, 2*(d+1/d)
    dQ = 2*j*dj*b0+(dj*k+j*dk)*b1+2*k*dk*b2
    return C/2*((dT*j+T*dj)*Q+T*j*dQ)


def moments(d, tolerance="1e-17"):
    """Validated moments for d=exp(a), with rates taken in a."""
    require(d > 0, "positive dilation")
    pi = arb.pi()
    left, right = _normal_coefficients(pi)
    D = 2*(right*d*d-left/(d*d))
    dD = 4*(right*d*d+left/(d*d))
    tol = arb(tolerance)
    def integral(key):
        return acb.integral(lambda x, analytic: _integrand(x, analytic, d, key),
                            0, pi/2, abs_tol=tol, rel_tol=tol).real
    Z, b, db, a, da, J, dJ = map(integral, ("radius", "width", "width_rate", "tip",
                                           "tip_rate", "normal", "normal_rate"))
    B, A = b/Z, a/Z
    X = -A/J
    dX = X*(da/a-B-dJ/J)
    R = B+X*D
    dR = db/Z-B*B+dX*D+X*dD
    return dict(zeta=Z, tip=A, width=B, normal_tip=J, normal_width=D,
                ratio=X, ratio_rate=dX, residual=R, slope=dR)


def _normal_coefficients(pi):
    return (arb(1)/2+315/(16*pi**2)-291863/(5760*pi**4),
            arb(1)/2+15/(16*pi**2)-247973/(5760*pi**4))


def pressure(d, zeta):
    """First moment of angular thrust and saved dimensionless squared cost."""
    pi = arb.pi()
    left, right = _normal_coefficients(pi)
    N = arb(3)/4+25/pi**2-2695/(24*pi**4)+left*(1/d**2-1)+right*(d*d-1)
    moment = acb.integral(lambda x, analytic: _integrand(x, analytic, d, "transfer"),
                          0, pi/2, abs_tol=arb("1e-12"), rel_tol=arb("1e-12")).real
    return moment/zeta, N


def _brackets():
    """Certify monotonicity and an energy-level crossing by the mean value theorem."""
    step = arb(1)/400
    primitive = arb(0)
    for i in range(80):
        mid = -(i+arb("0.5"))*step
        bounds = moments((mid+arb(0, step/2)).exp(), "1e-6")
        require(bounds["slope"] > arb(".005") and bounds["ratio_rate"] > arb(".04")
                and bounds["normal_tip"] < 0 and bounds["normal_width"] < 0
                and bounds["width"] > 0, "finite width interval")
        center = moments(mid.exp(), "1e-8")
        # |(log W)'| <= 3, N decreases, X increases. See cycle_transfer.md.
        torque, N = pressure(mid.exp(), center["zeta"])
        X_high = center["ratio"]+step/2*bounds["ratio_rate"]
        N_high = N-step/2*bounds["normal_width"]
        require(torque*(-3*step/2).exp()-2*N_high*X_high > arb(".0027"),
                "unbalanced radial pressure over finite width range")
        # The constant midpoint slope integrates to zero in each symmetric cell.
        primitive -= step*center["residual"]+arb(0, bounds["slope"].rad()*step**2/4)
        if i == 31:
            # The minimum lies just to the right of -0.08.
            require(-arb(".00029") < primitive < -arb(".00028"), "inverse energy drop")
            # Convexity bounds any further drop by the tangent at -0.08.
            tangent = moments(arb("-.08").exp())["residual"]
            require(tangent < 0 and primitive+arb(".08")*tangent > -arb(".00030"),
                    "maximum reversible energy release")
        if i == 71:
            require(primitive < 0, "outer bracket of the inner turn")
        if i == 72:
            require(primitive > 0, "inner bracket of the inner turn")


def audit(recovery, restoration, induction, parent, finite):
    old = recovery["results"]["material"]
    require(old["incompatible_for_nonzero_trace"] and not old["normal_law_selected"]
            and not restoration["results"]["odd_contact"]["pole_stress_resolved"]
            and not finite["results"]["return"]["pointwise_parent_solved"],
            "unresolved normal law")
    with ctx.workprec(112):
        start = moments(arb(1))
        require(fmt(float(start["ratio"])) == old["normal_derivative_over_trace_needed_at_tip"]
                and fmt(float(start["residual"])) == old["width_derivative_over_trace_if_tip_regular"],
                "same normalized push and tip coefficient")
        require(start["width"] < arb(".107") and (arb(".107")/5).exp() < arb("1.022"),
                "ruler bound throughout excursion")
        _brackets()
        torque, N = pressure(arb(1), start["zeta"])
        require(arb(".02028") < torque-2*N*start["ratio"] < arb(".02030"),
                "launch pressure deficit")
        lo, hi = arb(".92344634849636"), arb(".92344634849639")
        require(moments(lo, "1e-19")["residual"] < 0 < moments(hi, "1e-19")["residual"],
                "stationary width bracket")
        root = moments(arb(".923446348496375", "2e-14"), "1e-9")
        require(arb(".07313579") < root["slope"] < arb(".07313581")
                and arb(".02136099") < root["ratio"] < arb(".02136101"),
                "restoring derivative along the necessary ratio")
        require(start["zeta"]/root["zeta"] > 1+arb(1)/128
                and start["zeta"]/moments(arb("-.18").exp())["zeta"] > arb("1.0167")
                and start["zeta"]/moments(arb("-.1825").exp())["zeta"] < arb("1.017"),
                "angular ruler excursion at fixed parent radius")
    return {
        "scope": "finite push of the dressed reading on fixed identity material",
        "assumptions": ["identity material with the probability per label changed by the width push",
                        "only angular ruler and squared normal cost contribute to profile work",
                        "regular independent local stresses, positive angular pressure",
                        "turning comparison at fixed other coordinates with reversible width energy"],
        "log_width_interval": ["-0.2", "0"],
        "stationary_dilation_open": ["0.92344634849636", "0.92344634849639"],
        "required_ratio_at_stationary_width_open": ["0.02136099", "0.02136101"],
        "normalized_stiffness_at_stationary_width_open": ["0.07313579", "0.07313581"],
        "normalized_derivative_slope_above": "0.005",
        "reversible_inner_turn_log_width_open": ["-0.1825", "-0.18"],
        "fixed_parent_angular_radius_ratio_at_inner_turn_open": ["1.0167", "1.017"],
        "inverse_zeta_ratio_below_on_log_width_interval": "1.022",
        "round_pressure": {
            "assumes": ["zero tip traction, no external momentum source, projected angular trace",
                        "normalized label stress plus explicit inverse-square radial scaling of N"],
            "extra_radial_pressure_over_trace_at_release_open": ["0.02028", "0.02030"],
            "extra_time_integrated_radial_pressure_over_integrated_trace_above": "0.0027",
            "reversible_energy_release_over_peak_trace_below": "0.00030",
            "if_only_extra_term_is_reversible_width_kinetic_pressure": {
                "required_max_log_inertia_sensitivity_times_peak_to_mean_trace_exceeds": "9",
                "assumes_no_change_in_projected_angular_load_or_exchange": True,
            },
            "periodic_momentum_from_these_terms_alone": False,
            "direct_radial_scaling_derived_from_parent": False,
        },
        "fits_original_radius_comparison_with_parent_fixed": False,
        "energy_law_derived_from_parent": False, "inertia_selected": False,
        "full_cycle_proved": False, "pointwise_material_balance_proved": False,
        "physical_prediction": False, "empirical_reference": None, "relative_error": None,
    }
