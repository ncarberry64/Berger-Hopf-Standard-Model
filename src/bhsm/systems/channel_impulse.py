"""Causal scalar impulse on the moving optical layer with a fixed incoming past."""
import numpy as np
from scipy.integrate import simpson

from .cycle_beat import matched
from .encapsulation_flight import rows
from .equilibrium_memory import parts
from .gap_metric import require
from .parent_stationary_energy import model
from .preparation_history import errors, history
from .preparation_waves import Waves
from .recirc_loop import T

FAMILIES = ("e", "mu", "tau")
STEP = 5.e-5
CELLS = 384


def kick(layer, state, angle):
    """Act by exp(-i angle M) on the charge column alone, preserving the incoming sky."""
    new = np.array(state, dtype=float, copy=True)
    u, d = rows(layer, new)
    c = np.concatenate((u, d))
    c = np.cos(angle)*c-1j*np.sin(angle)*np.roll(c, len(u))
    n = len(c)
    new[:n], new[n:2*n] = c.real, c.imag
    return new


def contact(response, state):
    """At a single contact retain every energy term that can change under the kick."""
    layer = response.layer
    x = state[:layer.size]
    left, right, _, _, v, strain, *_ = parts(layer, state)
    src = layer.sources(x)
    first, second = layer.shifted(src[2], left, right, v)
    d = Waves(layer).scale*strain
    load, flow = response.stress.evaluate(x, d)
    dx = layer.rate(x, src, (first-second)/layer.unit)+flow
    u, b = rows(layer, x)
    du, db = rows(layer, dx)
    scalar = 4*np.vdot(u, b).real
    rate = 4*(np.vdot(du, b)+np.vdot(u, db)).real
    h = layer.bare(x)+d@load+.5*((first**2+second**2)@(1/layer.loop.a))
    return h, scalar, rate, np.r_[src[0], src[2]]


def launch(response, state):
    """Check the equal-time contact and slope against the first two energy variations."""
    h0, s0, rate, source = contact(response, state)
    values = []
    for a in (np.pi/4, -np.pi/4, np.pi/2):
        h, s, speed, fields = contact(response, kick(response.layer, state, a))
        require(abs(s-s0) < 1.e-12 and np.max(abs(fields-source)) < 1.e-10,
                "unchanged scalar, charge and angular sources at contact")
        values.append((h, speed))
    plus, minus, swap = values
    slope = 2*(h0-swap[0])
    require(abs(plus[0]-minus[0]+rate) < 1.e-10 and
            abs(plus[1]-minus[1]-slope) < 1.e-10, "instantaneous energy derivatives")
    return dict(scalar=s0, initial_rate=rate, impulse_slope=slope)


def _trial(response, start, initial, theta):
    """At fixed mass rerun only trips 1155 and 1156 with a changed charge column."""
    layer = response.layer
    state = kick(layer, start["state"], theta)
    signal = []

    def measure(x, *_):
        u, d = rows(layer, x)
        signal.append(4*np.vdot(u, d).real)

    data = history(layer, cycles=2, cells=CELLS, tol=1.e-10, eps=.25,
                   free_launch=matched(layer), measure=measure,
                   resume=dict(start, state=state))
    check = errors(layer, data)
    require(max(check.values()) < 2.e-7 and data["turns"][-1] == 1156,
            "returned impulse energy, norm and angular balances")
    work = (-initial["initial_rate"]*np.sin(2*theta)/2
            -initial["impulse_slope"]*np.sin(theta)**2/2)
    require(abs(data["total"][0]-work-initial["total"]) < 1.e-10, "kick work")
    return np.array(signal), work, check


def _initial_energy(response, state):
    """Full budget just before the impulse, including already accumulated mixing."""
    layer = response.layer
    _, _, _, position, v, a, speed, moment, _, work = parts(layer, state)
    w = Waves(layer)
    material = layer.mass*(v@v+position@(layer.skin.k2*position))/2
    bulk = (speed@speed+a@(w.freq2*a))/2+a@w.k.T@moment
    return contact(response, state)[0]+material+bulk+sum(work[:3])


