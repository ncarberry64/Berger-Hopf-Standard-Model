"""Redirected normal impulse and magnetic flux through moving occupation tubes."""
import numpy as np

from .circulation_moving import basis
from .gap_metric import require
from .identity_flux import at, observe, primitive, roots
from .parent_stationary_energy import model
from .pattern_closure import instantaneous
from .recirc_loop import T
from .sustain_history import ARMS


def response(side, s, w):
    """Pressure and derivative per incident intensity. +1 inside, -1 outside."""
    require(abs(side) == 1 and abs(w) < 1, "timelike scattering face")
    incidence = np.maximum(side*(s-w), 0.)
    return (2*side*incidence**2/(1-w*w),
            -4*incidence*(1-w*s)/(1-w*w)**2)


def linear(sky, rays, side):
    """Rest pressure, normal damping and tilt vector on an incoming angular patch.

    sky includes the solid angle weights. The last component of a ray is outward.
    """
    s = rays[:, -1]
    p, d = response(side, s, 0.)
    return sky@p, -sky@d, -(sky*d)@rays[:, :-1]


def required_work(identity, name):
    """Additional return work per intensity for an equal isotropic incident floor."""
    record = identity["cases"]["e"][name]["pressure"]
    saved = identity["native_trace"][name]
    start, stop = record["gain"]["times"]
    y = np.array(saved["y"])
    t = np.linspace(0., T, len(y))
    keep = (start < t) & (t < stop)
    times = np.r_[start, t[keep], stop]
    a = np.r_[record["same_y"], y[keep], record["same_y"]]
    # A <= 1 gives a simple bound. A <= max A along a causal path gives a sharper one.
    dt = np.diff(times)
    x = np.arccos(np.sqrt(a))
    require(np.all(abs(np.diff(x)) < dt), "timelike samples")
    nearest = (x[1:]+x[:-1])/2
    radius = (dt-abs(np.diff(x)))/2
    # x(t) lies between (x0+x1-dt)/2 and (x0+x1+dt)/2.
    best = np.clip(np.pi/4, nearest-dt/2, nearest+dt/2)
    peak = np.sin(2*best)
    mean = abs(np.diff(a))/dt/peak
    require(max(mean) < 1 and min(radius) > 0, "regular optical sweep")
    # Jensen in |w| under normalized A dt, then use the upper bound on integral A dt.
    floor = 2*peak*dt*mean**2*(1+mean**2/3)/(1-mean**2)
    return dict(positive_work=record["gain"]["work"], crossing_times=[start, stop],
                isotropic_cost_lower=float(sum(floor)),
                elementary_lower=float(2*sum(np.diff(a)**2/dt)))


def disk(b, db, p, dp, coupling):
    """Meridional disk, signed flux and two magnetic energies on the optical chart."""
    require(0 < b < 1 and coupling > 0, "regular disk")
    # B_i squared has degree at most 2*len(p)-1. Use one additional Gauss node.
    x, w = np.polynomial.legendre.leggauss(len(p)+1)
    z = np.r_[b*(x+1)/2, b]

    def field(s):
        q, d = basis(s, 1, 0, len(p))
        return q, 2*np.sqrt(1-s)[:, None]*(q+s[:, None]*d)

    def magnetic(mat):
        mode, rate = mat@p, mat@dp
        density = mode**2/(2*coupling)
        avg = .5*w@density[:-1]
        partial = .5*w@(mode[:-1]*rate[:-1])/coupling
        change = partial+db/b*(density[-1]-avg)
        return avg, change

    q, first = field(z)
    _, second = field(1-z)
    energy = np.array([magnetic(first), magnetic(second)])
    area = b/(1+np.sqrt(1-b))
    darea = db/(2*np.sqrt(1-b))
    through = b*(q[-1]@p)
    rim = first[-1]@p
    partial = b*(q[-1]@dp)
    sweep = rim*darea
    direct = .5*b*w@((first[:-1]@p)/(2*np.sqrt(1-z[:-1])))
    require(abs(direct-through) < 1.e-12, "Stokes through the moving disk")
    return dict(y=float(1-b), volume_rate=float(db/b), disk_rate=float(darea/area),
                flux_over_2pi=float(through), fixed_flux_derivative_over_2pi=float(partial),
                swept_flux_derivative_over_2pi=float(sweep), mean_signed_field=float(through/area),
                rim_field=float(rim), flux_rate=float((partial+sweep)/through),
                field_rate=float((partial+sweep)/through-darea/area),
                energy_density=energy[:, 0].tolist(), energy_density_derivative=energy[:, 1].tolist(),
                energy_density_rate=(energy[:, 1]/energy[:, 0]).tolist(),
                total_density_rate=float(energy[:, 1].sum()/energy[:, 0].sum()))


def magnetic_cuts(response_model, state, obs, i):
    """At one saved time take material markers and all resolved interior current zeros."""
    l = response_model.layer
    column = state[:l.size]
    dc = instantaneous(response_model, state, column)[1]
    _, _, p, canonical = l.r.unpack(column)
    dp = l.r.unpack(dc)[2]
    density = 2*obs["f"][i]
    density[1::2] = 0.
    mass = primitive(density)

    def total(field):
        current = 2*obs[field][i]
        current[::2] = 0.
        return current

    def interior(current):
        y = roots(current)
        return y[(y > .5+1.e-6) & (y < 1-1.e-6)]

    current = total("flux")
    zeros = interior(current)
    other = interior(total("local"))
    require(len(zeros) == len(other) == 2, "two resolved interior zeros")
    positions = []
    for value in (.25, .50, .75):
        y = roots(np.polynomial.legendre.legsub(mass, [value]))
        require(len(y) == 1, "single material cut")
        positions.append(y[0])

    def read(a):
        da = at(current, a)/at(density, a)
        row = disk(1-a, -da, p, dp, l.r.a.lam)
        speed = -da/(2*np.sqrt(a*(1-a)))
        require(abs(speed) < 1, "timelike at saved cut")
        return dict(**row, occupancy=float(at(mass, a)), speed=float(speed),
                    net_charge=float(at(obs["q"][i], a)), net_rate=float(
                        at(obs["j"][i], a)-da*at(obs["rho"][i], a)))

    return dict(occupations=[read(z) for z in positions], stationary=[read(z) for z in zeros],
                local_zero_shift=float(max(abs(other-zeros))),
                field_rate_correction=float(max(abs(dp-canonical))))


def audit(electron, identity, restart):
    """Reuse existing pressure work intervals and all five 1431 states, no evolution."""
    require(restart["turns"] == identity["turns"] == 1431 and set(restart["comparisons"]) == set(ARMS),
            "saved pressure and charged inventories")
    rows = {"e": restart["trials"]["e"], **restart["comparisons"]}
    spec = rows["e"]["model"]
    require(all(row["turns"] == 1431 and row["model"] == spec for row in rows.values()),
            "same optical stop")
    response_model = model(electron, spec["mu"])
    states = np.array([c["state"] for c in rows.values()])
    obs = observe(response_model, states)
    return dict(status="conditional maintained inflow and moving magnetic disk tests",
                assumptions=["fixed incident angular distributions, specular normal reflection",
                             "pressure work in unit reference optical chart per tension",
                             "occupation motion independent of the magnetic flux",
                             "instantaneous magnetic readings on saved reference cuts only"],
                work={k: required_work(identity, k) for k in ("quarter", "half")},
                field={k: magnetic_cuts(response_model, states[i], obs, i)
                       for i, k in enumerate(rows)},
                empirical_reference=None, relative_error=None, physical_prediction=False,
                pressure_law_selected=False, magnetic_origin_derived=False)
