"""One charged family with its reference deficit on the fixed reciprocal caps.

The field is varied, along with the neutral mass background and Bloch state.
The material response and gravity are diagnostics, not solved constraints.
All numerical values below are dimensionless.
"""
from dataclasses import replace

import mpmath as mp

from . import coupled, material_reaction
from .phase_bounds import check


def grid(order):
    """dx and the round material data. The probability beta already includes 1/c."""
    rows = []
    for y, wt in material_reaction.rule(order):
        x = y*mp.pi/2
        c, s = mp.cos(x), mp.sin(x)
        tau, f, _ = material_reaction.material(x)
        lam = 1-f*f
        rows.append((wt*mp.pi/2, c, s, f, lam, -2*f*tau, tau*15*lam**2/(8*c)))
    zeta = sum(row[0]*row[-1] for row in rows)
    return zeta, [(*row[:-1], row[-1]/zeta) for row in rows]


def radial(rows, powers):
    """One common linear response. The gain defect is estimated in the dual norm."""
    check(len(set(powers)) == len(powers) > 0 and
          all(type(i) is int and i >= 1 for i in powers), "positive distinct powers")
    rhs = mp.matrix([sum(dx*b*c**i for dx, c, *_, b in rows) for i in powers])
    moments = [sum(dx*lam*c**k for dx, c, _, _, lam, *_ in rows)
               for k in range(2*max(powers)+2)]
    def entry(i, j):
        return (4+i*j)*moments[i+j-1]-i*j*moments[i+j+1]
    mat = mp.matrix([[entry(i, j) for j in powers] for i in powers])
    a = mp.lu_solve(mat, rhs)
    gain = mp.fdot(a, rhs)
    defect = g_moment = m_moment = virial = mp.mpf(0)
    for dx, c, s, f, lam, dl, b in rows:
        terms = [(j, u*c**(j-1)) for j, u in zip(powers, a, strict=True)]
        v = c*sum(t for j, t in terms)
        dv = -s*sum(j*t for j, t in terms)
        lv = sum(t*(lam*(4-j*j+j*(j+1)*c*c)+j*dl*c*s) for j, t in terms)
        defect += dx*(b-lv)**2*c/(4*lam)
        w = f*f/lam
        m_moment += 4*dx*b*w*(gain-v)
        g_moment += dx*f*f*c*(dv**2+4*v**2/c**2)
        virial += dx*lam*c*(dv**2+4*v**2/c**2)
    check(abs(virial-gain) < mp.mpf("1e-27"), "static field energy")
    return {"powers": list(powers), "coefficients": tuple(a), "gain": gain,
            "gain_defect_estimate": defect, "median": sum(a),
            "linear_tip": a[powers.index(1)] if 1 in powers else 0,
            "material_per_gamma": m_moment, "field_per_gamma": g_moment}


def launch(p, initial, saved_moment, factor):
    """Subtract two families with the shared scalar charge adjusted consistently."""
    r = p.radius
    V = 2*mp.pi**2*r**3
    W = V*p.v0**2
    z = [mp.mpf(initial[f"state_{j}"]) for j in (6, 9, 12)]
    check(abs(mp.mpf(initial["state_3"])+sum(z)) < mp.mpf("1e-21")
          and all(mp.mpf(initial[key]) == 0 for key in ("w", "b", "caps"))
          and mp.mpf(initial["KF5"]) == 1, "unexpected launch")
    def pressure(t):
        return 3*t/r+3*t*t/(2*W)
    one = [factor*pressure(t) for t in z]
    cross = 3*factor*sum(z[j]*z[i] for j in range(3) for i in range(j))/W
    check(abs(sum(one)+cross-saved_moment) < mp.mpf("1e-19")
          and abs(pressure(sum(z))-3*mp.mpf(initial["Pt"])) < mp.mpf("1e-20"),
          "three-family moment reconstruction")
    x = mp.mpf(initial["state_10"])
    energy = 2*p.masses[2]*x+3*z[2]/r+z[2]**2/(2*W)
    gap = 3/r**2-p.kappa*energy/V
    check(one[2] > one[1] > one[0] > 0 and gap > 0, "single-family check")
    return {"tau_alone": one[0], "mu_alone": one[1], "electron_alone": one[2],
            "shared_cross_terms": cross, "all_three_saved": saved_moment,
            "electron_trace": pressure(z[2]), "electron_pressure_over_rho_squared": -4*one[2]/mp.pi,
            "electron_energy": energy, "round_isotropic_gravity_shortfall": gap}


def scales():
    return (8*mp.pi**2, 40*mp.pi**2/3)


def response(p, gain, a, z):
    """Solve the two projected linear field equations at fixed matter variables."""
    r = p.radius
    W = 2*mp.pi**2*r**3*p.v0**2
    mu = gain/(4*mp.pi**2)
    ell = W*a*a/(4*r*r)
    delta = mu*z/(r*(5+4*mu*ell))
    d = (z/(2*r)+ell*delta, 3*z/(2*r)-ell*delta)
    return tuple(-gain*j/c for j, c in zip(d, scales(), strict=True))


