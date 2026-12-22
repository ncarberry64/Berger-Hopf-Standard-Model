"""Exact equilibrium derivatives and a transfer of the saved lepton bounds."""
from fractions import Fraction as Q

import sympy as sp

from . import stress_gravity
from .phase_bounds import Ball, check

# Local Taylor coordinates. u = p_parallel^2/2 on a reflection-even rest slice.
eps, field, u, phi = SOURCES = sp.symbols("eps B u phi")


def jet(form, hidden=()):
    """Eliminate stationary coordinates from a rational Taylor polynomial at zero.

    The input must include the constant through cubic orders. Constraints may be
    included via centered multipliers. No stability or existence test is implied.
    """
    hidden = tuple(hidden)
    variables = hidden + SOURCES
    check(len(set(variables)) == len(variables)
          and all(isinstance(x, sp.Symbol) for x in variables), "coordinate collision")
    check(isinstance(form, (int, Q, sp.Expr)), "expect an exact Taylor expression")
    form = sp.sympify(form)
    check(not form.has(sp.Float) and form.free_symbols <= set(variables)
          and form.is_polynomial(*variables), "use a rational polynomial in the declared variables")
    poly = sp.Poly(form, *variables, domain="QQ")
    form = sp.Add(*(c*sp.prod(x**n for x, n in zip(variables, powers, strict=True))
                    for powers, c in poly.terms() if sum(powers) <= 3))
    if not hidden:
        return sp.expand(form)
    zero = dict.fromkeys(variables, 0)
    grad = sp.Matrix([form.diff(x) for x in hidden])
    check(grad.subs(zero).is_zero_matrix, "base must be stationary")
    hessian = grad.jacobian(hidden).subs(zero)
    mixed = grad.jacobian(SOURCES).subs(zero)
    check(hessian.det() != 0, "reduce the stationary nullspace first")
    motion = hessian.LUsolve(-mixed)
    check(hessian*motion == -mixed, "failed stationary tangent")
    tangents = motion*sp.Matrix(SOURCES)
    # Stationarity cancels all higher hidden motions through degree three.
    return sp.expand(form.xreplace(dict(zip(hidden, tangents, strict=True))))


def readout(matched):
    """Read one reduced excitation-minus-parent jet in fixed local units."""
    reduced = jet(matched)
    zero = dict.fromkeys(SOURCES, 0)

    def d(*coordinates):
        return (reduced.diff(*coordinates) if coordinates else reduced).subs(zero)

    check(d() > 0 and d(u) > 0, "positive matched rest energy and curvature required")
    inertia = 1/d(u)
    first = {"rest": d(eps), "moment": -d(field, eps), "inertia": -inertia**2*d(u, eps),
             "weight": d(phi, eps)}
    magnetic = {"rest": d(field, eps), "weight": d(phi, field, eps),
                "inertia": 2*inertia**3*d(u, field)*d(u, eps) - inertia**2*d(u, field, eps)}
    # For each independently differentiated quantity store the coefficients of B, B^2.
    shifts = {
        "rest": (d(field), d(field, field)/2),
        "inertia": (-inertia**2*d(u, field),
                    inertia**3*d(u, field)**2-inertia**2*d(u, field, field)/2),
        "weight": (d(phi, field), d(phi, field, field)/2),
    }
    checks = {"inertia_minus_rest": first["inertia"]-first["rest"],
              "weight_minus_rest": first["weight"]-first["rest"],
              "inertia_B_plus_moment": magnetic["inertia"]+first["moment"],
              "weight_B_plus_moment": magnetic["weight"]+first["moment"]}
    return {
        "at_origin": {"rest": d(), "moment": -d(field), "inertia": inertia, "weight": d(phi)},
        "environment_change": first, "field_and_environment_change": magnetic,
        "closure_residuals_on_changes": checks,
        "linear_in_field": {name: pair[0] for name, pair in shifts.items()},
        "quadratic_in_field": {name: pair[1] for name, pair in shifts.items()},
    }


def _control():
    # Dimensionless Taylor data for a reversible single-mode control only.
    x = sp.Symbol("x")
    mass = 1 + eps + (x-eps)**2/4 - (1-x)*field
    reciprocal = 1 - (mass-1) + (mass-1)**2
    form = (1+phi)*(mass + u*reciprocal)
    returned = jet(form, [x])
    check(returned == jet(form.subs(x, eps-2*field)), "direct elimination disagrees")
    base = readout(returned)
    check(not any(base["closure_residuals_on_changes"].values()), "closed control")
    # Same hidden equation and rest row. Independent local terms are visible.
    opened = readout(returned + eps*(2*u - 3*field + 4*phi))
    check(opened["at_origin"] == base["at_origin"]
          and opened["environment_change"]["rest"] == base["environment_change"]["rest"],
          "changed reference")
    return {key: {name: {k: str(v) for k, v in group.items()} for name, group in case.items()}
            for key, case in (("closed", base), ("independent_contacts", opened))}


