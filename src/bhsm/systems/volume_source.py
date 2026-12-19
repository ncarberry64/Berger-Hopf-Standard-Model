"""Weak variation of one particle state observed through a normal mode.

The variation is conditional on the five projected Dirac coefficients,
a single intrinsic matter functional of them, and fixed canonical data.
All integrands sum two equal reflected caps. See docs/volume_source.md.
"""
from dataclasses import dataclass

import mpmath as mp

from . import coupled
from .phase_bounds import check


@dataclass(frozen=True)
class Orbit:
    lapse: object
    radial: object
    eta: object
    a: object
    c: object
    w: object
    b: object
    carrier: object = 1
    reciprocal: bool = False

    def coefficients(self):
        y = self.lapse/self.c
        return (self.lapse, self.c*self.lapse/self.a**2, y, y*self.w, y*self.b)

    def weight(self):
        density = self.radial*mp.sin(self.eta)**2*self.carrier**2
        return density*mp.cos(self.eta)**2 if self.reciprocal else density


@dataclass(frozen=True)
class Projection:
    lapse: object
    X: object
    Y: object
    W: object
    B: object

    def intrinsic(self):
        return (self.lapse/mp.sqrt(self.X*self.Y), self.lapse/self.Y,
                self.W/self.Y, self.B/self.Y)

    def evaluate(self, u, p):
        return coupled.matter(*self.intrinsic(), u, p)


def project(rows):
    """Integrate with a fixed quadrature measure, varying the normalized mode."""
    samples = [(dx*q.weight(), q.coefficients()) for dx, q in rows]
    norm = sum(weight for weight, _ in samples)
    return Projection(*(sum(weight*cs[j] for weight, cs in samples)/norm for j in range(5)))


def variation(orbit, normalization, projected, matter):
    """Per dx derivative of N_eff H_m. Length and lapse variations are logarithmic.

    Pressure densities have the opposite sign to the Hamiltonian variation.
    The profile force is dH/df, where f is the material angle, not a log.
    """
    L, X, Y = projected.lapse, projected.X, projected.Y
    _, _, w, b = projected.intrinsic()
    n, x, y, _, _ = orbit.coefficients()
    e, pt, pl = (matter[k] for k in ("matter", "Pt", "Pl"))
    d3, dy = matter["sources"]
    P = orbit.weight()/normalization
    d0 = n*(e-2*pt-pl)
    dt = L*x/X*pt
    dl = L*y/Y*(pt+pl+(orbit.w-w)*d3+(orbit.b-b)*dy)
    energy = d0+dt+dl
    pressure = P*(L*e-energy)
    response = 4*mp.cot(2*orbit.eta) if orbit.reciprocal else 2*mp.cot(orbit.eta)
    return {
        "measure": P, "lapse_energy": P*energy, "P_t": P*dt, "P_l": P*(dl-dt),
        "P_x": pressure, "eta_source": -response*pressure,
        "D3": P*L*y/Y*d3, "DY": P*L*y/Y*dy,
    }


def localization(x):
    return 1-4*((x+mp.sin(2*x)/2)/mp.pi)**2


def density_at(x, radius, shape, q3, qy, carried=False, reciprocal=False):
    """One regular test mode u=q cos²x on the horizontal exponential lift."""
    z = mp.cos(x)
    f = z*z
    return Orbit(mp.mpf(1), radius, mp.pi/4-x/2,
                 radius*z*mp.exp(-shape*f/3), radius*z*mp.exp(2*shape*f/3), f*q3, f*qy, localization(x) if carried else 1, reciprocal)


def moment(j):
    """Integral of P sec(x) cos(x)^(2j) on 0 <= x <= pi/2."""
    check(type(j) is int and j >= 0, "nonnegative moment index")
    if j == 0:
        return 2*mp.log(2)/(mp.pi-2)
    cosine = mp.mpf(1)
    for k in range(1, j):
        cosine *= mp.mpf(2*k)/(2*k+1)
    return 2*(cosine-mp.mpf(1)/(2*j))/(mp.pi-2)