def equilibrium(p, data, factor):
    """Positive branch stationary up to simultaneous rotation of scalar and spinor."""
    r, m = p.radius, p.masses[2]
    W = 2*mp.pi**2*r**3*p.v0**2
    k = p.v0**2/8
    gain = data["gain"]
    def equations(a, x):
        z = mp.sqrt(1-x*x)
        w, b = response(p, gain, a, z)
        shifted = (mp.mpf("1.5")+(w+3*b)/4)/r
        first = x*(2*shifted+z/(W*a*a))-2*m*a*z
        second = W*k*a*(a*a-1)+2*m*x+W*a*(w-b)**2/(4*r*r)-z*z/(W*a**3)
        return first, second
    a, x = mp.findroot(equations, (1, 2*m*r/3))
    z = mp.sqrt(1-x*x)
    w, b = response(p, gain, a, z)
    rate = -z/(W*a*a)
    u = (a, 0, 0, -z/a, x, 0, z)
    item = coupled.matter(r, r, w, b, u, replace(p, masses=(m,)))
    target = (0, rate*a, rate*z/a, 0, 0, rate*x, 0)
    deriv = max(abs(i-j) for i, j in zip(item["du"], target, strict=True))
    d = item["sources"]
    residual = max(abs(t+gain*j/c) for t, j, c in zip((w, b), d, scales(), strict=True))
    check(max(deriv, residual, abs(item["twice_total_T3"]), abs(item["axial_momentum"]))
          < mp.mpf("1e-32"), "direct equations in the rotating frame")
    gamma = sum(j*j/c for j, c in zip(d, scales(), strict=True))
    trace = 2*item["Pt"]+item["Pl"]
    core = factor*trace
    feedback = gamma*data["material_per_gamma"]
    field = gamma*data["field_per_gamma"]
    total = core+feedback+field
    check(trace > mp.mpf("2.97") and 0 < gamma < mp.mpf(".025")
          and min(core, feedback, field) > 0, "positive static obstruction")
    return {"scalar_shift": a-1, "electron_x": x, "electron_z": z,
            "rotation_rate": rate, "electric_current": item["electric_current"],
            "weak_derivative": d[0], "hypercharge_derivative": d[1],
            "projected_weak": w, "projected_hypercharge": b,
            "max_matter_residual": deriv, "projected_field_residual": residual,
            "phase_energy_curvature": -2*m*a*x, "scalar_momentum_curvature": 1/W,
            "matter_energy": item["matter"], "cap_field_energy": gamma*gain/2,
            "gamma": gamma, "pressure_trace": trace, "intrinsic_moment": core,
            "material_feedback_moment": feedback, "field_moment": field,
            "required_other_moment": -total, "pressure_over_rho_squared": -4*total/mp.pi}


def held_threshold(p, data, factor, rows, zeta):
    """Reverse experiment. Impose the first common spatial zero on the two projections.

    The lower bound applies to every static radial shape with those readings.
    A Lagrange multiplier to hold a reading is not counted as a physical source.
    """
    W = 2*mp.pi**2*p.radius**3*p.v0**2
    mass, k = p.masses[2], p.v0**2/8
    t = -mp.mpf("1.5")
    a = mp.findroot(lambda s: W*k*s*(s*s-1)+2*mass, 1)
    rest = coupled.matter(p.radius, p.radius, t, t, (a, 0, 0, 0, 1, 0, 0),
                          replace(p, masses=(mass,)))
    check(max(map(abs, rest["du"]+rest["sources"])) < mp.mpf("1e-32"),
          "vanishing rest current")
    moment = factor*(2*rest["Pt"]+rest["Pl"])
    norm = sum(scales())*t*t
    dual = mp.mpf(0)
    for dx, c, _, f, lam, _, beta in rows:
        h = 15*f*lam**2/(8*zeta)
        dh = c*beta*(1-4*f*f/lam)
        dual += dx*(c*(beta-dh)**2/4+h*h/c)/(f*f)
    conservative = norm/64
    best_energy = norm/(2*data["gain"])
    field = norm*data["field_per_gamma"]/data["gain"]**2
    check(field >= norm/dual > conservative > 7 and -mp.mpf("1e-14") < moment < 0,
          "static threshold moment bound")
    return {"projected_common_connection": t, "scalar_shift": a-1,
            "intrinsic_current": rest["electric_current"], "material_moment": moment,
            "universal_static_field_lower_bound": conservative, "dual_integral_estimate": dual,
            "stronger_estimated_field_bound": norm/dual, "least_cap_energy": best_energy,
            "field_moment_at_least_energy": field,
            "common_holding_force_magnitude": sum(scales())*abs(t)/data["gain"]}


def audit(p, initial, distribution):
    def strings(d):
        return {k: mp.nstr(v, 17) for k, v in d.items() if k not in ("coefficients", "powers")}
    with mp.workdps(52):
        zeta, rows = grid(68)
        factor = sum(dx*b*(4*f*f/lam-1) for dx, _, _, f, lam, _, b in rows)
        saved = mp.mpf(distribution["results"]["material"]["tail_moment"])
        before = launch(p, initial, saved, factor)
        runs = []
        for n in (1, 3, 6, 9, 12, 16):
            data = radial(rows, list(range(1, n+1)))
            runs.append({"dimension": n, **strings(data)})
        check(data["gain_defect_estimate"] < mp.mpf("1e-15")
              and data["linear_tip"] > 0, "radial convergence")
        result = equilibrium(p, data, factor)
        return {"scope": "one electron and reference deficit, neutral scalar, two radial fields",
                "fixed_material_and_round_geometry": True, "kinetic_control_KF5": 1,
                "zeta": mp.nstr(zeta, 17), "moment_per_trace": mp.nstr(factor, 17),
                "saved_preparation": strings(before), "radial_comparison": runs,
                "static_relative_equilibrium": strings(result),
                "externally_held_zero": strings(held_threshold(p, data, factor, rows, zeta)),
                "constrained_energy_minimum": False, "smooth_cartesian_tip": False,
                "bounded_incremental_pole_stress": False, "gravity_solved": False}
