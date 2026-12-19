"""Continuing surface flow, reciprocal field return and displacement on a round parent."""
from fractions import Fraction as Q
from math import pi

import numpy as np
from numpy.polynomial.legendre import Legendre, leggauss

from .gap_metric import fmt, require


def differential(flow):
    """Keep the prescribed canonical background before introducing the electric profile."""
    old = flow["results"]["twist"]
    p, fields = old["controls"], old["response"]
    q, S, Z, r, kappa = (float(p[n]) for n in ("q", "spin", "Z", "R", "kappa"))
    lam = float(fields["lambda"])
    background = -3*kappa*S/(4*pi*r**3)
    residual = float(fields["equatorial_twist_derivative"])/background
    lower = 4/(4+lam)
    require(S != 0 and q != 0 and Z > 0 and lam > 0 and lower < residual < 1
            and abs(residual-float(fields["equatorial_angular"])/S) < 2.e-14,
            "inconsistent differential")
    return {
        "scope": "stationary axial comparison, fixed canonical source with and without charge",
        "source_scale_is_control": True,
        "unloaded_equatorial_angular_derivative": fmt(background),
        "returned_equatorial_angular_derivative": fields["equatorial_twist_derivative"],
        "equatorial_ratio": fmt(residual), "global_ratio_floor": fmt(lower),
        "equatorial_hemisphere_flux": fields["hemisphere_flux"],
        "normal_frame_current_for_zero_shear": fmt(6*Z*S/(q*r**4)),
        "simultaneous_zero_field_and_zero_shear_possible_at_nonzero_load": False,
        "direct_normal_frame_current_in_saved_solution": "0",
        "physical_flow_profile_selected": False, "power_supply_derived": False,
    }


def response(count=16, order=128):
    """Move the supported probability on the unchanged metric. Include the odd field."""
    require(2 <= count <= 32 and order >= 4*count, "radial resolution")
    y, weight = leggauss(order)
    x, dx = (y+1)*pi/4, weight*pi/4
    c, s = np.cos(x), np.sin(x)
    F = (2*x+np.sin(2*x))/pi
    h = 1-F*F
    zeta = 512*(43264-3675*pi**2)/(11025*pi**5)
    beta = 15*h*h*c/(2*pi*zeta)
    mu = np.dot(dx*beta, s*s)

    def solve(odd):
        polys = [Legendre.basis(2*i+odd) for i in range(count)]
        u = np.array([c*p(s) for p in polys])
        du = np.array([c*c*p.deriv()(s)-s*p(s) for p in polys])
        K = (du*(dx*h*c))@du.T+(u*(dx*4*h/c))@u.T
        load = ((s*u+c*du) if odd else u)@(dx*beta)
        coeff = np.linalg.solve(K, load)
        return coeff@load, coeff@u, coeff@du

    chi, v, dv = solve(0)
    release, _, _ = solve(1)
    beta_rate = (3*s+16*F*c**3/(pi*h))*beta
    geometry = np.dot(dx*c*(s*beta+beta_rate), dv)
    spread = np.dot(dx*beta, (s*s-mu)*v+s*c*dv)
    upper = np.dot(dx*c/(4*h), beta_rate**2)
    require(abs(np.dot(dx, beta)-1) < 1.e-11 and 0 < release < upper < 2.9
            and geometry < 0 and spread < 0 and mu > 0, "force direction")
    return {"static_gain": chi, "geometry": geometry, "odd_release": release,
            "odd_limit": upper, "spread_metric": mu, "spread_field": spread}


def margins():
    lo, hi = Q("3.14159"), Q("3.14160")
    upper = (15/(2*lo*Q("1.06125")))**2*(3+64/lo**2)**2*33*hi/16384
    require(upper < Q("2.9") and 1/(5*lo**2*Q(".994")**2) < Q(".0206")
            and Q(".0206")*Q("2.9")*3 < Q(".18"), "continuum margins")
    return {"odd_release_upper": "2.9", "gamma_over_S_squared_upper": "0.0206",
            "curvature_over_S_above": "2.81"}


def audit(flow, separate, joint):
    shape = response()
    chi = float(separate["shared_static_gain"])
    require(abs(chi-shape["static_gain"]) < 1.e-11, "different shared static susceptibility")
    rows = {name: row["stationary"] for name, row in separate["separate_families"].items()}
    rows["joint"] = joint["static"]
    table = {}
    for name, row in rows.items():
        S = -float(row["electric_current"])/2
        w, b = float(row["projected_weak"]), float(row["projected_hypercharge"])
        gamma = (8*pi**2*w*w+40*pi**2*b*b/3)/chi**2
        trace = float(row["pressure_trace"])
        frozen = trace-gamma*shape["geometry"]
        fully = frozen-gamma*shape["odd_release"]
        broad = trace*shape["spread_metric"]-gamma*shape["spread_field"]
        require(0 < S < 3 and gamma < .0206*S*S and trace > 2.99*S and
                frozen > fully > 2.81*S and broad > 0, "parent support")
        table[name] = {"geometry_pressure": fmt(trace), "field_source_norm": fmt(gamma),
                       "curvature_with_fields_held": fmt(frozen),
                       "curvature_with_fields_adjusted": fmt(fully),
                       "outward_broadening_energy_derivative": fmt(broad)}
    return {
        "scope": "persistent electric contact with a parent that has its own geometry",
        "assumptions": ["the axial and normal controls are distinct projections",
                        "fixed material and cap geometry, mobile projected probability",
                        "no new contact interaction, full field readjustment in the normal variation"],
        "flow": differential(flow), "normal": {"basis_per_parity": 16, "gauss_points": 128,
            "shape": {k: fmt(v) for k, v in shape.items()}, "rows": table, "bounds": margins()},
        "direct_map_to_particle_width": None, "continuous_energy_injection_inferred": False,
        "normal_state_equation_closed": False, "physical_prediction": False,
        "empirical_reference": None, "relative_error": None,
    }