def carried_moments(order=48, count=28, reciprocal=False):
    """Normalized probability and spatial moments after multiplying each amplitude by Lambda."""
    nodes, weights = mp.gauss_quadrature(order, "legendre")
    rows = []
    for z, w in zip(nodes, weights):
        x = (z+1)*mp.pi/4
        co = mp.cos(x)
        factor = 4/mp.pi if reciprocal else 2/((mp.pi-2)*(1+mp.sin(x)))
        prob = w*mp.pi/4*factor*co**2*localization(x)**2
        rows.append((prob, co))
    norm = sum(v for v, _ in rows)
    return norm, tuple(sum(v*a**(2*j-1) for v, a in rows)/norm for j in range(count))


def transform(z, j=0, moments=None):
    """G_j(z) on the near-round domain. Taylor tail bounded by G_0(0) e^|z| |z|^25/25!."""
    check(abs(z) < mp.mpf("0.1"), "use a wider quadrature outside this chart")
    return mp.polyval([(moment(j+k) if moments is None else moments[j+k])/mp.factorial(k)
                       for k in range(24, -1, -1)], z)


def invert(A, C, w, b, moments=None):
    """Recover the two lengths and lowest regular field amplitudes in this chart."""
    check(A > 0 and C > 0 and abs(mp.log(C/A)) < mp.mpf("0.02"), "near-round lengths required")
    def G(z, j=0):
        return transform(z, j, moments)

    target = mp.log(C/A)
    s = target
    for _ in range(6):
        x, y = G(4*s/3), G(-2*s/3)
        slope = (2*G(4*s/3, 1)/x+G(-2*s/3, 1)/y)/3
        s -= (mp.log(x/y)/2-target)/slope
    x, y = G(4*s/3), G(-2*s/3)
    radius = C*y
    overlap = G(-2*s/3, 1)/y
    projected = Projection(mp.mpf(1), x/radius, y/radius, w*y/radius, b*y/radius)
    return radius, s, w/overlap, b/overlap, projected


def cone_bound(saved, probability_norm=1):
    """Maximum projected contribution supported behind the *old* moving front.

    Uses no reconstruction of the five plotted samples. Cauchy-Schwarz is
    applied to the whole depth interval using the saved radial field energy.
    The factor of two below is conservative against printed rounding.
    """
    end = saved["final"]
    t = mp.mpf(saved["conformal_span"])
    r, s, kf, energy = (mp.mpf(end[k]) for k in ("mean_radius", "log_shape", "KF5", "radial"))
    check(0 < t < mp.pi/4 and min(r, kf, energy) > 0, "invalid saved cone")
    W = 1-4*((t+mp.sin(2*t)/2)/mp.pi)**2
    weight = 2*mp.exp(4*abs(s)/3)/((mp.pi-2)*mp.cos(t)*probability_norm)
    out = {}
    for key, trace in (("w", mp.mpf(2)), ("b", mp.mpf(10)/3)):
        z_min = 4*mp.pi**2*r*kf*trace*W*mp.cos(t)*mp.exp(-4*abs(s)/3)
        upper = 2*weight*mp.sqrt(2*r*energy/z_min)*(2*t*mp.sqrt(t)/3)
        actual = abs(mp.mpf(end[key]))
        check(upper < actual, "old trace is not excluded by this bound")
        out[key] = coupled.report({"old_absolute_wall_value": actual,
                                   "projected_ceiling_with_factor_two": upper,
                                   "ceiling_over_old": upper/actual})
    return out


