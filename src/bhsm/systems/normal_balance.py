"""Local normal and energy Ward tests for a conditional distributed cap source.

Densities here are integrated over angular orbits, summed over both caps,
and expressed per angular depth x. Neither a lifting rule nor a new force
is selected by the tests.
"""
import mpmath as mp

from .phase_bounds import check, val


def gauge_balance(radius, impedance, angular, field, load, time_logs, depth_logs):
    """Exact first-derivative test for one neutral direction on an interior orbit.

    field = (u, v=u_eta, g=u_x, v_x, g_x). load is dE_m/du per dx.
    time_logs = proper-time logarithmic rates of (R, a, c, lambda).
    depth_logs = angular-depth logarithmic derivatives of (a, c, lambda).
    lambda = K_F5 W. Z is proportional to lambda a²/c, L to R² c²/a⁴.
    """
    r, z, ell, d = map(val, (radius, impedance, angular, load))
    check(min(r, z, ell) > 0, "positive interior metric and coefficients required")
    u, v, g, vx, gx = map(val, field)
    hr, ha, hc, lt = map(val, time_logs)
    ax, cx, lx = map(val, depth_logs)
    zt, zx = lt+2*ha-hc, lx+2*ax-cx
    et, ex = 2*hr+2*hc-4*ha, 2*cx-4*ax
    # Differentiate the canonical momentum Z v by the sourced wave equation.
    vt = (gx+zx*g-ell*u)/r-d/z-zt*v
    gt = vx/r
    t, n, b = (z*q/(2*r) for q in (v*v, g*g, ell*u*u))
    energy, lagrangian = t+n+b, t-n-b
    px, pt = t+n-b, t-n+b
    pl = -pt
    energy_t = (zt-hr)*energy+et*b+z*(v*vt+g*gt+ell*u*v/r)/r
    flux_x = -z*(zx*v*g+vx*g+v*gx)/r**2
    momentum_t = -z*(zt*v*g+vt*g+v*gt)
    pressure_x = zx*px-ex*b+z*(v*vx+g*gx-ell*u*g)/r
    time = energy_t+flux_x+hr*px+2*ha*pt+hc*pl
    normal = momentum_t+pressure_x-2*ax*pt-cx*pl
    check(time == -d*v/r-lagrangian*lt and normal == d*g+lagrangian*lx,
          "gauge exchange identity")
    return {
        "energy": energy, "lagrangian": lagrangian,
        "normal_momentum": -z*v*g, "energy_flux": -z*v*g/r**2,
        "P_x": px, "P_t": pt, "P_l": pl,
        "time_divergence": time, "normal_divergence": normal,
        "received_power": -d*v/r, "received_force": d*g,
        "coefficient_power": -lagrangian*lt, "coefficient_force": lagrangian*lx,
    }


def profiles(x):
    """Two-cap integrated densities and static radial supports per unit trace.

    P and Q=P/cos x, with I_j(x)=integral_x^(pi/2) j(y) tan(y) dy.
    The zero at the pole is resolved before evaluating the ratios.
    """
    x = mp.mpf(x)
    check(0 <= x <= mp.pi/2, "require angular depth on one cap")
    y = mp.pi/2-x
    k = 2/(mp.pi-2)
    delta = 2*mp.sin(y/2)**2
    q = mp.tan(y/2)
    return {
        "P": k*delta, "Q": k*q,
        "P_tan": k*q*mp.sin(x), "Q_tan": k*mp.sin(x)/(1+mp.sin(x)),
        "I_P": k*(delta+mp.log1p(-delta/2)), "I_Q": k*(y-q),
    }


def moments():
    """Ordinary integrals of P,Q, the shape-weighted densities and I_P,I_Q."""
    k = 2/(mp.pi-2)
    log2 = mp.log(2)
    return {
        "P": mp.mpf(1), "Q": k*log2,
        "shape_P": k*(mp.pi/4-mp.mpf(1)/3), "shape_Q": k/2,
        "I_P": 1-k*(mp.pi*log2-2*mp.catalan), "I_Q": k*(mp.pi**2/8-log2),
    }


def launch(dirac, kinetic, expansion, spatial):
    """Launch projections with a vanishing normal momentum rate and no external force.

    dirac=S/R and kinetic=S²/(2 W_H) are integrated per-axis pressures.
    spatial='P' uses the common scalar weight. 'Q' changes just the Dirac
    angular stress to the local inverse-length weight.
    """
    d, k, h = map(mp.mpf, (dirac, kinetic, expansion))
    check(spatial in ("P", "Q") and d > 0 and k >= 0, "positive formed state required")
    coeff = moments()
    wall = profiles(0)
    intrinsic = 3*(k+d)
    angular = 3*(k+d*coeff[spatial])
    normal = 3*(k*coeff["I_P"]+d*coeff["I_"+spatial])
    return {
        "intrinsic_trace": intrinsic,
        "angular_trace": angular,
        "required_normal_pressure_at_median": 3*(k*wall["I_P"]+d*wall["I_"+spatial]),
        "integrated_normal_pressure": normal,
        "additional_normal_work_rate": -h*normal,
        "work_change_from_intrinsic": -h*(normal+angular-intrinsic),
    }


def _report(data):
    return {k: mp.nstr(v, 18) for k, v in data.items()}


def saved_launch(initial):
    """Read the initial row of the saved retarded parent calculation only."""
    with mp.workdps(46):
        def get(key):
            return mp.mpf(initial[key])

        r, h = get("A"), get("h")
        check(r == get("C") > 0 and h == get("k") > 0 and get("Pt") == get("Pl")
              and all(get(key) == 0 for key in ("w", "b", "caps", "gradient", "proper_time"))
              and get("state_0") == 1 and get("state_1") == get("state_2") == 0,
              "expected the empty round formation row")
        s = -get("electric_current")/2
        check(abs(s+get("state_3")) < mp.mpf("1e-21") and
              abs(s-sum(get(f"state_{j}") for j in (6, 9, 12))) < mp.mpf("1e-21"),
              "inconsistent formation current")
        d = s/r
        k = get("Pt")-d
        check(k > 0, "missing scalar angular kinetic term")
        return {
            "scope": "rounded formation data, separate integrated pressures per axis",
            **_report({"dirac": d, "kinetic": k, "expansion": h}),
            **{key: _report(launch(d, k, h, key)) for key in ("P", "Q")},
        }


def audit():
    """Reproducible controls with unit pressures and expansion, no selected profile."""
    gauge = gauge_balance(2, 3, 5, (2, -2, 3, 4, 1), "3/2",
                          ("1/5", "-1/3", "2/7", "3/8"), ("-1/2", "2/3", "-4/5"))
    with mp.workdps(46):
        coeff = moments()
        check(0 < coeff["shape_P"] < 1 < coeff["Q"] and
              0 < coeff["shape_Q"] < coeff["Q"] and
              min(coeff["I_P"], coeff["I_Q"]) > 0, "profile projection")
        return {
            "scope": "round empty launch, no material forces or normal momentum rate",
            "gauge_control": {key: str(v) for key, v in gauge.items()},
            "integrals": _report(coeff),
            "unit_dirac_kinetic_and_expansion": {
                key: _report(launch(1, 1, 1, key)) for key in ("P", "Q")},
            "unsupported_scalar_lift_balanced": False,
            "static_normal_pressure_preserves_intrinsic_work": False,
            "physical_source_selected": False, "full_parent_solved": False,
            "physical_prediction": False, "empirical_reference": None, "relative_error": None,
        }
