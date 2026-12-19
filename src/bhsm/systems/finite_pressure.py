"""Moving cap pressure and tip constraints. See docs/finite_pressure.md."""
from fractions import Fraction as Q
from math import cos, exp, pi, sin


def _require(ok, what):
    if not ok:
        raise ValueError(what)


def _display(value):
    return format(float(value), ".10g")


def cap(x, shape):
    """Spatial coefficients on an open cap. Stable material tail near the pole."""
    _require(0 <= x < pi/2, "open cap")
    c, s = cos(x), sin(x)
    rho = pi/2-x
    if rho < .2:
        # 2*rho - sin(2*rho), with cancellation of the linear term performed first.
        term = (2*rho)**3/6
        total = term
        for j in range(4, 22, 2):
            term *= -(2*rho)**2/(j*(j+1))
            total += term
        tail = total/pi
        F = 1-tail
    else:
        F = (2*x+sin(2*x))/pi
        tail = 1-F
    carrier = tail*(1+F)
    tau = 4*c*c/pi
    factor = exp(-4*shape*c*c/3)
    p = carrier*c*factor
    h = 8*F*c**3*factor/(pi*carrier)
    # derivative of h with respect to depth
    hx = (8*c**3*factor/(pi*carrier))*(tau*(1+F*F)/carrier
                                          +F*(8*shape*c*s/3-3*s/c))
    return p, 4/(factor*c)**2, F*F/carrier, h, hx


def local_terms(x, shape, R, CK, u, ux, v, d, face_speed=0):
    """Pressure, storage, outward endpoint term per orientation and bulk term.

    v and face_speed are conformal derivatives. Storage is differentiated in
    proper time. The source d is per depth in the proper Hamiltonian.
    """
    _require(R > 0 and CK > 0, "positive scales")
    p, potential, w, h, hx = cap(x, shape)
    m = CK*p*w*(ux**2+potential*u*u-v*v)
    stored = R*CK*p*w*u*v
    endpoint = CK*(p*w*u*(ux+face_speed*v)-h*u*u/2)
    bulk = CK*hx*u*u/2-w*u*d
    return m, stored, endpoint, bulk


def constants():
    """Rational uniform bounds, independent of a time discretization."""
    def round_value(z):
        a = 3675*z*z
        return a/(43264-a)-5

    lo, hi = Q(186, 1000), Q(187, 1000)
    _require(lo < round_value(Q("3.14159")) < round_value(Q("3.14160")) < hi,
             "round moment enclosure")
    floor = lo*Q(2, 3)*Q(1, 3)
    ymax = hi*Q(6, 5)*Q(4, 3)
    a = Q(13, 10)
    _require(floor > Q(1, 25) and 1+ymax < a, "angular pressure factors")
    integral = (163*a*a-198*a+249)/280
    bound = Q(225, 512)*Q(22, 7)*Q(3, 2)*integral
    _require(bound < 2, "driven field penalty")
    return {"A_lower": str(floor), "A_Y_upper": str(ymax), "B_upper": str(bound),
            "shape_interval": ["-9/40", "1/4"], "sharp_h_sign_threshold": "-9/40"}


def audit(prior, knot, electron):
    """Compare the new analytic inequality to the recorded stationary loads."""
    pressure = prior["results"]["pole_pressure"]
    normal = knot["results"]["parent_support"]["normal"]
    cap0 = electron["results"]["electron"]
    _require(pressure["full_pressure_closure"] is False and cap0["kinetic_control_KF5"] == 1
             and abs(Q(pressure["material_factor"])-Q(cap0["moment_per_trace"])) < Q("1e-12"),
             "archived stress normalization")
    rows = {}
    for name in ("e", "mu", "tau", "joint"):
        p, g = (pressure["rows"][name][key] for key in ("pressure_trace", "source_norm"))
        old = normal["rows"][name]
        _require(p == old["geometry_pressure"] and g == old["field_source_norm"],
                 "archived load mismatch")
        lower = Q(p)/25-Q(g)
        _require(lower > 0 and Q(g) > 0, "positive conditional pressure deficit")
        rows[name] = {
            "mean_trace_lower_control": p, "mean_gamma_upper_control": g,
            "minimum_mean_moment_if_storage_returns": _display(lower),
            "minimum_storage_rate_if_moment_zero": _display(lower),
            "necessary_gamma_factor_at_fixed_mean_trace_without_other_stress": _display(
                Q(p)/(25*Q(g))),
        }
    return {
        "status": "conditional analytic bounds, time-dependent metric and reciprocal radial wave",
        "assumptions": ["identity material labels, exponential axial metric, zero shift",
                        "positive radius and common kinetic coefficient, strain in stated interval",
                        "same projected probability and electric reading at every time",
                        "P_t and P_t+P_l nonnegative, proper-time averages bounded as stated",
                        "regular endpoints, smooth fields and matched interior flux"],
        "uniform_bounds": constants(), "rows": rows,
        "proper_time_lower_bound_on_moment_plus_storage_rate": "Pi/25-gamma",
        "cut_terms_cancel_on_reunion": True,
        "fixed_shape_regular_periodic_implies_zero_mean_D_per_channel": True,
        "periodic_motion_measured": False, "positive_missing_moment_at_control_means": True,
        "material_reaction_derived": False, "pressure_closed": False,
        "empirical_reference": None, "relative_error": None, "physical_prediction": False,
    }
