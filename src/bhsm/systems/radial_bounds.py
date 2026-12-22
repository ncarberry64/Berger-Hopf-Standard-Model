"""Retarded radial first variation and mixed radius response for a matched pair."""
from .phase_bounds import Ball, box, check, val
from .slice_bounds import _grid


def bounds(duration, u, log_radius, change, *, phase_cap=1):
    """Enclose the radius-only derivative, allowing monotone fills of each step.

    L is the elapsed proper time and 0 <= M_H L <= phase_cap <= 1. The pair
    starts in the complementary eigenstates and the scalar starts at rest.
    """
    u, r = (tuple(map(val, data)) for data in (u, change))
    phase_cap = val(phase_cap)
    check(0 <= phase_cap <= 1, "require a short scalar phase cap in [0,1]")
    (p0, length, spread, _, ri, _, _, _, absolute, _, _) = _grid(
        duration, u, log_radius, r, monotone_fills=True)
    # D = g alpha / V_i, alpha = m/E_i.  h is the occupation derivative
    # of the real radial field at zero occupation contrast.  y = -h.
    d = 2*length*p0.hi*spread
    q = phase_cap**2/12
    lower = (1-3*spread)*(1-d)
    check(d < 1 and 3*spread < 1 and lower > 2*q*(1+d), "unresolved scalar sign")
    radial = -Ball(lower-q*(1+d), 1+d)
    speed = -Ball(lower-2*q*(1+d), 1+d)

    # The Volterra forcing weights the late-time volume by elapsed time.
    pos = [(v-u[0])/(u[-1]-u[0]) for v in u]
    mean = box(0)
    for j in range(len(u)-1):
        pair = r[j:j+2]
        mean += (pos[j+1]**2-pos[j]**2)*Ball(min(pair), max(pair))

    b = abs(ri)+2*(1+d)*absolute.hi
    max_r = max(map(abs, r))
    oscillation = max(r)-min(r)
    c = b+3*(1+d)*max_r
    direct = b+3*(3*spread+d)*max_r
    return_error = q*(c+3*(1+d)*oscillation)/(1-q)
    error = direct+return_error
    mixed = 3*mean + Ball(-error, error)
    # Radial term alone on a second positive leg at the same momentum.
    # No asserted coefficient for the sum with other returning sectors.
    phase = p0.hi*length*box(1+1000**2).sqrt().hi
    excess = 2*spread+phase*(1+2*spread)
    response = (-radial)*Ball(1-excess, 1+excess)
    tail = 3*(1+d)*spread
    response += Ball(-tail, tail)
    return {
        "phase_cap": str(phase_cap),
        "h_over_D_L_squared": radial.decimal(18),
        "h_rate_over_2_D_L": speed.decimal(18),
        "elapsed_time_weighted_radius": mean.decimal(18),
        "occupation_axis_variation_over_alpha_upper": box(b).decimal(18)[1],
        "direct_error_upper": box(direct).decimal(18)[1],
        "restoring_force_error_upper": box(return_error).decimal(18)[1],
        "mixed_over_D_L_squared": mixed.decimal(18),
        "mixed_sign": 1 if mixed.lo > 0 else -1 if mixed.hi < 0 else 0,
        "radial_insertion_only_on_test_leg": {
            "max_test_mass_over_initial_p": 1000,
            "delta_z_over_m_beta_g_test_D_L_fourth_divided_by_three": response.decimal(16),
            "positive_z_change_and_negative_energy_change": response.lo > 0,
        },
    }


def audit(path):
    """The 368 interior steps of the archived log-radius trace."""
    check(all(len(path[key]) == 371 for key in ("u", "log_radius", "hidden", "visible")),
          "expected a 371-node path")
    return {
        "scope": "linear radial response to the infinitesimal occupation contrast and its radius derivative",
        "normalization": "D = g (m/E_i) / V_i, V = 2 pi^2 R^3, L = elapsed proper time",
        "assumptions": [
            "positive n=0 momentum, g>0, m=g v0>0, fixed m and scalar curvature, M_H L <= 1",
            "fixed proper clock, increasing radius, log radius and its tangent between adjacent knot values",
            "initial scalar response and speed zero, one specified complementary pair",
        ],
        "interior_nodes_inclusive": [1, 369],
        "directions": {name: bounds(path["duration"], path["u"][1:-1],
                                    path["log_radius"][1:-1], path[name][1:-1])
                       for name in ("hidden", "visible")},
        "physical_prediction": False, "empirical_reference": None, "relative_error": None,
    }
