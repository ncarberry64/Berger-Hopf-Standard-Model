"""Finite variational comparison with distributed matter and a smooth gauge join.

The angularly invariant radial modes vanish quadratically at the pole and
have zero normal derivative at the median. The weak force is a volume
integral. Increasing this trial space is a sensitivity test, not a proof of
a regular solution at the singular tip.
"""
import mpmath as mp

from . import axis_gravity, coupled, volume_source
from .phase_bounds import check


def dot(a, b):
    return sum(x*y for x, y in zip(a, b, strict=True))


def mul(a, v):
    return tuple(dot(row, v) for row in a)


def quadratic(v, a):
    return dot(v, mul(a, v))


def add_scaled(u, v, h):
    return tuple(a+b*h for a, b in zip(u, v, strict=True))


class Basis:
    """Integrals for f^j, f=cos² x, j=1,...,count on a pair of reflected caps."""
    def __init__(self, count, nodes=48, *, carried=False, reciprocal=False):
        check(type(count) is int and 1 <= count <= 12 and nodes >= 32, "invalid test basis")
        self.count = count
        check(not reciprocal or carried, "reciprocal test needs carrier")
        self.carried = carried
        self.reciprocal = reciprocal
        if carried:
            self.norm, self.g = volume_source.carried_moments(nodes, count+9, reciprocal)
        else:
            self.norm = mp.mpf(1)
            self.g = [volume_source.moment(j) for j in range(count+9)]
        points, weights = mp.gauss_quadrature(nodes, "legendre")
        table = []
        for z, weight in zip(points, weights):
            x = (z+1)*mp.pi/4
            sigma = -(x+mp.sin(2*x)/2)/mp.pi
            table.append((mp.cos(x)**2, weight*mp.pi/4*mp.cos(x)*(1-4*sigma**2)))
        self.b = [sum(w*f**j for f, w in table) for j in range(2*count+9)]
        self.powers = tuple(range(1, count+1))

    def coefficients(self, s):
        """Near-round exponentials expanded through order 7, derivatives of the same sums."""
        check(abs(s) < mp.mpf("1e-5"), "outside near-round source chart")

        def transform(seq, z):
            coef = [z**j/mp.factorial(j) for j in range(8)]
            return [dot(seq[i:i+8], coef) for i in range(len(seq)-7)], [
                dot(seq[i+1:i+8], coef[:-1]) for i in range(len(seq)-7)]

        g, dg = transform(self.g, -2*s/3)
        G, dG = transform(self.g, 4*s/3)
        y, x = g[0], G[0]
        beta = tuple(g[i]/y for i in self.powers)
        dbeta = tuple(-2*(dg[i]-b*dg[0])/(3*y) for i, b in zip(self.powers, beta))
        logx, logy = 4*dG[0]/(3*x), -2*dg[0]/(3*y)
        angle = mp.log(x/y)/2
        slope = (logx-logy)/2
        radius_ratio = mp.root(x*y*y, 3)
        radius_slope = (logx+2*logy)/3
        m, dm = transform(self.b, -4*s/3)
        b, db = transform(self.b, 4*s/3)

        def matrix(entry):
            return tuple(tuple(entry(i, j, i+j) for j in self.powers) for i in self.powers)

        mass = matrix(lambda i, j, k: m[k])
        dmass = matrix(lambda i, j, k: -4*dm[k]/3)
        stiffness = matrix(lambda i, j, k: 4*(i*j*(m[k-1]-m[k])+b[k-1]))
        dstiffness = matrix(lambda i, j, k: 16*(-i*j*(dm[k-1]-dm[k])+db[k-1])/3)
        return (angle, slope, radius_ratio, radius_slope, beta, dbeta,
                mass, dmass, stiffness, dstiffness)


def initial(p, basis):
    """Formation at the observable radius, with the inverse parent size."""
    spin = coupled.initial(p, seed=0)
    return (p.radius, mp.mpf(0), *spin[2:4], *spin[8:21], *((mp.mpf(0),)*(4*basis.count+6)))


