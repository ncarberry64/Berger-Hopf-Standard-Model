"""A conditional local Maxwell comparison on the spatial quotient.

Lengths, rates and field inputs are dimensionless test data. The gauge
kinetic coefficient and Einstein constant are not predictions. No contact
operator is added to the archived action. See docs/BHSM_COUPLED.md.
"""
from dataclasses import dataclass

import mpmath as mp

from . import axis_gravity, parent_enclosure, round_stress, shared_higgs
from .phase_bounds import check


@dataclass(frozen=True)
class Parameters:
    radius: object
    duration: object
    v0: object
    masses: tuple
    kinetic: tuple
    kappa: object


def parameters(path, family, *, gauge_scale=1, kappa=8):
    y = tuple(mp.mpf(t) for t in family["inputs"]["Y"])
    check(family["inputs"]["order"] == ["tau", "mu", "e"] and len(y) == 3 and
          min(y) > 0 and gauge_scale > 0 and kappa > 0, "positive comparison data required")
    r = mp.exp(mp.mpf(path["log_radius"][1]))
    span = mp.mpf(path["duration"])*(mp.mpf(path["u"][-2])-mp.mpf(path["u"][1]))
    check(span > 0, "empty interior interval")
    v0 = mp.sqrt(2)*mp.mpf("1.5")/(r*y[0])
    t3, mix, ty = round_stress.neutral_trace()
    check(mix == 0, "nonorthogonal neutral trace")
    return Parameters(r, span, v0, tuple(v0*z/mp.sqrt(2) for z in y),
                      tuple(mp.mpf(int(t))*gauge_scale for t in (t3, ty)), mp.mpf(kappa))


def matter(A, C, w, b, u, p):
    """Neutral matter with its covariant spatial gradient, at fixed canonical data."""
    V = 2*mp.pi**2*A*A*C
    W = V*p.v0**2
    a, d = u[:2]
    S = sum(u[6::3])
    delta = w-b
    shifted = C/(2*A*A)+(1+(w+3*b)/4)/C
    args = (u, p.masses, shifted, W, p.v0**2/8)
    # Keep the Hamiltonian polynomial in the state for the parent series.
    kinetic = (u[2]**2+u[3]**2)/(2*W)
    potential = W*p.v0**2*(a*a+d*d-1)**2/32
    mass_term = sum(mass*(a*x+d*y) for mass, x, y in
                    zip(p.masses, u[4::3], u[5::3], strict=True))
    base = {"energy": 2*(mass_term+shifted*S)+kinetic+potential,
            "electric_current": -2*S, "twice_total_T3": S+a*u[3]-d*u[2]}
    du = list(shared_higgs.rhs(*args))
    force = W*delta**2/(4*C*C)
    du[2] -= a*force
    du[3] -= d*force
    G = (a*a+d*d)*force/2
    D = W*(a*a+d*d)*delta/(4*C*C)
    iso = kinetic-potential
    transverse = S*C/(A*A)
    return {
        **base, "V": V, "gradient": G, "matter": base["energy"]+G,
        "Pt": transverse+iso-G, "Pl": 2*shifted*S-2*transverse+iso+G,
        "axial_momentum": -delta*base["twice_total_T3"]/(2*C),
        "sources": (S/(2*C)+D, 3*S/(2*C)-D), "du": tuple(du),
    }


def fields(A, C, w, b, pw, pb, p):
    """Each mode has orthonormal E=-qdot/C and B=2q/A²."""
    V = 2*mp.pi**2*A*A*C
    rates = tuple(pi*C*C/(z*V) for pi, z in zip((pw, pb), p.kinetic))
    curl = tuple(4*z*V*q/A**4 for q, z in zip((w, b), p.kinetic))
    z1, z2 = p.kinetic
    norm = z1+z2
    em = (z1*w+z2*b)/norm
    em_dot = (pw+pb)*C*C/(norm*V)
    return {
        "rates": rates, "curl": curl, "E_Q": -em_dot/C, "B_Q": 2*em/(A*A),
        "electric": (pw*rates[0]+pb*rates[1])/2, "magnetic": (w*curl[0]+b*curl[1])/2,
        "Q_electric": norm*V*(em_dot/C)**2/2, "Q_magnetic": 2*norm*V*(em/A**2)**2,
        "other_neutral": z1*z2*V/norm*((rates[0]-rates[1])**2/(2*C*C)+2*((w-b)/A**2)**2),
    }


def geometry(A, C, h, k, energy, pt, pl, p):
    V = 2*mp.pi**2*A*A*C
    return (A*h, C*k, *axis_gravity.rhs(A, C, h, k, energy/V, pt/V, pl/V, p.kappa))


def local_cut(A, h, p):
    """Fixed transverse proper distance pi*R_initial/6 from one Hopf circle."""
    angle = mp.pi*p.radius/(6*A)
    speed = -h*A*angle
    return mp.sin(angle)**2, speed*mp.sin(2*angle)/A, speed


