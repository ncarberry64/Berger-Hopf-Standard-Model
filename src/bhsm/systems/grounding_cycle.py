"""Energy, magnetic geometry and return through one new trip on the saved charged histories."""
import numpy as np
from scipy.interpolate import make_interp_spline

from . import sustain_history as sh
from .circulation_moving import basis
from .equilibrium_memory import parts
from .gap_metric import require
from .preparation_history import errors
from .preparation_waves import Waves
from .recirc_loop import T
from .recurrence_live import refine


def step(electron, start, fine=False):
    """Keep each disturbance with its own departures. No incident signal is added."""
    require(start["turns"] == 1431 and start["model"]["cells"] == 384, "last saved state")
    if fine:
        start = refine(start)
    cells = start["model"]["cells"]
    response = sh.model(electron, start["model"]["mu"])
    l = response.layer
    end, states = {}, []
    h = sh.history(l, cycles=1, cells=cells, tol=1.e-11 if fine else 1.e-10,
                   free_launch=sh.matched(l), resume=start, save=end, record_state=states.append)
    require(len(states) == cells+1 and np.array_equal(states[0], start["state"])
            and np.array_equal(states[-1], end["state"]) and end["turns"] == 1432, "joined 1432")
    err = errors(l, h)
    require(max(err.values()) < 1.e-7, "total, work and angular checks")
    fields = rates(response, np.asarray(states))
    fields['cuts'] = follow_cuts(response, np.asarray(states), fields)
    return end, fields, h, err


def rates(response, states):
    """Full first derivatives in the retained model, separated by their equations of origin."""
    l = response.layer
    r, s = l.r, response.stress
    w = Waves(l)
    scale, lam = w.scale, r.a.lam
    rows = []
    for state in states:
        x = state[:l.size]
        left, right, _, _, speed, shape, velocity, moment, *_ = parts(l, state)
        re, im, p, v = r.unpack(x)
        src = l.sources(x)
        rho, current, angular = src
        first, second = l.shifted(angular, left, right, speed)
        shift = (first-second)/l.unit
        cross = np.einsum("j,jkl->kl", shift, l.cross)
        d, dd = scale*shape, scale*velocity
        load, flow = s.evaluate(x, d)
        dx = l.rate(x, src, shift)+flow
        dr, di, dp, dv = r.unpack(dx)
        dmat = np.outer(dr, re)+np.outer(di, im)
        drho = 2*l.flat[:l.cols[0]]@(dmat+dmat.T).ravel()
        magnetic_load = (s.b@p)@p/lam
        electric_load = (s.w@v)@v/lam+.5*(s.g@rho)@rho
        joint_load = load-magnetic_load-electric_load
        # Positive work goes into the parent, in the stored interaction-energy convention.
        angular_em = rho@cross@dp
        angular_spin = 2*(shift@l.flat[l.cols[1]:])@(dmat+dmat.T).ravel()
        loads = np.array([-dd@magnetic_load, -dd@electric_load, -dd@joint_load,
                          angular_em, angular_spin+drho@cross@p])
        direct = -(cross.T@rho)/2
        magnetic = -(d@(s.b@p))/lam
        coupled = (dv+r.omega2*p)/lam-current-direct-magnetic
        require(np.max(abs(dp-v-d@(s.w@v))) < 1.e-12, "full potential rate")
        # Stored magnetic energy including the strain, and the transfer into it.
        force = r.omega2*p+d@(s.b@p)
        mag = np.array([p@force/lam, 2*force@dp/lam])
        field_j = r.a.w@((r.a.v[:, r.scalar]@rho)*r.a.y*(r.a.p@p))
        turn = np.array([field_j, r.a.n*(re@re+im@im)-field_j, l.loop.scale*left[0],
                         l.loop.scale*l.mass*speed[0], l.loop.scale*right[0]])
        impulse = np.stack((-scale*magnetic_load, -scale*electric_load, -scale*joint_load,
                            -w.freq2*shape, -w.k.T@moment))
        rows.append((p, v, dp, dv, current, direct, magnetic, coupled, loads, rho, drho, mag, turn, impulse, velocity, shape))
    return dict(zip(("p", "v", "dp", "dv", "current", "shift", "magnetic", "coupled",
                     "loads", "rho", "drho", "mag", "turn", "force", "velocity", "shape"), map(np.asarray, zip(*rows))))


