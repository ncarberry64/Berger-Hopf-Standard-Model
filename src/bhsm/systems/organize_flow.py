"""Release without a selected column, incident pattern or directional pressure offset."""
import numpy as np
from scipy.integrate import simpson

from .binding_contact import constants
from .gap_metric import require
from .preparation_design import Layer
from .preparation_force import Stresses
from .preparation_history import errors, history
from .preparation_waves import Waves
from .recirc_loop import T, model


def number(x):
    return float(f"{x:.9g}")


def array(x):
    return [number(a) for a in x]


def environment(electron, winding, degree, order):
    gamma = constants(electron)[1]/3
    loop = model(None, gamma, degree=degree, rigid_only=True)
    return Layer(electron, loop, order=order, winding=winding)


def coercivity(layer):
    """Trace estimate independent of truncation and matrix check at the retained degree."""
    m, c = layer.loop, layer.skin.c
    j = np.arange(1, layer.degree+1)
    length = 2.5
    trace = 1.5*(length*3*np.pi/16+(8*np.pi/16+2)/length)
    margin = 2/9-2*layer.mass*trace
    stiffness = np.diag(1/m.a-j/3)-2*layer.mass*c[1:].T@(j[:, None]*c[1:])
    scaled = stiffness/np.sqrt(np.outer(1/m.a, 1/m.a))
    actual = np.linalg.eigvalsh(scaled)[0]
    # Nonconstant flight Fourier columns, after projecting out every local layer mode.
    u = layer.skin.u
    q = m.q-6*(m.q@u)@(u.T@m.q)
    mask = abs(m.rot).sum(axis=0) > 0
    flight = np.linalg.eigvalsh(q[mask][:, mask])[0]
    require(actual >= margin > 0 and flight > 0, "contact estimates")
    return dict(trace_bound=number(trace), uniform_margin=number(margin),
                matrix_margin=number(actual), flight_margin=number(flight))


class Response:
    """Eliminate only the environment at the instantaneous charged state."""
    def __init__(self, layer):
        self.layer = layer
        self.stress = Stresses(layer, subtract_reference=False)
        w = Waves(layer)
        mobile = (abs(w.rot).sum(axis=0) > 0) | (w.split > 0)
        free = w.k*mobile[:, None]
        h = np.diag(w.freq2)-free.T@w.bulk@free
        require(np.linalg.eigvalsh(h)[0] > 0, "positive shape cost")
        self.shape = w.scale**2*np.linalg.inv(h)
        m, mass = layer.loop, layer.mass
        self.offset = layer.l1@(mass*layer.skin.c[0]*layer.inventory/(mass+1/6))
        self.base = .5*layer.inventory**2*(6+1/(mass+1/6))
        self.floor = m.read@self.offset/m.scale
        self.compliance = m.read@layer.cov@m.read/m.scale**2

    def shifts(self, b):
        l = self.layer
        return l.l1@b+self.offset, -l.susceptibility@b

    def minimum(self, state, b):
        l = self.layer
        p = self.stress.evaluate(state, np.zeros(4))[0]
        load = b+l.mass*l.skin.c[0]*l.inventory/(l.mass+1/6)
        first, second = self.shifts(b)
        return l.bare(state)+self.base+.5*(load@first-b@second-p@self.shape@p)

    def fixed(self, state):
        l, m = self.layer, self.layer.loop
        p = self.stress.evaluate(state, np.zeros(4))[0]
        b = l.sources(state)[2]/l.unit
        w, z = self.shifts(b)
        minimum = self.minimum(state, b)
        independent = l.budget(l.prepared(state))-.5*p@self.shape@p
        require(abs(minimum-independent) < 1.e-10, "eliminated constrained energy")
        signal = m.read@(w+z)/m.scale
        return dict(first=array(w/m.scale), second=array(z/m.scale),
                    geometry=array((w+z-self.offset)/m.scale), signal=number(signal),
                    offset=number(self.floor), geometric_signal=number(signal-self.floor),
                    erase_signal_cost=number(signal**2/(2*self.compliance)),
                    raw_pressure=array(p), strain=array(-self.shape@p))


def launch(layer, kick):
    """Equal-cost opposite flex velocities orthogonal to the original shift gradient."""
    x, left, right, v = layer.initial("neutral")
    m = layer.loop
    first = layer.shifted(layer.sources(x)[2], m.bulk@left, m.bulk@right, v)[0]
    g = (layer.skin.c@first)[1:3]
    v[1:3] = kick*np.array([g[1], -g[0]])/np.linalg.norm(g)
    return x, left, right, v