def evaluate(state, p, basis):
    """Canonical gauge amplitudes and momenta, intrinsic geometry and matter, six work registers."""
    r, s, h, k = state[:4]
    u = state[4:17]
    n = basis.count
    (angle, slope, ratio, dlog, beta, dbeta, M, dM, K, dK) = basis.coefficients(s)
    R = ratio*r
    A, C = r*mp.exp(-angle/3), r*mp.exp(2*angle/3)
    q = [state[17+i*n:17+(i+1)*n] for i in (0, 1)]
    momenta = [state[17+i*n:17+(i+1)*n] for i in (2, 3)]
    w, b = (dot(beta, qi) for qi in q)
    parent_initial = basis.g[0]*p.radius
    kf = (R/parent_initial)**5
    m = coupled.matter(A, C, w, b, u, p)
    speed, forces = [], []
    kinetic = magnetic = angle_energy = mixed = gain = 0
    radial_force = []
    for qi, pi, d, z in zip(q, momenta, m["sources"], (mp.mpf(2), mp.mpf(10)/3)):
        scale = 4*mp.pi**2*z*kf
        velocity = tuple(mp.lu_solve(mp.matrix(M), mp.matrix(pi))/(R**2*scale))
        force = tuple(-scale*field-d*overlap for field, overlap in zip(mul(K, qi), beta))
        speed.extend(velocity)
        forces.extend(force)
        kinetic += dot(velocity, pi)/2
        magnetic += scale*quadratic(qi, K)/2
        angle_energy += scale*(quadratic(qi, dK)-R**2*quadratic(velocity, dM))/2
        mixed += d*dot(dbeta, qi)
        gain -= d*dot(beta, velocity)
        radial_force.append(-d*beta[0])

    # At fixed projected mean radius, changing the parent shape also changes
    # its mean radius and the current weights. Keep both chain rule terms.
    trace = 7*kinetic-5*magnetic
    anisotropy = -3*(angle_energy-trace*dlog+mixed)/(2*slope)
    pt = m["Pt"]+(trace-anisotropy)/3
    pl = m["Pl"]+(trace+2*anisotropy)/3
    total = m["matter"]+kinetic+magnetic
    _, _, dh, dk = coupled.geometry(A, C, h, k, total, pt, pl, p)
    H = (2*h+k)/3
    ds = (k-h)/slope
    work = -2*h*pt-k*pl
    cap_work = -(H+dlog*ds)*trace+angle_energy*ds
    frac, df, wall_speed = coupled.local_cut(A, h, p)
    # Inside/outside refer to the projected intrinsic matter only.
    tube_work = frac*(-2*h*m["Pt"]-k*m["Pl"]+mixed*ds)
    derivatives = (r*H, ds, dh, dk, *m["du"], *speed, *forces,
                   work, cap_work, gain, tube_work, -df*m["matter"], frac*gain)
    return derivatives, {
        "parent_radius": R, "intrinsic_radius": r, "intrinsic_log_shape": angle,
        "parent_log_shape": s, "A": A, "C": C, "h": h, "k": k, "w": w, "b": b,
        "median_w": sum(q[0]), "median_b": sum(q[1]), "KF5": kf,
        "electric_current": m["electric_current"], "fractional_mass_shift": mp.sqrt(u[0]**2+u[1]**2)-1,
        "matter": m["matter"], "electric": kinetic, "magnetic_and_depth": magnetic,
        "field": kinetic+magnetic, "energy": total, "Pt": pt, "Pl": pl,
        "pressure_difference": pl-pt, "projection_pressure_difference": -3*mixed/(2*slope),
        "power_to_field": gain, "tube": frac*m["matter"], "exterior": (1-frac)*m["matter"],
        "cut_speed": wall_speed, "charge": m["twice_total_T3"], "momentum": m["axial_momentum"],
        "purity": max(abs(dot(u[i:i+3], u[i:i+3])-1) for i in (4, 7, 10)),
        "constraint": axis_gravity.constraint(A, C, h, k, total/m["V"], p.kappa),
        "first_force_w": radial_force[0], "first_force_b": radial_force[1],
    }


def integrate(p, basis, steps):
    check(type(steps) is int and steps > 0, "step count")
    state = initial(p, basis)
    dt = p.duration/steps
    _, before = evaluate(state, p, basis)
    drift = {}
    for _ in range(steps):
        a = evaluate(state, p, basis)[0]
        b = evaluate(add_scaled(state, a, dt/2), p, basis)[0]
        c = evaluate(add_scaled(state, b, dt/2), p, basis)[0]
        d = evaluate(add_scaled(state, c, dt), p, basis)[0]
        state = tuple(x+dt*(i+2*j+2*k+l)/6 for x, i, j, k, l in zip(state, a, b, c, d, strict=True))
        _, end = evaluate(state, p, basis)
        check(end["A"] > p.radius/3 and end["C"] > 0 and abs(end["cut_speed"]) < 1,
              "lost tube or metric domain")
        work, cap_work, gain, tube_work, sweep, tube_gain = state[-6:]
        change = {key: end[key]-before[key] for key in ("energy", "matter", "tube", "exterior")}
        errors = {
            "energy": change["energy"]-work,
            "field": end["field"]-gain-cap_work,
            "matter": change["matter"]+gain-work+cap_work,
            "tube": change["tube"]-tube_work+sweep+tube_gain,
            "exterior": change["exterior"]-work+cap_work+tube_work-sweep+gain-tube_gain,
            **{key: end[key] for key in ("charge", "momentum", "purity", "constraint")},
        }
        for key, value in errors.items():
            drift[key] = max(drift.get(key, 0), abs(value))
    return state, before, end, drift


