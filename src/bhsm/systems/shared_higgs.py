"""Homogeneous classical lepton-Higgs feedback test on a prescribed round history.

Work in a temporal frame with the neutral Higgs component v0*(a+i b)/sqrt(2).
This evolves finite relative sources, not the full quantum or gauge equations.
"""
from fractions import Fraction as Q

import mpmath as mp

from .phase_bounds import check


def _dot(x, y):
    return sum(a*b for a, b in zip(x, y, strict=True))


def _add(x, y, scale):
    return tuple(a+scale*b for a, b in zip(x, y, strict=True))


def _parts(state, masses):
    a, b, pa, pb, *legs = state
    check(len(legs) == 3*len(masses), "need one Bloch vector per family")
    return a, b, pa, pb, legs[::3], legs[1::3], legs[2::3]


def rhs(state, masses, p, volume_scale, stiffness):
    """W=V v0^2 and k=lambda v0^2. Each family contributes one neutral occupation swap."""
    a, b, pa, pb, x, y, z = _parts(state, masses)
    force = volume_scale*stiffness*(a*a+b*b-1)
    out = [pa/volume_scale, pb/volume_scale,
           -force*a-2*_dot(masses, x), -force*b-2*_dot(masses, y)]
    for m, i, j, l in zip(masses, x, y, z, strict=True):
        out.extend((2*(m*b*l-p*j), 2*(p*i-m*a*l), 2*m*(a*j-b*i)))
    return tuple(out)


def observe(state, masses, p, volume_scale, stiffness):
    """All answers are analytic in the inputs to permit independent complex-step tangents."""
    a, b, pa, pb, x, y, z = _parts(state, masses)
    kinetic = (pa*pa+pb*pb)/(2*volume_scale)
    potential = volume_scale*stiffness*(a*a+b*b-1)**2/4
    spatial = 2*p*sum(z)
    dirac = spatial+2*(a*_dot(masses, x)+b*_dot(masses, y))
    return {
        "energy": dirac+kinetic+potential, "dirac_energy": dirac,
        "scalar_energy": kinetic+potential, "integrated_spatial_trace": spatial+3*(kinetic-potential),
        "electric_current": -2*sum(z), "twice_total_T3": sum(z)+a*pb-b*pa,
        "scalar_angular_momentum": a*pb-b*pa,
        "fractional_mass_shift": mp.sqrt(a*a+b*b)-1,
    }


def _rk4(s, dt, args):
    k1 = rhs(s, *args)
    k2 = rhs(_add(s, k1, dt/2), *args)
    k3 = rhs(_add(s, k2, dt/2), *args)
    k4 = rhs(_add(s, k3, dt), *args)
    return tuple(x+dt*(a+2*b+2*c+d)/6 for x, a, b, c, d in zip(s, k1, k2, k3, k4, strict=True))


def _number(x):
    return mp.mpf(x.numerator)/x.denominator if isinstance(x, Q) else mp.mpf(x)


