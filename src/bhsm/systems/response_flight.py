"""Causal charged and magnetic probes at two cuts of the same moving histories."""
import numpy as np
from scipy.integrate import simpson

from . import parent_contact_energy as parent
from .channel_impulse import _initial_energy
from .cycle_beat import matched
from .equilibrium_memory import parts
from .gap_metric import require
from .parent_stationary_energy import model
from .preparation_history import history
from .preparation_waves import Waves
from .recirc_loop import T
from .response_projection import hopf, vertex

CELLS = 384
STEP = 1.e-4
KEYS = ("uniform", "quadrupole", "current", "field", "drive", "pressure0", "pressure1",
        "pressure2", "pressure3", "strain0", "strain1", "strain2", "strain3",
        "angular", "contrast", "mixing", "live")
INPUTS = ("uniform", "quadrupole", "magnetic")
HOPF = np.sqrt(2.)


def modes(layer):
    """Positive current A and two real exchanges. Magnetic generator is -A."""
    a = layer.r.a
    current = hopf(a)
    require(np.max(abs(current+layer.r.p[0]/HOPF)) < 1.e-10, "Hopf convention")
    return np.array([vertex(a, 0), vertex(a, 2), current])


def kick(start, op, angle):
    """Apply a unitary to the charged column only. Leave the incoming past alone."""
    n = len(op)
    z = np.array(start["state"])
    value, basis = np.linalg.eigh(op)
    c = z[:n]+1j*z[n:2*n]
    new = basis@(np.exp(-1j*angle*value)*(basis.T@c))
    z[:n], z[n:2*n] = new.real, new.imag
    return dict(start, state=z)


def empty(response, start):
    """Match the full coordinate rate and both angular inventories at launch."""
    l = response.layer
    other, rigid = parent.without(l, np.array(start["state"]), "coordinate")
    trace = np.array(start["trace"])
    trace[:, :l.n] += rigid*l.u
    comparison = dict(start, state=other.tolist(), trace=trace.tolist())
    w = Waves(l)

    def ledger(s):
        return parent.account(l, response.stress, w, np.array(s["state"]),
                              np.asarray(s["trace"][0]), s["model"]["eps"])

    loaded, v = ledger(start)
    free, vf = ledger(comparison)
    require(np.linalg.norm(v-vf) < 1.e-11 and free["gauss"] == 0, "same moving cut")
    return comparison, loaded["live"]-free["live"]


def column(response, state):
    """One optical column and its full unforced derivative at a cut."""
    l = response.layer
    x = state[:l.size]
    left, right, _, _, velocity, d, *_ = parts(l, state)
    src = l.sources(x)
    a, b = l.shifted(src[2], left, right, velocity)
    dx = l.rate(x, src, (a-b)/l.unit)+response.stress.evaluate(x, Waves(l).scale*d)[1]
    n = l.r.size
    return x[:n]+1j*x[n:2*n], dx[:n]+1j*dx[n:2*n]


def propagate(response, start, turns, obs, *, save=None, timing=None):
    """Same returning rays and stress work as the inherited release."""
    l = response.layer
    r, a = l.r, l.r.a
    sample = []

    def measure(x, src, first, second, strain, *_):
        u, v, p, _ = r.unpack(x)
        load, flow = response.stress.evaluate(x, strain)
        read = 2*((obs@u)@u+(obs@v)@v)
        cross = np.einsum("j,jkl->kl", (first-second)/l.unit, l.cross)
        drive = HOPF*(src[1][0]-cross[:, 0]@src[0]/2+flow[-a.field_order]/a.lam)
        require(abs(read[2]-HOPF*src[1][0]) < 1.e-10, "same Hopf current")
        if timing is not None:
            c = u+1j*v
            shift = np.einsum("j,jkl->kl", (first-second)/l.unit, l.spin)
            m, _, current = obs
            coefficient = np.vdot(c, m@(shift@current-current@shift)@c).real
            require(read[2] > .1, "signed current bounded away from zero on grid")
            timing.append((read[2], coefficient/read[2]))
        sample.append([*read, HOPF*p[0], drive, *load, *strain])

    h = history(l, cycles=turns, cells=CELLS, tol=1.e-10, free_launch=matched(l),
                measure=measure, resume=start, save=save)
    mixing = h["cut"]+h["shear"]
    rows = np.column_stack((sample, h["signal"], h["contrast"], mixing, h["total"]-mixing))

    def drift(x):
        return np.max(abs(x-x[0]))

    checks = dict(norm=drift(h["norm"]), angular=l.loop.scale*max(drift(h["first"]), drift(h["second"])),
                  energy=drift(h["total"]), transfer=drift(h["charged"]-h["pressure_work"]-h["angular_work"]))
    require(max(checks.values()) < 2.e-8 and rows.shape == (turns*CELLS+1, len(KEYS)),
            "moving flight budget")
    return rows, checks


