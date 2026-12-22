"""Retarded n=0 time evolution and its first variation on a prescribed interior."""
from fractions import Fraction as Q

import mpmath as mp

from .phase_bounds import check
from . import paired_source


def _product(a, b):
    """Coefficients of (a0 I - i a.sigma) (b0 I - i b.sigma)."""
    s, x, y, z = a
    t, u, v, w = b
    return (s*t-x*u-y*v-z*w, s*u+x*t+y*w-z*v,
            s*v+y*t+z*u-x*w, s*w+z*t+x*v-y*u)


def _dot(a, b):
    return sum(x*y for x, y in zip(a, b, strict=True))


def _add(a, b):
    return tuple(x+y for x, y in zip(a, b, strict=True))


def _act(q, leg):
    a, x, y, z = q
    l, r = leg
    return ((a-1j*z)*l+(-y-1j*x)*r, (y-1j*x)*l+(a+1j*z)*r)


def step(length, m, p, dm, dp, dlength=0):
    """Constant real H=mX+pZ. Time and Hamiltonian may both move."""
    energy = mp.sqrt(m*m+p*p)
    check(length > 0 and energy > 0, "positive duration and energy required")
    de = (m*dm+p*dp)/energy
    phase = length*energy
    dphase = length*de+dlength*energy
    sine, cosine = mp.sin(phase), mp.cos(phase)
    f = sine/energy
    df = (cosine*dphase-f*de)/energy
    return (cosine, m*f, 0, p*f), (-sine*dphase, dm*f+m*df, 0, dp*f+p*df)


def kernel(segments):
    """U and dU in causal order. The retarded kernel for i d/dt-H is -i U for t>s."""
    u, du = (1, 0, 0, 0), (0, 0, 0, 0)
    for segment in segments:
        v, dv = step(*segment)
        du = _add(_product(dv, u), _product(v, du))
        u = _product(v, u)
    return u, du


def _plus(m, p, dm, dp):
    """Real unit leg with positive upper component, parallel phase at the initial slice."""
    theta = mp.atan2(m, p)/2
    dt = (p*dm-m*dp)/(2*(m*m+p*p))
    x, y = mp.cos(theta), mp.sin(theta)
    return (x, y), (-y*dt, x*dt)


def _fraction(v):
    return Q(mp.nstr(v, 32))


def _chart(leg, tangent):
    """Round a complex projective coordinate, preserving purity and tangency exactly."""
    a, b = leg
    da, db = tangent
    check(abs(a) > mp.mpf("1e-15"), "change spinor chart")
    q, dq = b/a, (db-b*da/a)/a
    x, y, dx, dy = map(_fraction, (q.real, q.imag, dq.real, dq.imag))
    d, dd = 1+x*x+y*y, 2*(x*dx+y*dy)
    rho = (2*x/d, 2*y/d, 2/d-1)
    drho = (2*dx/d-rho[0]*dd/d, 2*dy/d-rho[1]*dd/d, -2*dd/d**2)
    return rho, drho


def _mp(x):
    if isinstance(x, Q):
        return mp.mpf(x.numerator)/x.denominator
    return mp.mpf(x)