def recover(sample, p, moments=None, probability_norm=1, reciprocal=False):
    """Treat one saved set of intrinsic readings as targets, not a new trajectory."""
    A, C, w, b = (mp.mpf(sample[key]) for key in ("A", "C", "w", "b"))
    u = tuple(mp.mpf(sample[f"state_{i}"]) for i in range(13))
    r, s, qw, qb, obs = invert(A, C, w, b, moments)
    m = obs.evaluate(u, p)
    norm = r*probability_norm*(mp.pi/16 if reciprocal else (mp.pi-2)/4)

    def at(x):
        return density_at(x, r, s, qw, qb, moments is not None, reciprocal)

    def values(x):
        return variation(at(x), norm, obs, m)

    nodes, weights = mp.gauss_quadrature(44, "legendre")
    pairs = [(d*mp.pi/4, at((z+1)*mp.pi/4)) for z, d in zip(nodes, weights)]
    check_projection = project(pairs)
    error = max(abs(q-v) for q, v in zip(check_projection.intrinsic(), (A, C, w, b)))
    rows = [(dx, variation(o, norm, obs, m)) for dx, o in pairs]
    sums = {key: sum(dx*row[key] for dx, row in rows) for key in rows[0][1]}
    targets = {"measure": mp.mpf(1), "lapse_energy": m["matter"], "P_t": m["Pt"],
               "P_l": m["Pl"], "P_x": 0, "D3": m["sources"][0], "DY": m["sources"][1]}
    error = max(error, *(abs(sums[k]-v) for k, v in targets.items()))
    check(error < mp.mpf("1e-32"), "inverse or variational sum rules")
    check(abs(m["matter"]-mp.mpf(sample["matter"])) < mp.mpf("1e-20"), "saved matter mismatch")
    profile = {}
    balance = 0
    for j in (0, 1, 2, 3, 4, 5):
        x = j*mp.pi/12
        q, row = at(x), values(x)
        def derivative(attr):
            return mp.diff(lambda t: getattr(at(t), attr), x)
        residual = (mp.diff(lambda t: values(t)["P_x"], x)
                    -2*row["P_t"]*derivative("a")/q.a-row["P_l"]*derivative("c")/q.c
                    +row["D3"]*derivative("w")+row["DY"]*derivative("b")
                    +row["eta_source"]*derivative("eta")
                    -2*row["P_x"]*derivative("carrier")/q.carrier)
        balance = max(balance, abs(residual))
        profile[str(j)] = coupled.report(row)
    check(balance < mp.mpf("1e-35"), "radial identity")
    return {
        "inverse": coupled.report({"parent_radius": r, "parent_log_shape": s,
                                  "w_amplitude": qw, "b_amplitude": qb,
                                  "ratio_to_saved_mean_radius": r/mp.mpf(sample["mean_radius"])}),
        "integrated": coupled.report(sums), "profile_at_j_pi_over_12": profile,
        "projection_and_integral_error": mp.nstr(error, 6),
        "radial_identity_error": mp.nstr(balance, 6),
        "junction": {"gauge_normal_sum": "0", "metric_normal_jump": "0",
                     "pressure_difference_between_faces": "0", "localized_sheet": False},
    }


def audit(saved, p, carried=False, reciprocal=False):
    parent = saved["results"]["parent"]["responding"]
    check(not reciprocal or carried, "reciprocal control includes the amplitude multiplier")
    norm, moments = carried_moments(reciprocal=reciprocal) if carried else (1, None)
    initial, final = (recover(parent[key], p, moments, norm, reciprocal) for key in ("initial", "final"))
    g0, g1 = moments[:2] if carried else (moment(0), moment(1))
    return {
        "scope": "conditional shared projection of one intrinsic Hamiltonian",
        "initial": initial, "final": final, "old_cone": cone_bound(parent, norm),
        "carrier_on_amplitude": carried, "reciprocal_density": reciprocal,
        "surviving_norm_squared": mp.nstr(norm, 20),
        "round_spatial_moment": mp.nstr(g0, 20),
        "regular_probe_factor": mp.nstr(g1/g0, 20),
        "old_matter_used_once": True, "fixed_old_parent_reproduces_readings": False,
        "normal_matter_equation_solved": False, "physical_projection_selected": False,
    }