def integrate(samples):
    """Primitive of the same quintic interpolant convention as the retained history."""
    grid = np.linspace(0., T, len(samples))
    a = make_interp_spline(grid, samples, k=5).antiderivative()
    return a(grid)-a(0.)


def curl(count):
    k = np.arange(count)
    return 2*(k+1)*(-1.)**k


def dot(a, b):
    return np.sum(a*b, axis=-1)


def geometry(fields, lam):
    p, v, dp = (fields[k] for k in ("p", "v", "dp"))
    c = curl(p.shape[1])
    energy = dot(p*c, p*c)/lam
    helicity = 2*dot(p, p*c)
    helicity_rate = 4*dot(dp, p*c)
    fraction = helicity/(lam*energy)
    dilation = dot(dp*c, p*c)/(lam*energy)
    direction = dp-dilation[:, None]*p
    rate = 4*dot(direction, p*c)/(lam*energy)
    require(np.max(abs(dot(direction*c, p*c))) < 1.e-12, "strength and direction")
    y = np.array([0., .5, 1.])
    q, dq = basis(y, 1, 0, len(c))
    grad = q+y[:, None]*dq
    a, center, b = grad@p.T
    da, _, db = grad@dp.T
    da0, _, db0 = grad@v.T
    norm = a*a+b*b
    require(norm.min() > 1.e-20, "nonzero angular pair on the grid")
    twist = (a*db-b*da)/norm
    twist_free = (a*db0-b*da0)/norm
    return dict(magnetic=energy, helicity=helicity, helicity_rate=helicity_rate,
                fraction=fraction, fraction_rate=rate, excess=energy-abs(helicity)/lam,
                voltage=-2*np.pi*(dp@q[1]), axis=a, transverse=b, central=center,
                angle_rate=twist, direct_angle_correction=twist-twist_free,
                fractional_strength_rate=dilation, shape_speed=np.sqrt(dot(direction*c, direction*c)
                                                                        /(lam*energy)))


LOADS = ["magnetic_stress", "electric_stress", "matter_stress", "angular_field", "angular_matter"]
MOMENTA = ["field", "matter", "first_rays", "material", "second_rays"]


def change(x):
    return x-x[0]


def events(g, f, h):
    """Bracket sign changes. The angle ratio is undefined at a vanishing axis field."""
    from scipy.optimize import brentq
    t = np.linspace(0., 1., len(g["central"]))

    def fit(x):
        return make_interp_spline(t, x, k=5)
    result = {}
    for key in ("central", "axis"):
        curve = g[key]
        interp = fit(curve)
        ix = np.flatnonzero(curve[:-1]*curve[1:] < 0)
        roots = np.array([brentq(interp, t[i], t[i+1]) for i in ix])
        power = fit(f["loads"].sum(axis=1))(roots)
        result[key] = dict(count=len(roots), fraction=roots, brackets=np.stack([t[ix], t[ix+1]], axis=1),
                           gradient_rate=interp(roots, 1)/T, voltage=fit(g["voltage"])(roots),
                           gross_power_to_parent=power, magnetic_stress_to_parent=fit(f["loads"][:, 0])(roots),
                           gross_energy_to_parent=fit(-change(h["charged"]))(roots))
    return result