def _matmul(a, b):
    return [[sum(x*y for x, y in zip(row, col, strict=True))
             for col in zip(*b, strict=True)] for row in a]


def _endpoints(matrix):
    return [[[str(v.lo), str(v.hi)] for v in row] for row in matrix]


def transfer(saved, local):
    """Two relative directions, no absolute mass, measured moment or new fit."""
    lepton = saved["lepton"]
    check(local["rows"] == ["mu/e", "mu/tau"] and lepton["order"] == ["tau", "mu", "e"],
          "changed lepton order")
    h = [list(map(Q, row)) for row in local["log_inertia_ratios"]]
    check(h == [saved["mass_magnetic"][key] for key in ("d_t", "d_u")], "different variation")
    det_h = h[0][0]*h[1][1]-h[0][1]*h[1][0]
    check(det_h > 0, "expected oriented independent directions")
    weights = lepton["log_ratio_weight_bounds"]

    def w(i, j):
        interval = Ball(*weights[i+"_over_"+j])
        check(interval.lo > 0, "missing positive lower bound")
        return interval

    a, b = w("mu", "e"), w("mu", "tau")
    c, d = w("e", "mu"), w("e", "tau")
    e, f = w("tau", "e"), w("tau", "mu")
    # Subtract coefficient changes in exactly the same order as the log ratios.
    relative = [[a+c+d, b-d], [a-e, b+e+f]]
    (aa, ab), (ba, bb) = relative
    determinant = aa*bb-ab*ba
    check(determinant.lo > 0, "insufficient for inversion")
    inv_h = [[h[1][1]/det_h, -h[0][1]/det_h], [-h[1][0]/det_h, h[0][0]/det_h]]
    inv_rel = [[bb/determinant, -ab/determinant], [-ba/determinant, aa/determinant]]
    inverse = _matmul(inv_h, inv_rel)
    bound = max(sum(max(abs(x.lo), abs(x.hi)) for x in row) for row in inverse)
    return {
        "scope": "closed local rest shell, common lapse and charge, isolated two-loop lepton bubble",
        "contrasts": ["mu minus e", "mu minus tau"],
        "log_rest_inertia_and_passive_weight_ratios": local["log_inertia_ratios"],
        "relative_C2_per_log_weight_contrast": _endpoints(relative),
        "relative_C2_per_geometry": _endpoints(_matmul(relative, h)),
        "determinant_geometry_to_relative_C2": (determinant*det_h).decimal(14),
        "geometry_per_relative_C2": _endpoints(inverse),
        "inverse_infinity_norm_upper": str(bound),
        "arbitrary_extra_transverse_response_identifies_geometry": False,
        "physical_weight": None, "physical_moment": None,
    }


def _crosscheck(closed, binding):
    """Read both field parities from one jet, then compare a complete static source."""
    b = Q(binding["local_field"])
    target = list(map(Q, binding["work_odd_even"]))
    k0 = (0, 0, 0)
    rays = [(1, 0, 0), (0, 1, 0), (0, 0, 1)]
    output = {}
    for index, coeff in enumerate(("linear_in_field", "quadratic_in_field")):
        rest, inertia, weight = (Q(closed[coeff][name])*b**(index+1)
                                 for name in ("rest", "inertia", "weight"))
        boost, clock, null = stress_gravity.source_rows(k0, rest, (k0,)*3, rays)
        check(all(boost[i][j] == (inertia if i == j else 0) for i in range(3) for j in range(3))
              and weight == clock == rest == target[index] and null == (rest,)*3,
              "inconsistent stationary, work, boost or gravitational projections")
        output[coeff] = str(rest)
    return output


def audit(saved, poles, binding):
    cases = _control()
    return {
        "stationary_controls": cases,
        "common_reversal_shifts_for_complete_control": _crosscheck(cases["closed"], binding),
        "closed_transfer": transfer(saved, poles["conditional_local"]),
        "same_physical_state_supplied": False,
        "missing": ["joint stationary or causal physical branch and matched parent",
                    "map from a carrier variation to the normalized source derivatives",
                    "calibrated spin and transverse current, complete stress and metric law"],
    }