def run(layer, cycles=6, cells=192, tol=3.e-10, kick=0.):
    """Advance the coupled equations. All diagnostics are read-only."""
    require(cells >= 64 and cells % 64 == 0, "return sample grid")
    m = layer.loop
    response = Response(layer)
    start = launch(layer, kick)
    fixed = response.fixed(start[0])
    rows = []

    def observe(x, source, a, b, work, total, gap):
        drive = source[2]/layer.unit
        w, z = response.shifts(drive)
        excess = total-sum(work[:2])-response.minimum(x, drive)
        diff = m.read@(a+b-w-z)/m.scale
        require(excess > -1.e-9 and diff**2 <= 2*response.compliance*(excess+1.e-9),
                "distance to instantaneous constrained response")
        rows.append((drive, a, b, gap, excess))

    h = history(layer, cycles=cycles, cells=cells, tol=tol, free_launch=start, observe=observe)
    check = errors(layer, h)
    require("share" not in h and max(check.values()) < 2.e-7, "free history balance")
    drive, first, second, gap, excess = map(np.asarray, zip(*rows))
    loss = h["cut"]+h["shear"]
    field = (first+second)/m.scale
    metrics = coercivity(layer)

    def avg(v):
        return simpson(v, axis=0, dx=1/(len(v)-1))

    def rms(v):
        return np.sqrt(np.sum(avg(v**2)))

    # Exact one-flight identity, evaluated at left limits of consecutive returns.
    times = T*np.arange(cells+1)/cells
    rot = np.array([m.rotation(t)@(m.rot@m.k) for t in times])
    err = []
    records = []
    for k in range(cycles):
        i, j = k*cells, (k+1)*cells
        sl = slice(i, j+1)
        w, z = response.shifts(avg(drive[sl]))
        signal, contrast = h["signal"][sl], h["contrast"][sl]
        f = field[sl]
        mean = avg(f)
        geom = mean-response.offset/m.scale
        mismatch = T*avg(np.einsum("tij,tj->ti", rot, first[sl]))
        if k:
            delta = gap[j]-.5*gap[i]+mismatch
            residual = delta-6*layer.skin.u@(layer.skin.u.T@m.q@delta)
            err.append(np.sqrt(max(0., residual@m.q@residual)))
        prev = field[i-cells:i+1] if k else None
        records.append(dict(
            charge=number(avg(contrast)), charge_min=number(min(contrast)),
            charge_max=number(max(contrast)), current=number(avg(h["current"][sl])),
            signal=number(avg(signal)), minimum=number(min(signal)), maximum=number(max(signal)),
            signed_changes=int(np.sum(signal[1:]*signal[:-1] < 0)),
            field_mean=array(mean), mean_size=number(np.linalg.norm(mean)),
            minus_material=number(np.linalg.norm(geom)), swing=number(rms(f-mean)),
            repeated_phase_change=number(rms(f-prev)) if k else None,
            mean_response_error=number(np.linalg.norm(mean-(w+z)/m.scale)),
            flight_size=number(np.linalg.norm(mismatch)), loss=number(loss[j]-loss[i]),
            contact_loss=number(h["cut"][j]-h["cut"][i]),
            excess_min=number(min(excess[sl])), excess_end=number(excess[j])))
    w, z = response.shifts(avg(drive))
    require(max(err, default=0.) < 1.e-4, "one-flight contact identity")
    stride = cells//64
    trace = {key: array(h[key][::stride]) for key in ("turns", "current", "signal", "contrast")}
    trace["excess"] = array(excess[::stride])
    trace["loss"] = array(loss[::stride])
    return dict(winding=layer.r.a.n, radial=layer.r.a.order, degree=layer.degree, cells=cells,
                cycles=cycles, kick=kick, energy=number(h["total"][0]),
                fixed=fixed, coercivity=metrics, periods=records, trace=trace,
                checks={key: number(v) for key, v in check.items()},
                max_flight_residual=number(max(err, default=0.)),
                mean_geometry=array((w+z-response.offset)/m.scale),
                mean_field=array(avg(field)), mean_offset=array(response.offset/m.scale),
                mean_response_error=number(np.linalg.norm(avg(field)-(w+z)/m.scale)),
                peak_strain=number(max(h["strain"])), peak_flex=number(max(h["flex"])),
                peak_excess=number(max(excess)), min_excess=number(min(excess)),
                initial_excess=number(excess[0]))


def audit(electron):
    cases = {}
    for n in (1, 3, 5, 7):
        cases[str(n)] = run(environment(electron, n, 7, 10))
    layer = environment(electron, 5, 7, 10)
    for label, kick in (("plus", .01), ("minus", -.01)):
        cases[label] = run(layer, kick=kick)
    cases["fine"] = run(environment(electron, 5, 9, 12), cycles=2, cells=384, tol=3.e-11)
    cases["time"] = run(layer, cycles=2, cells=384, tol=3.e-11)

    def compare(key):
        result = {}
        for name in ("contrast", "current", "signal", "loss", "excess"):
            a = np.array(cases[key]["trace"][name])
            b = np.array(cases["5"]["trace"][name][:len(a)])
            result[name] = number(max(abs(a-b)))
        return result

    return dict(runs=cases, max_sample_change={k: compare(k) for k in ("plus", "minus", "time", "fine")},
                inertia=layer.mass, reflection=.25, target_selected=False, raw_tensor_load=True,
                prescribed_nonrigid_incident_field=False, charged_attractor_established=False)
