"""Virtual tilt and width work of an imposed differential on a held electric knot."""

from fractions import Fraction as Q
from math import comb, factorial

import sympy as sp


def _moment(p, n):
    """Integral of x^p / (1+x^2)^n divided by pi, x positive and p even."""
    if p < 0 or p % 2 or p >= 2*n-1:
        raise ValueError("need a convergent even radial moment")
    a, b = p//2, n-1-p//2
    return Q(factorial(2*a)*factorial(2*b),
             2*4**(n-1)*factorial(a)*factorial(b)*factorial(n-1))


def _with_charge(p, n):
    """Integral of F(x) x^p / (1+x^2)^n for odd p, by parts."""
    if p <= 0 or not p % 2 or p >= 2*n-1:
        raise ValueError("need a convergent odd cumulative-charge moment")
    a = (p-1)//2
    return sum((-1)**(a-i)*comb(a, i)*2*_moment(2, n-i+1)/(n-i-1)
               for i in range(a+1))


def _integrate(expr, x, f):
    """Exact integral divided by pi, with f = pi F."""
    num, den = sp.fraction(sp.cancel(expr))
    if num == 0:
        return Q(0)
    n = int(sp.degree(den, x))//2
    scale = int(den.subs(x, 0))
    if sp.expand(den-scale*(1+x*x)**n) != 0:
        raise ValueError("unexpected radial denominator")
    value = Q(0)
    for (power, count), coeff in sp.Poly(num, x, f).terms():
        if count > 1:
            raise ValueError("nonlinear charge moment did not cancel")
        rule = _with_charge if count else _moment
        value += Q(int(coeff), scale)*rule(power, n)
    return value


def _equal_width():
    """Rows pi*(C, dC/dy, d²C/dy²) at y = log(R/L) = 0, with L fixed."""
    x, f = sp.symbols("x f")
    d = 1+x*x

    def dilation(g):
        # y derivative on functions of exp(y)*x, evaluated at y=0.
        return x*sp.diff(g, x) + 4*x**3/d**2*sp.diff(g, f)

    # Both the shift profile and shell momentum are scaled by pi.
    v = f/x**3
    mechanical = 4*x**4*(x*x-5)/(3*d**4)
    field = 8*x*(1-x*x)/d**3
    partner = 4*x/d**2
    w, h = dilation(v), dilation(f)
    rows = {
        "knot_matter": [mechanical*g for g in (v, w, dilation(w))],
        "common_Maxwell": [sp.S.Zero, field*v*h, field*(2*w*h+v*dilation(h))],
        "partner_adjustment": [partner*g for g in (v*h, dilation(v*h), dilation(dilation(v*h)))],
    }
    return {key: [_integrate(g, x, f) for g in values] for key, values in rows.items()}


def _branch(row):
    """Positive parent amplitude. Only the added shift work is varied."""
    c, slope, second = row
    if not c or not slope:
        raise ArithmeticError("degenerate tilt or width response")
    best_cos = -1 if c > 0 else 1
    return {
        "pi_C_log_width_jet": list(map(str, row)),
        "preferred_cosine": best_cos,
        "pi_tilt_curvature_over_Omega_at_preferred": str(abs(c)),
        "pi_R_radial_force_over_Omega_at_preferred": str(-best_cos*slope),
        "pi_R2_radial_curvature_over_Omega_at_preferred": str(best_cos*(second-slope)),
        "width_stationary_at_equality": False,
    }


def audit(prior, flow):
    """Rotate the held spatial seed and its magnetic field in continuing electric contact."""
    contact = prior["results"]["electric_contact"]
    local = flow["results"]["local"]
    seed = local["seed"]
    if (prior["reference_action"] != flow["reference_action"]
            or not prior["persistent_electric_contact"]
            or contact["electrical_decoupling_assumed"]
            or not contact["common_electric_field_retained"]
            or contact["occupation_and_deficit_form_net_unit_charge"]):
        raise ValueError("expected one electric field with the opposite contact deficit")
    if (seed["mechanical_angular"] != "0"
            or seed["electromagnetic_angular_with_radial_E"] != "1/2"
            or seed["electrostatic_Dirac_state_resolved"]
            or seed["regular_normal_zero_current_reproduces_seed"]
            or local["aligned_packet"]["L_times_integral_F_squared_over_r_squared"] != "1/pi"):
        raise ValueError("expected the held local Hopf seed and its radial integral")

    rows = _equal_width()
    fixed = [a+b for a, b in zip(rows["knot_matter"], rows["common_Maxwell"])]
    canonical = [a+b for a, b in zip(fixed, rows["partner_adjustment"])]
    small = Q(4, 3)*Q(seed["electromagnetic_angular_with_radial_E"])
    large = 8  # 8 pi times the saved unit-width integral of F^2/x^2
    return {
        "status": "conditional",
        "assumptions": [
            "local held spatial Hopf spinor and co-rotated magnetic seed",
            "radial electric occupation and opposite deficit centered together, zero gap",
            "prescribed weak differential from independent aligned momentum, first order",
            "tilt relative to the parent axis at fixed parent width and amplitude",
        ],
        "work_convention": "H_shift=Omega*C(R/L)*cos(theta), Omega=2G S_parent/L^3 > 0",
        "derivative_order": ["value", "first_log_R", "second_log_R"],
        "pi_component_jets_at_R_equal_L": {k: list(map(str, v)) for k, v in rows.items()},
        "fixed_partner_mechanical": {
            **_branch(fixed),
            "lim_pi_C_small_R_over_L": str(small),
            "lim_pi_C_times_R_over_L_squared_large": str(large),
            "distinct_tilt_reversals_at_least": 2 if fixed[0] < 0 < min(small, large) else 0,
            "shift_term_negative_interior_minimum_below_equality": fixed[0] < 0 < fixed[1],
        },
        "fixed_partner_canonical": {
            **_branch(canonical),
            "C_positive_for_R_at_least_L": True,
        },
        "rigid_frame_change_relative_work": "0", "common_rotation_work": "0",
        "azimuthal_torque_about_parent_axis": "0",
        "normal_gap": "0", "common_electric_field_retained": True,
        "support_response_selected": False, "alignment_in_time_proved": False,
        "full_stability_proved": False, "physical_prediction": False,
        "empirical_reference": None, "relative_error": None,
    }
