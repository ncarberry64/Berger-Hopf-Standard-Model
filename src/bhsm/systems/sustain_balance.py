"""Difference energy of the tensor modes and their full incoming distributions."""
from functools import lru_cache

import numpy as np
from scipy.interpolate import make_interp_spline

from .equilibrium_memory import History, parts
from .gap_metric import require
from .pattern_history import CELLS
from .recirc_loop import T


@lru_cache(maxsize=2)
def rule(order):
    """Unnormalized integral on a single trip, including both boundary values."""
    grid = np.linspace(0., T, CELLS+1)
    return make_interp_spline(grid, np.eye(CELLS+1), k=order).integrate(0., T)


def sectors(x):
    """Separate the two transmitting and two mixing rows in stored order."""
    return np.stack((x[..., 0]+x[..., 2], x[..., 1]+x[..., 3]), axis=-1)


def rays(h, previous, q, m, delay):
    """Recover the two bulk costs at this cut from actual preceding departures."""
    w = h.w
    values = make_interp_spline(h.grid, previous, k=5)(T-h.age)
    error = 0.
    costs = []
    for shear in (0, 1):
        mask = w.split == shear
        strain = values[:, -4:]*(np.arange(4) % 2 == shear)
        sky, memory, cost = h.plane(w, values[:, :w.n]*mask, strain)
        error = max(error, np.max(abs(sky-m*mask)), np.max(abs(memory-delay*mask)))
        costs.append(cost)
    require(np.max(abs(previous[-1, -4:]-q)) < 1.e-11, "history ends on this displacement")
    return costs, error


def flights(h, trace, eps, q, m, delay):
    """Continue the trace algebraically at the recorded phases, with its own memory."""
    w = h.w
    costs, errors, incident = [], [], []
    for i in range(0, len(q), CELLS):
        cost, error = rays(h, trace, q[i], m[i], delay[i])
        costs.append(cost)
        errors.append(error)
        if i+1 == len(q):
            break
        segment = slice(i, i+CELLS+1)
        incoming = trace[:, :w.n]-delay[segment]
        mismatch = (incoming+q[segment]@w.k.T)*w.split
        incident.append(.5/T*np.sum((mismatch@w.q)*mismatch, axis=1))
        trace = np.column_stack((incoming-2*eps*mismatch, q[segment]))
    return np.array(costs), max(errors), np.array(incident)


def work(w, eps, u, p, m, incident, order):
    """Work on each material row and shear energy lost from the difference."""
    quadrature = rule(order)
    power = np.column_stack((-w.scale*u*p, -u*(m@w.k)))
    flows = np.array([quadrature@power[i:i+CELLS+1] for i in range(0, len(u)-1, CELLS)])
    incident_energy = incident@quadrature
    return np.column_stack((flows, incident_energy, 4*eps*(1-eps)*incident_energy))


def audit(response, base, other, base_start, other_start):
    """One block using the two 385-point incoming histories, with no further solve."""
    a, b = base_start, other_start
    require(a["model"] == b["model"] and a["turns"] == b["turns"]
            and a["model"]["cells"] == CELLS and a["model"]["strains"], "matched clock")
    h = History(response.layer, CELLS)
    n, w = response.layer.n, h.w
    eps = a["model"]["eps"]
    q, u, m, delay, p = (np.asarray(other[k])-base[k]
                         for k in ("strain", "rate", "sky", "delay", "pressure"))
    require(0 <= eps <= 1 and len(q) > 1 and (len(q)-1) % CELLS == 0, "whole tensor flights")
    for start, arm in ((a, base), (b, other)):
        cut = parts(response.layer, np.asarray(start["state"]))
        for k, z in zip(("strain", "rate", "sky", "delay"), cut[5:9], strict=True):
            require(np.array_equal(z, arm[k][0]), "same tensor cut")
    trace = np.asarray(b["trace"])-a["trace"]
    previous = np.column_stack((trace[:, n:n+w.n], trace[:, -4:]))
    cost, error, incident = flights(h, previous, eps, q, m, delay)
    mech = sectors(.5*(u*u+w.freq2*q*q))[::CELLS]
    coupling = sectors(q*(m@w.k))[::CELLS]
    energy = mech+coupling+cost
    flows = work(w, eps, u, p, m, incident, 11)
    pressure, sky = flows[:, :4], flows[:, 4:8]
    mixing = flows[:, -1]
    lost = np.column_stack((np.zeros_like(mixing), mixing))
    change = np.diff(energy, axis=0)
    residual = change-sectors(pressure)+lost
    local = np.diff(mech, axis=0)-sectors(pressure+sky)
    norm = max(np.max(energy.sum(axis=1)), 1.e-30)
    check = work(w, eps, u, p, m, incident, 9)
    require(np.min(energy) >= -1.e-8*norm and np.min(mixing) >= -1.e-8*norm, "tensor positivity")
    return dict(energy=energy.tolist(), total=energy.sum(axis=1).tolist(),
                mechanical=mech.tolist(), ray=cost.tolist(), coupling=coupling.tolist(),
                pressure_work=pressure.tolist(), sky_work=sky.tolist(), mixing=mixing.tolist(),
                incident_shear=flows[:, -2].tolist(), max_trace_error=float(error),
                max_relative_residual=float(np.max(abs(residual))/norm),
                accumulated_relative_residual=float(np.sum(abs(residual))/norm),
                max_relative_mechanical_error=float(np.max(abs(local))/norm),
                relative_quadrature_change=float(np.max(abs(flows-check))/norm))