def unforced(response, start, obs, timing=None):
    """Two flights retaining the intermediate cut for the second launch."""
    series, cuts, budgets = [], [start], []
    for j in range(2):
        end = {}
        samples = [] if timing is not None else None
        rows, budget = propagate(response, cuts[-1], 1, obs, save=end, timing=samples)
        if timing is not None:
            timing.extend(samples[j:])
        if j:
            require(np.max(abs(series[0][-1]-rows[0])) < 1.e-10, "same state at second cut")
        series.append(rows[j:])
        cuts.append(end)
        budgets.append(budget)
    return np.vstack(series), cuts, budgets


def vector_rate(response, state, obs):
    """Instantaneous slopes of three conjugate readings."""
    c, dc = column(response, state)
    return 4*((obs@c.conj())@dc).real


def summarize(signal):
    """Store endpoint and integrated response, including all four pressure directions."""
    integral = simpson(signal, dx=T/CELLS, axis=0)
    change = simpson(signal[::2], dx=2*T/CELLS, axis=0)-integral
    return dict(at_returns=signal[::CELLS].tolist(), integral=integral.tolist(),
                quadrature_change=abs(change).tolist(), peak=np.max(abs(signal), axis=0).tolist(),
                trace=signal[::CELLS//48].tolist())


def trial(response, start, turns, obs, index):
    """Differentiate both signs at two step sizes. No probe amplitude is retained."""
    generator = obs[index]*(-1 if index == 2 else 1)
    initial = np.asarray(start["state"])
    c, dc = column(response, initial)
    contact = 4*((obs@c.conj())@(-1j*generator@c)).real
    work = -4*np.vdot(c, generator@dc).real
    base = _initial_energy(response, initial)
    budgets, values, slopes, jump = [], [], [], []
    for step in (2*STEP, STEP):
        diff, derivative = [], []
        for sign in (1, -1):
            branch = kick(start, generator, sign*step)
            after = _initial_energy(response, branch["state"])
            rows, checks = propagate(response, branch, turns, obs)
            require(abs(rows[0, -1]+rows[0, -2]-after) < 1.e-9, "total at perturbed contact")
            diff.append(rows)
            derivative.append(vector_rate(response, branch["state"], obs))
            budgets.append(checks)
            jump.append(after-base)
        values.append((diff[0]-diff[1])/(2*step))
        slopes.append((derivative[0]-derivative[1])/(2*step))
    coarse, fine = values
    signal = (4*fine-coarse)/3
    initial_slope = (4*slopes[1]-slopes[0])/3
    change = np.max(abs(fine-coarse), axis=0)
    balance = max(abs(signal[:, -1]+signal[:, -2]-work))
    contact_error = np.max(abs(contact-signal[0, :3]))
    require(balance < 1.e-6 and contact_error < 1.e-8 and max(change) < 3.e-4, "probe consistency")
    return dict(**summarize(signal), initial_slope=initial_slope.tolist(),
                change_on_halving=change.tolist(), impulse_work=jump, work_derivative=work,
                work_error=balance, contact_error=contact_error), signal, budgets


def background(rows, blank):
    """Transfer is outside the live store, once per history."""
    excess = rows-blank
    require(np.max(abs(blank[:, :3])) == 0, "no added pair on empty history")
    for a in (rows, blank, excess):
        a[:, -2] -= a[0, -2]
    gap = excess[:, -1]+excess[:, -2]
    require(max(abs(gap-gap[0])) < 1.e-8, "matched work")
    return dict(occupied=summarize(rows), empty=summarize(blank), excess=summarize(excess),
                min_contrast=rows[:, -3].min(), excess_balance=max(abs(gap-gap[0])))


def run(electron, start):
    """Per-family response without any measured mass, shape selection or magnetic input."""
    require(start["turns"] == 1156 and start["model"]["cells"] == CELLS, "incoming charged history")
    response = model(electron, start["model"]["mu"])
    obs = modes(response.layer)
    free, difference = empty(response, start)
    timing = []
    occupied, cuts, budgets = unforced(response, start, obs, timing=timing)
    blank, others, checks = unforced(response, free, obs)
    budgets.extend(checks)
    base = background(occupied, blank)
    require(abs(difference-base["excess"]["at_returns"][0][-1]) < 1.e-10, "empty launch cost")
    current, bias = np.array(timing).T
    require(len(current) == 2*CELLS+1, "two complete turns")
    base.update(current_minimum=current.min(), rotation_bias_at_returns=bias[::CELLS].tolist(),
                rotation_bias_range=[min(bias), max(bias)], rotation_bias=bias[::8].tolist())
    launches, raw = [], []
    for j in range(2):
        record, signals = {}, []
        for k, name in enumerate(INPUTS):
            result, signal, checks = trial(response, cuts[j], 2-j, obs, k)
            record[name] = result
            budgets.extend(checks)
            signals.append(signal)
        launches.append(record)
        raw.append(np.stack(signals, axis=2))
    change = raw[1]-raw[0][:CELLS+1]
    anchors = [v["state"] for v in cuts]
    return dict(background=base, launches=launches,
                same_delay_change_rms=np.sqrt(np.mean(change**2, axis=0)).tolist(),
                max_errors={k: max(b[k] for b in budgets) for k in budgets[0]}), cuts[-1], others[-1], anchors