def summary(f, h, err, lam):
    g = geometry(f, lam)
    spent = -change(h["charged"])
    losses = change(h["cut"]+h["shear"])
    received = spent-losses
    transfer = integrate(f["loads"])
    mag = f["mag"][:, 0]
    exchanged = integrate(f["mag"][:, 1])
    mom = change(f["turn"])
    impulses = integrate(f["force"])
    velocity = change(f["velocity"])
    closures = dict(impulse=np.max(abs(velocity-impulses.sum(axis=1))),
                    work=max(abs(spent-transfer.sum(axis=1))),
                    pressure=max(abs(change(h["pressure_work"])+transfer[:, :3].sum(axis=1))),
                    angular=max(abs(change(h["angular_work"])+transfer[:, 3:].sum(axis=1))),
                    helicity=max(abs(change(g["helicity"])-integrate(g["helicity_rate"]))),
                    magnetic=max(abs(change(mag)-exchanged+transfer[:, 0])),
                    rigid=max(abs(mom[:, 0]+mom[:, 1])), rays=max(abs(mom[:, 2]+mom[:, 3])))
    require(max(closures.values()) < 1.e-7 and min(g["excess"]) >= 0, "one-trip ledgers")

    def bounds(a):
        return [a[0], a[-1], a.min(), a.max()]
    net = dict(gross=spent[-1], contact_loss=change(h["cut"])[-1],
               shear_loss=change(h["shear"])[-1], retained=received[-1],
               rays=change(h["sky"])[-1], material=change(h["material"])[-1],
               other_parent=received[-1]-change(h["sky"]+h["material"])[-1],
               gross_range=[min(spent), max(spent)],
               sampled_outbound=np.maximum(0, np.diff(spent)).sum(),
               sampled_inbound=np.maximum(0, -np.diff(spent)).sum())
    direct = dict(zip(LOADS, transfer[-1]))
    info = dict(errors=err, ledger_errors=closures, net=net, parent_by_drive=direct,
                momenta_changes=dict(zip(MOMENTA, mom[-1])),
                strain_impulses=dict(zip(LOADS[:3]+["elastic", "rays"], impulses[-1])),
                strain_momentum_change=velocity[-1],
                magnetic_change=change(mag)[-1], electric_to_magnetic=exchanged[-1],
                ranges={k: bounds(v) for k, v in g.items()}, strain_magnetic_range=bounds(mag),
                events=events(g, f, h))
    record = dict(phase=np.linspace(0, 1, len(spent)), magnetic=mag,
                  central=g["central"], helicity=g["helicity"], excess=g["excess"],
                  gross=spent, retained=received, net_power=f["loads"].sum(axis=1),
                  material_angular=mom[:, 3], field_angular=mom[:, 0])
    return info, record


def difference(f, base, lam, gauss):
    """Positive field-distance energy, distinct from the signed difference of total energies."""
    d = {k: f[k]-base[k] for k in f}
    p, v, dp, rho = (d[k] for k in ("p", "v", "dp", "rho"))
    c = curl(p.shape[1])
    mag = dot(p*c, p*c)/lam
    electric = dot(v, v)/lam
    longitudinal = .5*lam*dot(rho, rho/gauss)
    total = mag+electric+longitudinal
    w = {k: 2*dot(v, d[k]) for k in ("current", "shift", "magnetic", "coupled")}
    w.update(velocity=2*dot(p*c, (dp-v)*c)/lam, longitudinal=lam*dot(rho, d["drho"]/gauss))
    transfers = {k: integrate(y) for k, y in w.items()}
    residual = max(abs(change(total)-sum(transfers.values())))/total[0]
    require(residual < 1.e-4, "difference work")
    distances = dict(magnetic=mag, transverse_electric=electric, longitudinal=longitudinal,
                     transverse=mag+electric, all_fields=total, charge_squared=dot(rho, rho))
    return dict(components={k: dict(start=x[0], end=x[-1], ratio=x[-1]/x[0],
                                    min_ratio=min(x)/x[0], max_ratio=max(x)/x[0]) for k, x in distances.items()},
                work={k: x[-1] for k, x in transfers.items()}, relative_balance_error=residual)


def compare(x, fine):
    """Check only coincident times on the same initial splines."""
    return {k: np.max(abs(v-fine[k][::2])) for k, v in x.items()}


