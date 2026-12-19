"""Reflected retarded gauge response with homogeneous metric feedback.

This tests a specified common-trace variation and an Einstein projection
onto two intrinsic scale factors. The full parent metric equations are not
replaced in BHSM. See docs/retarded_caps.md for the assumptions.
"""
from math import factorial

import mpmath as mp

from . import axis_gravity, coupled
from .cone_series import Series, incident_row, potential_row
from .phase_bounds import check


def radial_coefficients():
    def cos_row(n):
        return (0,)*n+(0 if n % 2 else mp.mpf((-1)**(n//2))/factorial(n),)

    def sin_row(n):
        return (0,)*n+(mp.mpf((-1)**(n//2)*2**n)/factorial(n) if n % 2 else 0,)

    cos_x = Series(cos_row)
    x = Series(lambda n: (0, 1) if n == 1 else (0,)*(n+1))
    sigma = -(x+Series(sin_row)/2)/mp.pi
    return cos_x, 1-4*sigma**2


def variable(initial):
    v = Series()
    v.scalar(initial)
    return v


def build(p, degree, kf=1, nu=5):
    """Characteristic solution through total degree 'degree' from empty caps."""
    check(type(degree) is int and degree >= 3 and kf > 0 and nu in (0, 5),
          "positive parent scale and supported radius law required")
    init = coupled.initial(p, seed=0)
    log_r, shape, h, k = map(variable, (0, 0, *init[2:4]))
    u = tuple(map(variable, init[8:21]))
    R = p.radius*log_r.exp()
    A, C = R*(-shape/3).exp(), R*(2*shape/3).exp()
    a = [variable(0), variable(0)]
    inc = [variable(0), variable(0)]
    rate = [q.time() for q in a]
    gradient = [q.depth() for q in a]
    w, b = (q.trace() for q in a)
    m = coupled.matter(A, C, w, b, u, p)
    cos_x, W = radial_coefficients()
    taper = cos_x**2
    material = kf*(nu*log_r).exp()
    common = 4*mp.pi**2*R*material*W*cos_x*(-4*shape*taper/3).exp()
    angular = 4*(8*shape*taper/3).exp()/taper
    dx, dt = common.depth()/common, common.time()/common
    forcing = [dx*g-dt*v-angular*q for g, v, q in zip(gradient, rate, a)]
    # Both caps are included in common. One 16-dimensional trace per cap.
    trace = (mp.mpf(2), mp.mpf(10)/3)
    impedances = [common*z for z in trace]
    slope = [R*d/z.trace() for d, z in zip(m["sources"], impedances)]
    electric, radial, magnetic = (
        sum(z*q**2 for z, q in zip(impedances, rows))/(2*R)
        for rows in (rate, gradient, a))
    magnetic = magnetic*angular
    T, N, B = [component.across() for component in (electric, radial, magnetic)]
    caps = T+N+B
    energy = m["matter"]+caps
    pressure_sum = (nu+2)*T-nu*(N+B)
    difference = -2*(taper*(electric-radial+magnetic)).across()
    pt, pl = (pressure_sum-difference)/3, (pressure_sum+2*difference)/3
    transverse, axial = m["Pt"]+pt, m["Pl"]+pl
    _, _, dh, dk = coupled.geometry(A, C, h, k, energy, transverse, axial, p)
    exchange = -sum(d*v.trace() for d, v in zip(m["sources"], rate))
    outward = -sum(z.trace()*v.trace()*g.trace()
                   for z, v, g in zip(impedances, rate, gradient))/R
    q_mode = (3*a[0]+5*a[1])/8
    q_velocity = q_mode.time()
    q_slope = q_mode.depth()
    q_flux = -sum(impedances).trace()*q_velocity.trace()*q_slope.trace()/R
    q_energy = (sum(impedances)*(q_velocity**2+q_slope**2+angular*q_mode**2)/(2*R)).across()
    cap_work = -R*(2*h*pt+k*pl)
    work = -R*(2*h*transverse+k*axial)

    # Track the tube and its complement in the intrinsic matter. Keep the
    # integral into both caps separate. sin and cos of twice the angle.
    sin, cos = variable(mp.sqrt(3)/2), variable(mp.mpf("0.5"))
    angle_rate = -mp.pi*p.radius/3*R*h/A
    fraction, sweep = (1-cos)/2, -angle_rate*sin*m["matter"]/2
    rates = {
        "proper_time": R, "into_caps": exchange, "cap_work": cap_work, "work": work,
        "tube_to_caps": fraction*exchange, "sweep": sweep,
        "by_normal_flux": outward, "Q_transfer": q_flux,
        "tube_work": fraction*(work-cap_work),
    }
    accounts = {name: variable(0) for name in rates}
    evolving = [log_r, shape, h, k, *u, sin, cos, *accounts.values()]
    derivatives = [R*(2*h+k)/3, R*(k-h), R*dh, R*dk, *(R*q for q in m["du"]),
                   angle_rate*cos, -angle_rate*sin, *rates.values()]

    for n in range(degree):
        # The moving-front integral raises degree. Thus the new stress uses
        # only field derivatives known through n-1, without an implicit fit.
        for q, L, g in zip(a, inc, slope):
            q.append(potential_row(L[n], g[n][0]))
        for q, dq in zip(evolving, derivatives, strict=True):
            q.scalar(mp.mpf(dq[n][0])/(n+1))
        for L, f in zip(inc, forcing):
            L.append(incident_row(f[n]))

    constraint = axis_gravity.constraint(A, C, h, k, energy/m["V"], p.kappa)
    purity = [sum(v*v for v in u[j:j+3])-1 for j in (4, 7, 10)]
    total_work = accounts["work"]
    tube = fraction*m["matter"]
    defects = {
        "hamiltonian": constraint, "gauss": m["twice_total_T3"],
        "momentum": m["axial_momentum"], "transmission": accounts["by_normal_flux"]-accounts["into_caps"],
        "energy": energy-total_work, "caps": caps-accounts["into_caps"]-accounts["cap_work"],
        "tube": tube-accounts["tube_work"]+accounts["sweep"]+accounts["tube_to_caps"],
        "exterior": m["matter"]-tube-(total_work-accounts["cap_work"]-accounts["tube_work"])
                    -accounts["sweep"]+accounts["into_caps"]-accounts["tube_to_caps"],
        **{f"purity_{j}": q for j, q in enumerate(purity)},
    }
    measurements = {
        **accounts, "A": A, "C": C, "h": h, "k": k, "mean_radius": R,
        "log_shape": shape, "shear_rate": k-h, "pressure_difference": axial-transverse,
        "w": w, "b": b, "matter": m["matter"], "energy": energy, "caps": caps,
        "electric": T, "radial": N, "angular_magnetic": B, "gradient": m["gradient"],
        "Q_energy": q_energy, "other_neutral": caps-q_energy,
        "electric_current": m["electric_current"], "mass_ratio_squared": u[0]**2+u[1]**2,
        "fraction": fraction, "tube": tube, "exterior": m["matter"]-tube,
        "KF5": material, "parent_area_over_4pi4": 8*R**6,
        "cut_speed": -mp.pi*p.radius*h/6, "Pt": transverse, "Pl": axial,
        **{f"state_{i}": q for i, q in enumerate(u)},
    }
    wall = {
        "power": exchange/R, "E_Q": -q_velocity.trace()/(R*C),
        "radial_Q": q_slope.trace()/(R*C), "normal_power_Q": q_flux/R,
        "B_Q": (3*w+5*b)/(4*A**2), "w_dot": rate[0].trace()/R, "b_dot": rate[1].trace()/R,
    }
    return measurements, defects, wall, (a, inc, slope, forcing, impedances, angular)


def readout(series, degree, eta):
    return {key: q.value(degree, eta) for key, q in series.items()}


def clock(m, degree, p):
    eta = p.duration/p.radius
    for _ in range(5):
        eta += (p.duration-m["proper_time"].value(degree, eta))/m["mean_radius"].value(degree, eta)
    check(0 < eta < mp.pi/2 and abs(m["proper_time"].value(degree, eta)-p.duration) < mp.mpf("1e-36"),
          "clock or causal domain")
    return eta


def residuals(p, result, n, eta, nu):
    """Use the finite polynomials in the untruncated differential equations."""
    m, _, wall, waves = result
    state, boundary = readout(m, n, eta), readout(wall, n-1, eta)
    r, s, A, C, h, k = (state[key] for key in ("mean_radius", "log_shape", "A", "C", "h", "k"))
    u = [state[f"state_{i}"] for i in range(13)]
    matter = coupled.matter(A, C, state["w"], state["b"], u, p)
    energy = matter["matter"]+state["caps"]
    geom = coupled.geometry(A, C, h, k, energy, state["Pt"], state["Pl"], p)
    keys = ["A", "C", "h", "k", *(f"state_{i}" for i in range(13))]
    checks = {
        "ordinary": max(abs(m[key].time().value(n-1, eta)/r-rate)
                        for key, rate in zip(keys, (*geom, *matter["du"]))),
        "hamiltonian": abs(axis_gravity.constraint(A, C, h, k, energy/matter["V"], p.kappa)),
        "charge": abs(matter["twice_total_T3"]), "momentum": abs(matter["axial_momentum"]),
        "work": abs(m["energy"].time().value(n-1, eta)/r+2*h*state["Pt"]+k*state["Pl"]),
        "mode_split": abs(matter["matter"]+state["Q_energy"]+state["other_neutral"]-energy),
        "clock": abs(r-m["proper_time"].time().value(n-1, eta)),
        "front": 0, "junction": 0, "wave": 0,
    }
    power = 0
    for q, source, z in zip(waves[0], matter["sources"], (mp.mpf(2), mp.mpf(10)/3)):
        qt, qx = q.time(), q.depth()
        coeff = 4*mp.pi**2*r*state["KF5"]*z*mp.exp(-4*s/3)
        checks["junction"] = max(checks["junction"], abs(coeff*qx.value(n-1, eta)/r-source))
        power -= coeff*qt.value(n-1, eta)*qx.value(n-1, eta)/r**2
        checks["front"] = max(checks["front"], abs(q.value(n, eta, eta)),
                              abs((qt+qx).value(n-1, eta, eta)))
        for j in (0, 1, 2, 3, 4):
            x = j*eta/4
            sigma = -(x+mp.sin(2*x)/2)/mp.pi
            f = mp.cos(x)**2
            dx_log = 16*sigma*f/(mp.pi*(1-4*sigma**2))-mp.tan(x)+4*s*mp.sin(2*x)/3
            dt_log = r*((nu+1)*(2*h+k)-4*f*(k-h))/3
            L = 4*mp.exp(8*s*f/3)/f
            wave = (qt.time()-qx.depth()).value(n-2, eta, x)+dt_log*qt.value(n-1, eta, x)
            wave += L*q.value(n, eta, x)-dx_log*qx.value(n-1, eta, x)
            checks["wave"] = max(checks["wave"], abs(wave))
    checks["power"] = abs(power-boundary["power"])
    return checks


def reconstruct(A, C, h, k, dh, dk, forces, w, b, p):
    """Infer the sources from metric acceleration and two normal tractions."""
    d3, dy = forces
    V = 2*mp.pi**2*A*A*C
    axial = dk-dh+(2*h+k)*(k-h)+4*((C/(A*A))**2-1/(A*A))
    out = {
        "electric_current": -C*(d3+dy),
        "pressure_difference": axial*V/p.kappa,
        "energy": (h*h+2*h*k+4/A**2-(C/A**2)**2)*V/p.kappa,
    }
    if w != b:
        modulus2 = C*C*(3*d3-dy)/(V*p.v0**2*(w-b))
        check(modulus2 >= 0, "negative inferred squared modulus")
        out["fractional_mass_shift"] = mp.sqrt(modulus2)-1
    return out


def hindsight(p, end, m, waves, degree, eta):
    A, C, h, k = (end[key] for key in ("A", "C", "h", "k"))
    r = end["mean_radius"]
    rates = [m[key].time().value(degree-1, eta)/r for key in ("h", "k")]
    tractions = [z.value(degree-1, eta)*q.depth().value(degree-1, eta)/r
                 for z, q in zip(waves[4], waves[0])]
    back = reconstruct(A, C, h, k, *rates, tractions, end["w"], end["b"], p)
    errors = {key: abs(v-end[key]) for key, v in back.items()}
    check("fractional_mass_shift" in back and max(errors.values()) < mp.mpf("1e-22"),
          "two traces or pressure do not recover the propagated state")
    return {"recovered": coupled.report(back), "absolute_errors": coupled.report(errors, 5),
            "weak_normal_traction": mp.nstr(tractions[0], 20),
            "hypercharge_normal_traction": mp.nstr(tractions[1], 20),
            "modulus_invisible_if_w_equals_b": True}


def solve(p, degree=24, kf=1, nu=5):
    check(type(degree) is int and degree >= 20, "use at least 20 terms for the interval audit")
    result = build(p, degree, kf=kf, nu=nu)
    m, d, wall, waves = result
    eta = clock(m, degree, p)
    old_eta = clock(m, degree-4, p)
    end = readout(m, degree, eta)
    last = readout(wall, degree-1, eta)
    estimates = {
        "stored_quantities": max(abs(end[key]-v) for key, v in readout(m, degree-4, old_eta).items()),
        "wall_rates": max(abs(last[key]-v) for key, v in readout(wall, degree-5, old_eta).items()),
    }
    # Bound the retained invariant coefficients on the whole interval. No
    # assertion is made about the tail beyond the computed degree.
    defects = {key: sum(abs(q[i][0])*eta**i for i in range(1, degree+1))
               for key, q in d.items()}
    start = readout(m, degree, 0)
    check(max(abs(q[0][0]) for key, q in d.items() if key not in ("energy", "tube", "exterior"))
          < mp.mpf("1e-35"), "initial constraints")
    errors = {}
    for i in range(5):
        t = eta*i/4
        check(m["A"].value(degree, t) > p.radius/3 and m["C"].value(degree, t) > 0
              and abs(m["cut_speed"].value(degree, t)) < 1, "length or cut domain lost")
        for key, err in residuals(p, result, degree, t, nu).items():
            errors[key] = max(errors.get(key, 0), err)
    check(max(defects.values()) < mp.mpf("1e-34"), "lost series identity")
    check(max(estimates.values()) < mp.mpf("1e-15") and max(errors.values()) < mp.mpf("1e-14"),
          "refine the finite wave calculation")
    check(last["power"] > 0, "wall orientation")
    check(end["caps"] > 0 and end["other_neutral"] > 0 and end["Q_energy"] > 0
          and end["mass_ratio_squared"] < 1 and end["log_shape"] < 0, "missing response")
    start_wall = readout(wall, degree-1, 0)
    check(mp.almosteq(start_wall["E_Q"], start_wall["radial_Q"]) and
          mp.almosteq(start_wall["w_dot"]/start_wall["b_dot"], mp.mpf(5)/9),
          "causal formation check")
    # The first two shape coefficients vanish. At the wall v=-g, so
    # radial and electric stress cancel to first order in the cap volume.
    volume = 2*mp.pi**2*p.radius**3
    cubic = -p.kappa*start_wall["power"]/(6*volume)
    check(abs(m["pressure_difference"][1][0]/p.radius+start_wall["power"]) < mp.mpf("1e-35")
          and all(abs(m["log_shape"][j][0]) < mp.mpf("1e-35") for j in range(3))
          and mp.almosteq(m["log_shape"][3][0]/p.radius**3, cubic),
          "initial power and cubic shape coefficient disagree")
    for sample in (start, end):
        sample["fractional_mass_shift"] = mp.sqrt(sample["mass_ratio_squared"])-1
        sample["to_each_cap"] = sample["into_caps"]/2
        sample["energy_per_cap"] = sample["caps"]/2
        sample["tube_negative_charge"] = -3*sample["fraction"]
        sample["tube_reference_deficit_charge"] = 3*sample["fraction"]
    profiles = []
    for j in range(5):
        x = j*eta/4
        row = {"depth": x}
        for key, q in zip(("w", "b"), waves[0]):
            row[key] = q.value(degree, eta, x)
            row[key+"_time"] = q.time().value(degree-1, eta, x)
            row[key+"_depth"] = q.depth().value(degree-1, eta, x)
        profiles.append(coupled.report(row))
    return {
        "initial_KF5": kf, "radius_exponent": nu, "conformal_span": mp.nstr(eta, 20),
        "proper_time_cubic_shape_coefficient": mp.nstr(cubic, 20),
        "initial": coupled.report(start, 24), "final": coupled.report(end, 24),
        "wall_right_limit": coupled.report(start_wall), "wall_final": coupled.report(last),
        "profile_inside_front": profiles, "retained_invariant_drift": coupled.report(defects, 5),
        "sampled_absolute_residuals": coupled.report(errors, 6),
        "order_change": coupled.report(estimates, 6),
        "inverse": hindsight(p, end, m, waves, degree, eta),
    }


def audit(path, family):
    with mp.workdps(46):
        p = coupled.parameters(path, family)
        response = solve(p)
        control = solve(p, nu=0)
        check(response["wall_right_limit"] == control["wall_right_limit"]
              and response["final"]["into_caps"] != control["final"]["into_caps"],
              "coefficient variation has no effect")
        return {
            "scope": "causal two-cap field and intrinsic matter with projected metric feedback",
            "assumptions": ["intrinsic variation of a shared trace, empty caps, equal incidence",
                            "unit initial parent coefficient, frozen sigma profile, F=2R",
                            "volume preserving exponential extension of axial shape",
                            "same local scalar and Einstein controls as empty Maxwell run"],
            "method": "total degree 24 vs 20 at fixed proper duration, 46 digits",
            "duration": mp.nstr(p.duration, 18), "normal_speed": "0",
            "radial_front": "x=eta, values shown from the interior, zero ahead",
            "physical_parent_metric_solved": False, "localized_material_wall_selected": False,
            "responding": response, "constant_KF5_control": control,
        }
