"""Charge transport and the pressure required by a moving Hopf cut, optical units."""
import numpy as np
from numpy.polynomial import legendre as L
from scipy.integrate import simpson
from scipy.interpolate import CubicHermiteSpline

from .directional_vertices import frames
from .equilibrium_memory import parts
from .gap_metric import require
from .preparation_waves import Waves
from .recirc_loop import T


def primitive(c):
    """Rowwise integral from y to 1. Argument of the Legendre series is 2y-1."""
    p = -.5*L.legint(c, axis=-1)
    p[..., 0] -= p.sum(axis=-1)
    return p


def at(c, y):
    return L.legval(2*np.asarray(y)-1, c.T, tensor=False)


def roots(c):
    z = L.legroots(c)
    return .5*(1+z.real[(abs(z.imag) < 1.e-8) & (abs(z.real) < 1)])


def capacity(rho):
    """Maximum net excess for any subset, then for a single tube."""
    y = roots(rho)
    values = at(primitive(rho), np.r_[0., y, 1.])
    return abs(np.diff(values)).sum()/2, values.max(), len(y)


def upper(rho, cells=256):
    """Partition Cauchy bound. No zero search or absolute-value quadrature."""
    x, w = L.leggauss(len(rho))
    y = (np.arange(cells)[:, None]+.5*(1+x))/cells
    return .5*np.sqrt((at(rho, y)**2)@(w/2)).mean()


def observe(response, states):
    """Instantaneous continuity flux from the evolving column and a local current check."""
    l = response.layer
    a = l.r.a
    n, m = a.order+1, l.r.size
    scale = Waves(l).scale
    strain, scalar, rates = [], [], []
    for s in states:
        x = s[:l.size]
        left, right, _, _, v, d, *_ = parts(l, s)
        src = l.sources(x)
        first, second, *_ = l.shifted(src[2], left, right, v)
        _, flow = response.stress.evaluate(x, scale*d)
        rates.append(l.rate(x, src, (first-second)/l.unit)+flow)
        strain.append(scale*d)
        scalar.append(src[0])

    def spin(z):
        c = (z[:, :m]+1j*z[:, m:2*m]).reshape(len(z), 2, a.m)
        return c[:, :, :n]@a.u.T, c[:, :, n:]@a.d.T

    def transform(f, degree):
        k = np.arange(degree+1)
        return (f*a.w)@L.legvander(2*a.y-1, degree)*(2*k+1)

    u, d = spin(states)
    du, dd = spin(np.array(rates))
    density = (abs(u)**2+abs(d)**2).sum(axis=1)
    rate = 2*(u.conj()*du+d.conj()*dd).real.sum(axis=1)
    f, df = transform(np.vstack([density, rate]), 2*a.order+a.n).reshape(2, len(states), -1)
    rho, drho = 2*f, 2*df
    rho[:, ::2] = drho[:, ::2] = 0.
    flux, j = primitive(df), primitive(drho)
    # Local first-order radial symbol before the finite Jacobi projection.
    rr = np.array(strain)@np.array(frames(a, 2)[2])[:, 0]
    cross = (u[:, 0].conj()*d[:, 0]-u[:, 1].conj()*d[:, 1]).imag
    local = 4*np.sqrt(a.y*(1-a.y))*(1-rr)*cross
    defect = flux@L.legvander(2*a.y-1, flux.shape[1]-1).T-local
    k = l.r.scalar
    dv = (np.array(scalar)/l.r.gauss)@a.dv[:, k].T
    gauss = transform(4*a.y*(1-a.y)*dv, 2*a.order+a.n+1)
    # Optical Maxwell energy on a time slice, including both circulating fields.
    p = states[:, 2*m:2*m+a.field_order]
    speed = states[:, 2*m+a.field_order:l.size]
    y = a.y
    transverse = y*(speed@a.p.T)**2+4*(1-y)*(p@a.p.T+y*(p@a.dp.T))**2
    energy = (4*y*(1-y)*(a.lam*dv)**2+transverse+transverse[:, ::-1])/(2*a.lam)
    field = primitive(transform(energy, 2*a.field_order+2))
    longitudinal = transform(2*y*(1-y)*a.lam*dv**2, 2*a.field_order+2)
    pointwise = transform(local, 2*a.order+a.n+3)
    check = dict(gauss_coefficients=np.max(abs(primitive(rho)-gauss)),
                 local_column_flux_grid=np.max(abs(defect)),
                 norm_derivative=max(abs(df[:, 0])), max_radial_strain=np.max(abs(rr)))
    require(max(check["gauss_coefficients"], check["norm_derivative"]) < 1.e-9,
            "charge and Gauss reconstructions")
    return dict(f=f, rho=rho, q=primitive(rho), flux=flux, j=j, gauss=gauss, field=field,
                longitudinal=longitudinal, local=pointwise, coupling=a.lam, checks=check)