def impulse(response, start, *, samples=None):
    """Retain both returned pulses and check centered differences at two amplitudes."""
    require(start["turns"] == 1154 and start["model"]["cells"] == CELLS,
            "saved trip 1154, original time grid")
    state = np.array(start["state"])
    initial = launch(response, state)
    initial["total"] = _initial_energy(response, state)
    checks, estimates, work = [], [], []
    for theta in (2*STEP, STEP):
        plus, wp, a = _trial(response, start, initial, theta)
        minus, wm, b = _trial(response, start, initial, -theta)
        estimates.append((plus-minus)/(2*theta))
        checks.extend((a, b))
        work.append([wp, wm])
    coarse, signal = estimates
    if samples is not None:
        samples.extend(estimates)
    change = np.max(abs(signal-coarse))
    integral = simpson(signal, dx=T/CELLS)
    grid_change = abs(integral-simpson(signal[::2], dx=2*T/CELLS))
    require(change < 1.e-5 and abs(signal[0]) < 1.e-10 and integral > 0,
            "centered impulse convergence and integrated sign")
    return dict(**initial, work_plus_minus=work,
                max_balance_errors={k: max(r[k] for r in checks) for k in checks[0]},
                max_step_change=change, quadrature_change=grid_change,
                first_integral=simpson(signal[:CELLS+1], dx=T/CELLS),
                integral=integral, first_return=signal[CELLS], second_return=signal[-1],
                susceptibility=signal[::CELLS//48].tolist())


def directions(weights, t):
    """Sum independent, rank-one channel responses and form the inverse diagnostic."""
    v = np.column_stack((np.ones(3), t))
    require(np.all(weights > 0), "positive integrated weights")
    g = v.T@(weights[:, None]*v)
    q = np.einsum("ij,ji->i", v, np.linalg.solve(g, v.T))
    require(np.linalg.eigvalsh(g)[0] > 0 and abs(q[1]-q[2]) > 1.e-10, "channel rank")
    return dict(integrated_channels=g.tolist(), center=g[0, 1]/g[0, 0],
                inverse_contractions=q.tolist(), shape=(q[0]-q[2])/(q[1]-q[2]))


def compare(diagnostic, t, reference):
    """Reject or admit any affine combination of this inverse and a common kinetic term."""
    require(reference["inputs_to_projection"] is False, "comparison only")
    target = np.array([float(reference[k]) for k in ("e_tau", "mu_tau")]+[1.])
    d = t/target
    a, b = np.diff(d)/np.diff(t)
    curvature = (b-a)/(t[2]-t[0])
    require(curvature > 0 and d[1] > 1, "archived kinetic comparison")
    center = (t[0]+t[1]-a/curvature)/2
    ratio = diagnostic["shape"]
    defect = abs(d[0]-1-ratio*(d[1]-1))
    floor = defect/(defect+d[0]+abs(ratio)*d[1])
    return dict(required_center=center, required_shape=(d[0]-1)/(d[1]-1),
                required_kinetic=d.tolist(), reference_ratios=target.tolist(),
                relative_error_floor_on_at_least_one_mass_ratio=floor,
                center_relative_error=diagnostic["center"]/center-1)


def audit(electron, family, reference, trials, *, samples=None):
    """Use trial labels and retained mass parameters only, then read comparison ratios."""
    require(family["slots"] == [[0, 0], [5, 2], [9, 3]], "internal label order")
    t = np.array([float(family[k]) for k in ("e_tau", "mu_tau")]+[1.])
    xs = np.array([trials[f]["model"]["mu"] for f in FAMILIES])
    require(np.max(abs(xs/xs[-1]-t)) < 1.e-12, "original family trajectories")
    responses = {}
    for f, x in zip(FAMILIES, xs):
        store = None if samples is None else samples.setdefault(f, [])
        responses[f] = impulse(model(electron, x), trials[f], samples=store)
    weights = np.array([row["integral"] for row in responses.values()])
    diagnostic = directions(weights, t)
    comparison = compare(diagnostic, t, reference)
    return dict(status="conditional two-return impulse and static inverse test",
                assumptions=["independent original preparations through trip 1154",
                             "normalized auxiliary and intrinsic vertices, common spatial profile",
                             "only the occupied charge column receives the scalar impulse",
                             "equal left and right static kinetic law, common offset and inverse strength",
                             "finite integrals are diagnostics, no causal inverse evaluated"],
                order=list(FAMILIES), steps=[2*STEP, STEP], cells_per_turn=CELLS,
                optical_period=T, trace_samples_per_turn=48, trace_includes_endpoints=True,
                responses=responses, before_comparison=diagnostic, after_comparison=comparison,
                empirical_reference="Operation Muon post-comparison electron/tau and muon/tau",
                physical_prediction=False, physical_poles_derived=False)
