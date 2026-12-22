"""First stationary shape response of the signed polar pair on a fixed round metric.

All shifts are coefficients of the first power of a multiplier on the
self-potential. They are evaluated at multiplier one without a bound
on the second and higher orders. See docs/bubble_correction.md.
"""
import mpmath as mp

from .phase_bounds import check


def solution(mu, z):
    """Unit structural charge magnitude, either spin orientation."""
    mu, z = map(mp.mpf, (mu, z))
    check(z > 0 and mu >= 0, "mass and Maxwell coefficient")
    E = mp.hypot(mu, mp.mpf("1.5"))
    x, h = mp.mpf("1.5")/E, mu/E
    v, g = h/(3*mp.pi**2*z), x/(4*mp.pi**2*z)
    angle = (x*v/4+h*g/2)/E
    dx, dh = -h*angle, x*angle
    X, Z = mp.matrix([[0, 1], [1, 0]]), mp.diag([1, -1])
    H = 3*X/2+mu*Z
    C, L = (g/6-mu*v/2)*Z-v*X, g*mp.eye(2)/4
    for T, U, k in [(C, v*mp.eye(2)+2*g*Z*X/3, 5), (L, g*X, -5)]:
        check(mp.norm((k*X/2+mu*Z)*T-T*H+U) < 100*mp.eps*(1+v+g),
              "first-order graph equation")
    M = C*(x*X+h*Z)
    dsep, dloop = dh+3*M[0, 0]/2, dx-M[0, 1]/2-g*x/6
    return {
        "x": x, "h": h, "dx": dx, "dh": dh, "v": v, "g": g, "C": C, "L": L,
        "dsep": dsep, "dloop": dloop, "dQ": 4*dsep/(3*mp.pi),
        "squared_shape_norm": 3*((g/6-mu*v/2)**2+v*v)/16+g*g/96,
    }


def audit(p):
    with mp.workdps(48):
        a = solution(p.radius*p.masses[2], sum(p.kinetic))
        check(a["dh"] > 0 > a["dsep"] > -a["h"] and a["dloop"] < 0,
              "retaining the displaced shapes reverses the separation shift")
        q0 = 4*a["h"]/(3*mp.pi)
        return {
            "scope": "first stationary order in the self-potential on the fixed round metric",
            "free_northern_charge_over_q": mp.nstr(q0, 17),
            "truncated_northern_charge_over_q": mp.nstr(q0+a["dQ"], 17),
            "truncated_loop_coefficient": mp.nstr(a["x"]+a["dloop"], 17),
            "coefficients": {k: mp.nstr(v, 17) for k, v in a.items() if k not in ("C", "L")},
            "couplings_R_D": ["3/2", "5/2", "-5/2"],
            "stationary_Dirac_residual_through_first_order": "0",
            "radial_and_meridional_current_through_first_order": "0",
            "higher_order_error_bounded": False, "exact_stationary_branch_proved": False,
            "material_boundary_solved": False,
        }