def central(obs):
    f, j = at(obs["f"], .5), at(obs["j"], .5)
    return dict(q=at(obs["q"], .5), fixed_rate=j, first_density=f,
                least_single_crossing=abs(j)/2, signed_density_y=2*at(L.legder(obs["rho"], axis=1), .5))


def span(a):
    return [min(a), max(a)]


def breathing(t, y, v, section):
    """Inverse momentum and energy balances for the constant-tension control."""
    area = 2*np.sqrt(y*(1-y))
    speed = -v/area
    require(max(abs(speed)) < 1., "timelike optical control")
    gamma = 1/np.sqrt(1-speed**2)
    momentum = area*gamma*speed
    force = 2*(2*y-1)/gamma
    impulse = momentum[-1]-momentum[0]+simpson(force, x=t)
    # A single-valued jump depending on radius alone does zero work on a return.
    curve = CubicHermiteSpline(t, y, v)
    crossings = curve.solve(section, extrapolate=False)
    a = 2*np.sqrt(section*(1-section))
    w = -curve(crossings, 1)/a
    require(len(w) >= 2 and max(abs(w)) < 1., "repeated radius")
    energy = a/np.sqrt(1-w*w)
    idx = [np.argmin(energy), np.argmax(energy)]
    # Ordered pairs on the same section. Any conservative pressure integrates to zero.
    def visits(sign):
        i, j = np.triu_indices(len(w), k=1)
        best = np.argmax(sign*(energy[j]-energy[i]))
        k, b = i[best], j[best]
        return dict(times=crossings[[k, b]], work=energy[b]-energy[k], speeds=w[[k, b]])

    require(len(t) > 64 and (len(t)-1) % 64 == 0, "64 pressure intervals")
    windows = []
    for k in range(0, len(t)-1, (len(t)-1)//64):
        s = slice(k, k+(len(t)-1)//64+1)
        delta = np.diff(momentum[s][[0, -1]])[0]+simpson(force[s], x=t[s])
        windows.append(delta/simpson(area[s], x=t[s]))
    leap = np.diff(momentum[::(len(t)-1)//64])
    # |A_x/gamma| <= 2 even without any interior sampling.
    witness = dict(negative_index=np.argmin(leap), negative_upper=min(leap)+2*T/64,
                   positive_index=np.argmax(leap), positive_lower=max(leap)-2*T/64)
    return dict(impulse_witness=witness, gain=visits(1), loss=visits(-1), mean_jump_64_windows=span(windows),
                required_impulse=impulse, momentum_change=momentum[-1]-momentum[0],
                area_time=simpson(area, x=t), area_mean_jump=impulse/simpson(area, x=t),
                net_work=(area*gamma)[-1]-(area*gamma)[0], same_y=section, visits=len(crossings),
                min_max_work_times=crossings[idx], signed_speeds=w[idx], energy_span=span(energy),
                return_work_range=np.ptp(energy))


def tension(obs, y, target):
    """Magnitude of longitudinal electric tension, distinct from a load discontinuity."""
    area2 = 4*y*(1-y)
    density = at(obs["longitudinal"], y)
    check = 2*area2*density/obs["coupling"]
    q = at(obs["gauss"], y)
    jp, jm = at(obs["local"], y), -at(obs["local"], 1-y)
    return dict(energy_density=span(density), scaled_by_area_squared=span(check/target**2),
                charge_square_error=max(abs(check-q**2)),
                current_discrepancy=max(abs(jp-jm-at(obs["j"], y))))


def follow(obs, target, section):
    """Largest y solution. Verify uniqueness on the upper half at every sample."""
    cuts = []
    for q in obs["q"]:
        a = roots(L.legsub(q, [target]))
        require(len(a) == 2 and min(a) < .5 < max(a), "one tube on each side")
        cuts.append(max(a))
    y = np.array(cuts)
    t = np.linspace(0, T, len(y))
    rho, j = at(obs["rho"], y), at(obs["j"], y)
    f, g = (at(obs["f"], z) for z in (y, 1-y))
    jp, jm = at(obs["flux"], y), -at(obs["flux"], 1-y)
    require(min(rho) > 0, "regular outer branch")
    v = j/rho
    through = jm-v*g
    floor = abs(g*jp-f*jm)/(f+g)
    rel = v/(2*np.sqrt(y*(1-y)))
    fminus = at(primitive(obs["f"]), 1-y)
    compensation = obs["f"][:, 0]-fminus
    field = at(obs["field"], y)
    residual = max(max(abs(jp-v*f-through)), max(abs(at(obs["gauss"], y)-target)))
    require(residual < 1.e-9, "moving Gauss and relative flux")
    out = dict(target=target, longitudinal=tension(obs, y, target), y=span(y), min_net_density=min(rho),
               max_speed=max(abs(rel)), gauss_and_flux_error=residual,
               inside_compensation=span(compensation), max_abs_exchange=max(abs(through)),
               peak_least_crossing=max(floor), maxwell_energy=span(field),
               integrated_absolute_exchange=simpson(abs(through), x=t),
               integrated_signed_exchange=simpson(through, x=t),
               balance_error=abs(simpson(through, x=t)-np.diff(compensation[[0, -1]])[0]),
               pressure=breathing(t, y, v, section))
    return out, dict(y=y, speed=-rel, through=through, field=field, compensation=compensation)


def material(obs, target, section):
    """Transport by the total occupation current, with no use of a desired net charge."""
    even = 2*obs["f"]
    even[:, 1::2] = 0.
    mass = primitive(even)
    cuts = [roots(L.legsub(m, [target])) for m in mass]
    require(all(len(a) == 1 for a in cuts), "one total-occupation tube")
    y = np.array(cuts)[:, 0]
    f, g = at(obs["f"], y), at(obs["f"], 1-y)
    jp, jm = at(obs["flux"], y), -at(obs["flux"], 1-y)
    v = (jp+jm)/(f+g)
    q = at(obs["gauss"], y)
    minority = obs["f"][:, 0]-at(primitive(obs["f"]), 1-y)
    dq = 2*(jp*g-jm*f)/(f+g)
    rel = v/(2*np.sqrt(y*(1-y)))
    check = max(abs(q+2*minority-target))
    require(check < 1.e-9, "material deficit from minority occupation")
    return dict(total=target, y=span(y), q=span(q), fractional_deficit=span(2*minority/target),
                longitudinal=tension(obs, y, target),
                pressure=breathing(np.linspace(0., T, len(y)), y, v, section),
                consistency=check, max_speed=max(abs(rel)), max_charge_rate=max(abs(dq)),
                gauss_rate_error=max(abs(dq-at(obs["j"], y)+at(obs["rho"], y)*v))), q


def stress_test(obs, i, target=.7):
    """All regular toroidal cuts meeting this charge at a common instant."""
    y = roots(L.legsub(obs["q"][i], [target]))
    require(len(y) == 2, "paired cuts")
    v = at(obs["j"][i], y)/at(obs["rho"][i], y)
    return dict(target=target, phase=i/(len(obs["f"])-1), y=y, dx_dt=-v/(2*np.sqrt(y*(1-y))))


def trip(response, states):
    obs = observe(response, states)
    every, tube, count = np.array([capacity(c) for c in obs["rho"]]).T
    i = np.argmin(every)
    bound = upper(obs["rho"][i])
    require(every[i]-1.e-10 <= bound < every[i]+.001, "independent total variation bound")
    center = central(obs)
    trace = dict(arbitrary=every, tube=tube, center=center["q"], center_rate=center["fixed_rate"])
    summary = dict(checks=obs["checks"], center=span(center["q"]), tube=span(tube),
                   sign_roots=span(count), arbitrary=span(every), snapshot_index=i,
                   cell_cauchy_bound=bound, speed_test=stress_test(obs, (len(states)-1)*119//384))
    for label, target, section in (("quarter", .25, .95), ("half", .5, .9)):
        row, z = follow(obs, target, section)
        row["material"], z["material_q"] = material(obs, target, section)
        summary[label] = row
        trace[label] = z
    a, b = trace["quarter"]["y"], trace["half"]["y"]
    require(min(a-b) > 0, "nested enclosures")
    annulus = at(obs["q"], b)-at(obs["q"], a)
    summary["annulus"] = dict(min_dy=min(a-b), error=max(abs(annulus-.25)),
                              maxwell_energy=span(trace["half"]["field"]-trace["quarter"]["field"]))
    return summary, trace