def gain(basis):
    """Squared kinetic norm of the projected acceleration with structural factors removed."""
    _, _, _, _, beta, _, M, *_ = basis.coefficients(mp.mpf(0))
    return dot(beta, mp.lu_solve(mp.matrix(M), mp.matrix(beta)))


def audit(p, saved, carried, reciprocal=False):
    """Time refinement is separate from enrichment of the normal trial space."""
    from . import material_reaction, wall_measure

    rows = {}
    start = saved["results"]["parent"]["responding"]["initial"]
    initial = {}
    previous = 0
    for count in (1, 3, 6, 9):
        basis = Basis(count, carried=carried, reciprocal=reciprocal)
        coarse = integrate(p, basis, 8)[0]
        state, first, end, drift = integrate(p, basis, 16)
        error = max(abs(x-y) for x, y in zip(coarse, state, strict=True))
        check(error < mp.mpf("1e-14") and max(drift.values()) < mp.mpf("1e-20"),
              "refine distributed time evolution")
        check(max(abs(first[k]-mp.mpf(start[k])) for k in
                  ("A", "C", "h", "k", "electric_current", "matter", "Pt", "Pl"))
              < mp.mpf("1e-20"), "formation data changed")
        check(end["field"] > 0 and end["fractional_mass_shift"] < 0
              and end["intrinsic_log_shape"] < 0, "missing coupled response")
        resolved = gain(basis)
        check(resolved > previous, "expected nested basis gain")
        previous = resolved
        work_names = ("total_work", "cap_work", "matter_to_field", "tube_work", "outward_sweep",
                      "tube_to_field")
        rows[str(count)] = {
            "final": coupled.report(end, 20), "integrals": coupled.report(dict(zip(work_names, state[-6:]))),
            "max_absolute_defects": coupled.report(drift, 5), "step_change": mp.nstr(error, 6),
            "resolved_launch_gain": mp.nstr(resolved, 15),
        }
        if count == 9:
            initial = coupled.report(first, 20)
            rows[str(count)]["state"] = [mp.nstr(q, 32) for q in state]
            reaction = material_reaction.readout(state, end, basis, p)

    R = p.radius*basis.g[0]
    # The free source at formation is independent of the finite field basis.
    S = -first["electric_current"]/2
    spatial_load = (S/(2*p.radius), 3*S/(2*p.radius))
    prefactor = sum(d*d/z for d, z in zip(spatial_load, (mp.mpf(2), mp.mpf(10)/3)))/(4*mp.pi**2)
    if carried:
        def integrand(x):
            factor = 4/mp.pi if reciprocal else 2/((mp.pi-2)*(1+mp.sin(x)))
            shape = factor/(basis.norm*basis.g[0])
            return shape**2*mp.cos(x)*volume_source.localization(x)**3
        exact = material_reaction.integral(integrand, material_reaction.rule(48), mp.pi/2)
        for row in rows.values():
            ratio = mp.mpf(row["resolved_launch_gain"])/exact
            check(0 < ratio < 1, "kinetic projection exceeds full gain")
            row["unresolved_fraction_of_squared_acceleration"] = mp.nstr(1-ratio, 10)
        launch = {
            "frozen_continuum_gain": mp.nstr(exact, 20),
            "proper_energy_leading_power": 2,
            "proper_energy_leading_coefficient": mp.nstr(prefactor*exact/(2*R**2), 20),
        }
    else:
        coefficient = prefactor*wall_measure.energy_slope()/(R*basis.g[0]**2)
        launch = {
            "frozen_continuum_gain": "divergent",
            "proper_energy_leading_power": 1,
            "proper_energy_leading_coefficient": mp.nstr(coefficient, 20),
        }
    return {
        "carrier_on_amplitude": carried, "reciprocal_density": reciprocal, "launch": launch, "initial": initial, "modes": rows,
        "final_material_source_9_modes": reaction, "normal_interface_flux": "0",
        "scope": "finite regular radial modes and projected Einstein feedback, fixed eta",
        "method": "46 decimal digits, 48 Gauss nodes, RK4 at 8 and 16 steps",
        "continuum_convergence_claimed": False, "physical_parent_equations_solved": False,
    }