def solve(path, direction, weights, *, quartic=Q(1, 8), subdivisions=1,
          perturbation=0, mass_ratio=1):
    """One actual initial preparation per varied geometry. No readjustment between steps.

    The reference scale is conditional. Work is integrated across all changes of
    the midpoint geometry including both endpoint jumps. Use mp.workdps externally.
    """
    check(direction in ("hidden", "visible") and type(subdivisions) is int and subdivisions > 0,
          "invalid direction or subdivisions")
    weights = tuple(map(_number, weights))
    check(weights and min(weights) > 0 and quartic > 0 and mass_ratio > 0, "positive inputs required")
    u, x, r = (tuple(map(_number, path[name][1:-1])) for name in ("u", "log_radius", direction))
    check(len(x) == len(u) == len(r) >= 2 and all(b > a for a, b in zip(u, u[1:])),
          "proper-time grid")
    duration = _number(path["duration"])
    check(duration > 0, "proper duration")
    v0 = mp.sqrt(2)*_number(mass_ratio)*mp.mpf("1.5")*mp.exp(-x[0])/weights[0]
    masses = tuple(v0*g/mp.sqrt(2) for g in weights)
    stiffness = _number(quartic)*v0*v0
    log_r = [s+perturbation*t for s, t in zip(x, r, strict=True)]

    def at(l):
        R = mp.exp(l)
        return masses, mp.mpf("1.5")/R, 2*mp.pi**2*R**3*v0*v0, stiffness

    initial = at(log_r[0])
    pi = initial[1]
    legs = []
    for m in masses:
        energy = mp.sqrt(pi*pi+m*m)
        legs.extend((m/energy, mp.mpf(0), pi/energy))
    # Zero initial radial velocity. Cancel the uniform T3 and hypercharge
    # of the polarized occupation difference with the neutral scalar rotation.
    state = (mp.mpf(1), mp.mpf(0), mp.mpf(0), -sum(legs[2::3]), *legs)
    previous = observe(state, *initial)["energy"]
    start = previous
    work = 0
    for i in range(1, len(u)):
        args = at((log_r[i-1]+log_r[i])/2)
        work += observe(state, *args)["energy"]-previous
        dt = duration*(u[i]-u[i-1])/subdivisions
        for _ in range(subdivisions):
            state = _rk4(state, dt, args)
        previous = observe(state, *args)["energy"]
    final = observe(state, *at(log_r[-1]))
    work += final["energy"]-previous
    final["geometry_work"] = work
    final["work_defect"] = final["energy"]-start-work
    final["length_times_radial_frequency"] = duration*(u[-1]-u[0])*mp.sqrt(2*stiffness)
    for k, m in enumerate(masses):
        leg = state[4+3*k:7+3*k]
        final[f"purity_defect_{k}"] = _dot(leg, leg)-1
        final[f"current_{k}"] = -2*leg[2]
        final[f"mass_shift_{k}"] = m*final["fractional_mass_shift"]
    return final


def _tangent(path, direction, weights, subdivisions):
    step = mp.mpf("1e-18")
    raw = solve(path, direction, weights, subdivisions=subdivisions, perturbation=mp.j*step)
    return {key: (mp.re(value), mp.im(value)/step) for key, value in raw.items()}


def audit(path, saved, transport):
    """Finite test with explicit source choices, verified by step refinement."""
    weights = tuple(map(Q, saved["inputs"]["Y"]))
    branches = {}
    with mp.workdps(50):
        for name in ("hidden", "visible"):
            order = saved["inputs"]["order"]
            fine = _tangent(path, name, weights, 2)
            coarse = _tangent(path, name, weights, 1)
            residuals = [k for k in fine if "defect" in k or k == "twice_total_T3"]
            drift = max(abs(v) for key in residuals for v in fine[key])
            change = max(abs(a-b) for k in fine for a, b in zip(fine[k], coarse[k]))
            check(drift < mp.mpf("1e-22") and change < mp.mpf("1e-20"),
                  "refine the coupled comparison")
            check(fine["fractional_mass_shift"][0] < 0, "radial control")
            readouts = {key: [mp.nstr(v, 13) for v in pair] for key, pair in fine.items()
                        if key not in residuals}
            fixed = [transport["branches"][name][label]["pair"] for label in order]
            reference = [sum(mp.mpf(row[k]) for row in fixed) for k in ("current", "d_current")]
            readouts["electric_current_minus_frozen"] = [
                mp.nstr(value-base, 10) for value, base in zip(fine["electric_current"], reference)]
            readouts["same_current_response_sign_as_frozen"] = [
                fine[f"current_{i}"][1]*mp.mpf(row["d_current"]) > 0 for i, row in enumerate(fixed)]
            branches[name] = readouts
    return {
        "scope": "finite homogeneous two-component scalar test with one relative pair per family",
        "assumptions": ["prescribed geometry, fixed proper duration, no applied gauge field",
                        "m_tau/p_i=1 at reference, quartic=1/8, initial scalar angular compensation",
                        "zero initial radial velocity, common scalar and local positive preparation"],
        "method": "RK4 on each printed step, analytic complex step 1e-18, 50 decimal digits",
        "order": order, "entries": ["value", "radius_directional_derivative"],
        "branches": branches,
        "checked_absolute_work_charge_and_purity_defects_below": "1e-22",
        "checked_max_absolute_change_under_step_doubling_below": "1e-20",
        "empirical_reference": None, "relative_error": None, "physical_prediction": False,
    }