def propagate(path, direction, mass_ratio, *, digits=48):
    """Freeze m at the specified multiple of base p_i. Vary the radius, never refit m."""
    check(direction in ("hidden", "visible") and digits >= 40, "direction or precision")
    with mp.workdps(digits):
        u, x, r = [tuple(map(_mp, path[name][1:-1])) for name in ("u", "log_radius", direction)]
        check(len(u) == len(x) == len(r) >= 2, "need aligned interior nodes")
        duration = _mp(path["duration"])
        pi, pf = (mp.mpf("1.5")*mp.exp(-v) for v in (x[0], x[-1]))
        m = _mp(mass_ratio)*pi
        check(m > 0, "positive mass required")
        dpi, dpf = -pi*r[0], -pf*r[-1]

        def segments():
            for k in range(1, len(u)):
                p = mp.mpf("1.5")*mp.exp(-(x[k-1]+x[k])/2)
                yield (duration*(u[k]-u[k-1]), m, p, 0, -p*(r[k-1]+r[k])/2)

        rot, drot = kernel(segments())
        leg, dleg = _plus(m, pi, 0, dpi)
        final = _act(rot, leg)
        fixed_change = _act(drot, leg)
        preparation_change = _act(rot, dleg)
        change = _add(fixed_change, preparation_change)
        defects = (abs(_dot(rot, rot)-1), abs(_dot(rot, drot)),
                   abs(_dot(tuple(v.conjugate() for v in final), change).real))
        check(max(defects) < mp.mpf("1e-35"), "unitarity or tangency failure")
        insertion = 1j*_dot(tuple(v.conjugate() for v in final), _act(drot, leg))
        check(abs(insertion.imag) < mp.mpf("1e-35"), "non-Hermitian insertion")
        rho, drho = _chart(final, change)
        _, fixed = _chart(final, fixed_change)
        _, prep = _chart(final, preparation_change)
        check(all(abs(a-b-c) < Q("1e-28") for a, b, c in zip(drho, fixed, prep)),
              "preparation and history terms disagree")
        beta = pi/mp.sqrt(m*m+pi*pi)
        alpha = beta*m/pi
        return {
            "U": tuple(map(_fraction, rot)), "dU": tuple(map(_fraction, drot)),
            "bloch": rho, "tangent": drho, "m": _fraction(m), "p": _fraction(pf),
            "fixed_input": fixed, "preparation": prep,
            "fixed_input_scaled": fixed[2]/_fraction(4*m*alpha),
            "dp": _fraction(dpf), "initial_beta": _fraction(beta),
            "K_over_initial_beta": _fraction(insertion.real/beta),
            "normalized_dz": drho[2]/_fraction(beta*alpha**2),
            "fresh_dz": _fraction(dpf*m*m/(pf*pf+m*m)**mp.mpf("1.5")),
        }


def _print(value, digits=15):
    with mp.workdps(35):
        return mp.nstr(_mp(value), digits)


def _enclosed(q, bound):
    lo, hi = map(Q, bound)
    return lo <= q <= hi


def replay(path, direction, ratio, certificate):
    """Contract the very same transported leg into both sources, then invert."""
    run = propagate(path, direction, ratio)
    args = run["m"], run["p"], run["bloch"], Q(0), run["dp"], run["tangent"]
    row = paired_source.pair(*args)
    check(paired_source.reinstate(row) == args, "source inversion lost the transported tangent")
    checked = certificate["mass_over_initial_momentum_max"]["100"]
    check(0 < ratio <= 100 and _enclosed(run["K_over_initial_beta"],
                                         certificate["K_over_initial_beta"])
          and _enclosed(run["normalized_dz"], checked["carried_delta_z_over_beta_alpha_squared"]),
          "transport outside independent bounds")
    check(_enclosed(run["fixed_input_scaled"], checked["fixed_input_delta_z_over_4m_alpha"]),
          "history insertion outside independent bound")
    check((run["fresh_dz"]*run["tangent"][2] < 0) == (direction == "hidden"),
          "instantaneous contrast lost")
    return {
        "mass_over_initial_momentum": str(ratio),
        "U_coefficients": list(map(_print, run["U"])),
        "dU_coefficients": list(map(_print, run["dU"])),
        "bloch": list(map(_print, run["bloch"])), "d_bloch": list(map(_print, run["tangent"])),
        "d_bloch_fixed_input": list(map(_print, run["fixed_input"])),
        "d_bloch_from_preparation": list(map(_print, run["preparation"])),
        "fresh_dz": _print(run["fresh_dz"]),
        "K_over_initial_beta": _print(run["K_over_initial_beta"]),
        "pair": {k: _print(v, 27 if k in ("current", "d_current") else 15)
                 for k, v in row.items()},
        "recovered_d_log_mass": "0", "recovered_d_log_radius": _print(-run["dp"]/run["p"]),
        "exact_chart_inverse_checked": True,
    }


def audit(path, kernel_data, bounds):
    data = kernel_data["inputs"]
    check(data["order"] == ["tau", "mu", "e"], "inconsistent family order")
    y = list(map(Q, data["Y"]))
    check(y[0] > y[1] > y[2] > 0, "ordered positive action coefficients required")
    return {
        "scope": "fixed m, n=0, positive input mode on interior nodes 1 through 369",
        "test_scale": "m_tau / p_initial = 1 at the reference only, no physical calibration",
        "family_ratios": "saved Y_i / Y_tau, constant in this test",
        "method": "ordered segment exponentials and their analytic derivatives",
        "output": "15 significant digits, 27 for integrated currents, fixed duration and printed midpoints",
        "physical_prediction": False, "empirical_reference": None, "relative_error": None,
        "branches": {
            name: {label: replay(path, name, weight/y[0], bounds["directions"][name])
                   for label, weight in zip(data["order"], y, strict=True)}
            for name in ("hidden", "visible")
        },
    }