# Integral registers have no role in the equations of motion.
REGISTERS = ("work", "electric_work", "magnetic_work", "matter_to_electric",
             "magnetic_to_electric", "inside_work", "outward_sweep",
             "Q_matter_to_electric", "Q_magnetic_to_electric", "Q_electric_work")


def evaluate(state, p):
    A, C, h, k, w, b, pw, pb = state[:8]
    u = state[8:21]
    m = matter(A, C, w, b, u, p)
    f = fields(A, C, w, b, pw, pb, p)
    em = f["electric"]+f["magnetic"]
    energy = m["matter"]+em
    pt, pl = m["Pt"]+em, m["Pl"]-em
    geo = geometry(A, C, h, k, energy, pt, pl, p)
    dpi = tuple(-q-d for q, d in zip(f["curl"], m["sources"]))
    work = -2*h*pt-k*pl
    elec_work, mag_work = ((k-2*h)*f[t] for t in ("electric", "magnetic"))
    source, transfer = (-sum(q*v for q, v in zip(force, f["rates"]))
                        for force in (m["sources"], f["curl"]))
    frac, df, speed = local_cut(A, h, p)
    q_source, q_transfer = (sum(force)*C*f["E_Q"] for force in (m["sources"], f["curl"]))
    accounts = (work, elec_work, mag_work, source, transfer, frac*work, -df*energy,
                q_source, q_transfer, (k-2*h)*f["Q_electric"])
    deriv = (*geo, *f["rates"], *dpi, *m["du"], *accounts)
    return deriv, {
        **m, **f, "energy": energy, "Pt": pt, "Pl": pl,
        "fractional_mass_shift": mp.sqrt(u[0]**2+u[1]**2)-1,
        "constraint": axis_gravity.constraint(A, C, h, k, energy/m["V"], p.kappa),
        "fraction": frac, "cut_speed": speed, "inside": frac*energy,
        "outside": (1-frac)*energy, "axial_minus_transverse": pl-pt,
        "electric_growth_rate": elec_work+source+transfer,
        "mean_radius": (A*A*C)**(mp.mpf(1)/3), "log_shape": mp.log(C/A),
        "shear_rate": k-h, "shear_acceleration": geo[3]-geo[2],
        "purity_errors": tuple(sum(q*q for q in u[i:i+3])-1 for i in (4, 7, 10)),
    }


def initial(p, seed="0.01", sign=1):
    """Prepare once in the local field. Solve the scalar and geometric constraints."""
    check(sign in (-1, 1), "choose a real expansion branch")
    r, w = p.radius, mp.mpf(seed)
    momentum = (mp.mpf("1.5")+w)/r
    zero = mp.mpf(0)
    legs = []
    for mass in p.masses:
        energy = mp.sqrt(mass**2+momentum**2)
        legs.extend((mass/energy, zero, momentum/energy))
    u = (mp.mpf(1), zero, zero, -sum(legs[2::3]), *legs)
    state = (r, r, zero, zero, w, w, zero, zero, *u, *((zero,)*len(REGISTERS)))
    _, data = evaluate(state, p)
    check(data["constraint"] <= 0, "no real round isotropic initial expansion")
    rate = sign*mp.sqrt(-data["constraint"]/3)
    return r, r, rate, rate, *state[4:]


def rk4(state, p, dt):
    def stage(vec, step):
        s = tuple(x+step*v for x, v in zip(state, vec, strict=True))
        return evaluate(s, p)[0]

    a = evaluate(state, p)[0]
    b = stage(a, dt/2)
    c = stage(b, dt/2)
    d = stage(c, dt)
    return tuple(x+dt*(i+2*j+2*k+l)/6 for x, i, j, k, l in zip(state, a, b, c, d, strict=True))


def balances(state, start, data):
    r = dict(zip(REGISTERS, state[21:], strict=True))
    def change(key):
        return data[key]-start[key]

    return {
        "total": change("energy")-r["work"],
        "matter": change("matter")-r["work"]+r["electric_work"]+r["magnetic_work"]
                  +r["matter_to_electric"],
        "electric": change("electric")-r["electric_work"]-r["matter_to_electric"]
                    -r["magnetic_to_electric"],
        "magnetic": change("magnetic")-r["magnetic_work"]+r["magnetic_to_electric"],
        "Q_electric": change("Q_electric")-r["Q_electric_work"]-r["Q_matter_to_electric"]
                      -r["Q_magnetic_to_electric"],
        "split": data["electric"]+data["magnetic"]-data["Q_electric"]-data["Q_magnetic"]
                 -data["other_neutral"],
        "inside": change("inside")-r["inside_work"]+r["outward_sweep"],
        "outside": change("outside")-r["work"]+r["inside_work"]-r["outward_sweep"],
        "gauss": data["twice_total_T3"], "momentum": data["axial_momentum"],
        "einstein": data["constraint"], "purity": max(map(abs, data["purity_errors"])),
    }