def follow_cuts(response, states, fields):
    """Power and two angular fluxes through the instantaneous occupation markers."""
    from .identity_flux import observe, at, primitive

    obs = observe(response, states)
    lam = obs["coupling"]
    density = 2*obs["f"]
    density[:, 1::2] = 0.
    flux = 2*obs["flux"]
    flux[:, ::2] = 0.
    mass = primitive(density)
    p, v, dp = (fields[k] for k in ("p", "v", "dp"))
    c = curl(p.shape[1])
    rows = []
    for target in (.25, .5, .75):
        lo, hi = np.full(len(p), .5), np.ones(len(p))
        for _ in range(51):
            y = (lo+hi)/2
            left = at(mass, y) > target
            lo, hi = np.where(left, y, lo), np.where(left, hi, y)
        require(max(abs(at(mass, y)-target)) < 1.e-10, "occupation marker")
        a, b = np.sqrt(y), np.sqrt(1-y)
        area = 2*a*b
        speed = -at(flux, y)/at(density, y)/area
        charge = at(obs["q"], y)
        normal = lam*charge/area
        phi = a[:, None]*basis(y, 1, 0, len(c))[0]
        psi = b[:, None]*basis(1-y, 1, 0, len(c))[0]
        u, w = -dot(phi, v), -dot(psi, v)
        e1, e2 = -dot(phi, dp), -dot(psi, dp)
        b1, b2 = dot(phi, p*c), dot(psi, p*c)
        energy = (normal**2+u*u+w*w+b1*b1+b2*b2)/(2*lam)
        power = area*(e2*b1-e1*b2)/lam
        swept = area*speed*energy
        angular1 = -charge*a*(u+speed*b2)
        angular2 = -charge*b*(w-speed*b1)
        radial = area*(energy-(normal**2+speed*(w*b1-u*b2))/lam)
        rows.append(np.column_stack((y, speed, charge, at(obs["field"], y), power, swept,
                                     power-swept, angular1, angular2, radial)))
    return np.stack(rows, axis=1)


def inventory(cuts):
    totals = integrate(cuts[:, :, 4:])[-1]
    out = []
    for i, total in enumerate(totals):
        y, v, q, u = cuts[:, i, :4].T
        out.append(dict(occupation=.25*(i+1), cut_start=y[0], cut_end=y[-1],
                        max_speed=max(abs(v)), net_charge=[q[0], q[-1], q.min(), q.max()],
                        stored_change=u[-1]-u[0], fixed_out=total[0], swept_in=total[1],
                        net_out=total[2], angular_out=total[3:5], radial_out=total[5],
                        effective_source=u[-1]-u[0]+total[2]))
    return out


def extra_transfer(h, base):
    """Signed energy relative to the original arm, including all parent stores."""
    flows = {}
    for k in ("charged", "cut", "shear", "total"):
        flows[k] = h[k]-base[k]
    flows["parent"] = flows["total"]-flows["charged"]-flows["cut"]-flows["shear"]
    return {k: dict(initial=x[0], final=x[-1], change=x[-1]-x[0]) for k, x in flows.items()}


def strain_difference(f, base, lam):
    """Exact finite difference of the magnetic pressure, split by intensity and pattern."""
    speed = f["velocity"]-base["velocity"]
    force = f["force"]-base["force"]
    shape = f["shape"]-base["shape"]
    energy = .5*(dot(speed, speed)-dot(shape, force[:, 3]))
    terms = np.einsum("ij,ikj->ik", speed, force[:, [0, 1, 2, 4]])
    work = integrate(terms)
    err = max(abs(change(energy)-work.sum(axis=1)))/energy[0]
    names = LOADS[:3]+["rays"]
    u, v = [geometry(x, lam)["magnetic"][:, None] for x in (f, base)]
    intensity, pattern = split_magnetic(u, v, f["force"][:, 0], base["force"][:, 0])
    split = integrate(np.stack([dot(speed, a) for a in (intensity, pattern)], axis=1))
    require(np.max(abs(work[:, 0]-split.sum(axis=1))) < 1.e-10*energy[0] and err < 1.e-4,
            "pressure pattern work and strain energy")
    return dict(initial=energy[0], final=energy[-1], ratio=energy[-1]/energy[0],
                work=dict(zip(names, work[-1])), magnetic_intensity=split[-1, 0],
                magnetic_pattern=split[-1, 1], relative_balance_error=err)


def split_magnetic(u, v, f, g):
    """Use the two endpoint averages, giving no preference to either arm."""
    a, b = f/u, g/v
    return .5*(u-v)*(a+b), .5*(u+v)*(a-b)