def solve(p, steps, seed="0.01", reverse=False):
    check(type(steps) is int and steps > 0, "positive step count required")
    state = init = initial(p, seed)
    _, start = evaluate(init, p)
    check(abs(start["cut_speed"]) < 1, "initial cut is not timelike")
    worst = {}
    dt = p.duration/steps
    for _ in range(steps):
        state = rk4(state, p, dt)
        _, data = evaluate(state, p)
        check(state[0] > p.radius/3 and state[1] > 0 and abs(data["cut_speed"]) < 1,
              "length or cut domain lost")
        for name, defect in balances(state, start, data).items():
            worst[name] = max(worst.get(name, 0), abs(defect))
    if reverse:
        back = state
        for _ in range(steps):
            back = rk4(back, p, -dt)
        worst["reverse"] = max(abs(x-y) for x, y in zip(back, init))
    return init, state, start, data, worst


def report(values, digits=18):
    return {key: mp.nstr(x, digits) for key, x in values.items()}


def snapshot(state, data):
    measurements = ("energy", "matter", "electric_current", "fractional_mass_shift",
                    "gradient", "electric", "magnetic", "Q_electric", "Q_magnetic",
                    "E_Q", "B_Q", "other_neutral", "Pt", "Pl", "axial_minus_transverse",
                    "mean_radius", "log_shape", "shear_rate", "shear_acceleration",
                    "inside", "outside", "fraction", "cut_speed")
    return report({**dict(zip(("A", "C", "h", "k", "w", "b", "pw", "pb"), state[:8])),
                   "w_minus_b": state[4]-state[5], **{k: data[k] for k in measurements}})


def parent(state, data):
    A, C, h, k = state[:4]
    lift = parent_enclosure.axis_lift(A, C, h, k, data["Pt"], data["Pl"])
    quantities = {name: mp.mpf(value) for name, value in lift.items()
                  if name not in ("scope", "anisotropy_in_metric_or_rate")}
    check(mp.almosteq(quantities["M4_work_rate"], -2*h*data["Pt"]-k*data["Pl"]),
          "parent quotient work")
    return report({**quantities, "d_log_KG5": 2*h+k, "d_log_KF5": 5*(2*h+k)/3})


def audit(path, family, saved):
    with mp.workdps(46):
        out = {}
        ref = saved["results"]["shared_background"]
        check(ref["order"] == family["inputs"]["order"] and not ref["physical_prediction"],
              "old response scope")
        for name, seed, scale in (("magnetic", "0.01", 1), ("empty", "0", 1),
                                  ("double_kinetic", "0.01", 2)):
            p = parameters(path, family, gauge_scale=scale)
            coarse = solve(p, 12, seed)[1]
            init, state, start, data, worst = solve(p, 24, seed, reverse=True)
            change = max(abs(a-b) for a, b in zip(coarse, state))
            check(max(worst.values()) < mp.mpf("1e-17") and change < mp.mpf("1e-15"),
                  "refine interval comparison")
            registers = dict(zip(REGISTERS, state[21:], strict=True))
            check(data["fractional_mass_shift"] < 0 and data["other_neutral"] > 0
                  and data["Q_electric"] > 0 and data["log_shape"] < 0
                  and registers["outward_sweep"] > 0, "missing feedback")
            check((registers["Q_magnetic_to_electric"] > 0) == (seed != "0"),
                  "wrong curl work sign")
            out[name] = {
                "seed": seed, "kinetic_multiplier": scale, "initial": snapshot(init, start),
                "final": snapshot(state, data), "integrals": report(registers),
                "max_absolute_residuals": report(worst, 5), "step_doubling": mp.nstr(change, 5),
                "parent_initial": parent(init, start), "parent_final": parent(state, data),
                "initial_state_35_digits": [mp.nstr(x, 35) for x in init[:21]],
                "final_state_35_digits": [mp.nstr(x, 35) for x in state[:21]],
            }
            if name == "empty":
                old_current = mp.mpf(ref["branches"]["hidden"]["electric_current"][0])
                out[name]["comparison"] = report({
                    "final_current_minus_saved_prescribed": data["electric_current"]-old_current,
                    "final_mean_log_radius_minus_prescribed":
                        mp.log(data["mean_radius"])-mp.mpf(path["log_radius"][-2]),
                }, 8)
        return {
            "assumptions": ["local neutral Maxwell comparison on an axial spatial slice",
                            "same scalar preparation rule and family scales, common quartic 1/8",
                            "dimensionless kappa=8, zero cosmological term, expanding branch",
                            "fixed proper tube radius pi R_initial/6, reflection symmetric parent lift"],
            "kinetic_weights_at_unit_multiplier": [6, 10],
            "duration": mp.nstr(p.duration, 18), "v0": mp.nstr(p.v0, 18),
            "integration": "RK4, 46 decimal digits, 12 and 24 steps, 24 reverse steps",
            "field_poynting_normal": "0", "physical_parent_dynamics": False,
            "branches": out,
        }
