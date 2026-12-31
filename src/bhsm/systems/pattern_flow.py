"""Separate simultaneous generation of the charged, magnetic and pressure patterns."""
import numpy as np
from scipy.interpolate import make_interp_spline

from .gap_metric import require
from .pattern_history import CELLS, LONG
from .pattern_inverse import derivative, relative
from .pattern_motion import window
from .recirc_loop import T
from .response_projection import vertex

SOURCES = ("free", "gauss", "current", "angular", "deformation")


def matter(weights, matrices, column):
    h = (weights@matrices.reshape(len(matrices), -1)).reshape(-1, *matrices.shape[1:])
    return -1j*np.einsum("tij,tj->ti", h, column)


def rates(response, x, a):
    """Group by Hamiltonian term, keeping reciprocal action on matter and field together."""
    l, stress = response.layer, response.stress
    r = l.r
    lam = r.a.lam
    c, p, v = a["column"], a["potential"], a["momentum"]
    rho, shift = a["charge"], a["shift"]
    cross = np.einsum("tj,jkl->tkl", shift, l.cross)
    angular = (matter(shift, l.spin, c)
               +matter(np.einsum("tkl,tl->tk", cross, p), r.v, c))
    dc = np.stack([-1j*c@r.base.T, matter(lam*rho/r.gauss, r.v, c),
                   matter(p, r.p, c), angular, a["hstrain"]], axis=1)
    zero = np.zeros_like(v)
    dp = np.stack([v, zero, zero, zero, a["coord"]], axis=1)
    dv = np.stack([-r.omega2*p, zero, lam*a["current"],
                   -.5*lam*np.einsum("tkl,tk->tl", cross, rho), a["reciprocal"]], axis=1)
    # The generator for a single pressure is the symplectic dual of its gradient.
    flows = np.array([[stress.evaluate(row, e)[1] for e in np.eye(4)] for row in x])
    u, y, g, h = r.unpack(flows.T)
    dc_load = (u+1j*y).T
    load = (4*np.einsum("tki,tji->tjk", (1j*dc_load).conj(), dc).real
            +2/lam*(np.einsum("tki,tji->tjk", g.T, dv)-np.einsum("tki,tji->tjk", h.T, dp)))
    exchange = np.stack([c.conj()@vertex(r.a, k) for k in range(0, 26, 2)], axis=1)
    ds = 4*np.einsum("tki,tji->tjk", exchange, dc).real
    return dict(column=dc, exchange=ds, magnetic=dp*np.sqrt(r.omega2), momentum=dv, pressure=load)


def sample(response, raw, a):
    """Check the five analytic rates against time samples of the actual moving solution."""
    slices = [slice(i, i+192) for i in range(0, len(a["column"]), 192)]
    pieces = [rates(response, raw["states"][s, :response.layer.size],
                    {k: v[s] for k, v in a.items()}) for s in slices]
    flows = {k: np.concatenate([u[k] for u in pieces]) for k in pieces[0]}
    errors = {}
    for k, z in flows.items():
        target = derivative(a[k], 12)
        errors[k] = relative(z.sum(axis=1)[12:-12]-target, target)
    return flows, errors


def mean(x, order):
    """Integrate separate trips so a corner in the time weight never straddles a panel."""
    grid = np.arange(CELLS+1)
    coeff = make_interp_spline(grid, np.eye(CELLS+1), k=order).integrate(0, CELLS)
    packets = np.stack([x[window(i)] for i in range(LONG)])
    return np.einsum("t,bt...->b...", coeff, packets)/CELLS


def change(level, rate, order):
    """Signed contributions to the change between the first and last four mean squares."""
    t = np.arange(LONG*CELLS+1)/CELLS
    ramp = np.minimum(1., np.minimum(t, LONG-t)/4)
    integrals = T*mean(ramp[:, None]*rate, order).sum(axis=0)
    levels = mean(level, order)
    initial = levels[:4].mean()
    growth = levels[-4:].mean()/initial-1
    return dict(by_generator=(integrals/initial).tolist(), measured=growth,
                discrepancy=abs(integrals.sum()/initial-growth))


def audit(b, a, before, after):
    rows = {}
    for k in ("column", "exchange", "magnetic", "momentum", "pressure"):
        delta = a[k]-b[k]
        slopes = after[k]-before[k]
        level = (abs(delta)**2).sum(axis=1)
        rate = 2*np.einsum("tji,ti->tj", slopes, delta.conj()).real
        if k == "column":
            # Differentiate 1-|b^*a|^2 for unit columns, removing both phase directions.
            n, m = (np.linalg.norm(x[k], axis=1)[:, None] for x in (a, b))
            u, v = a[k]/n, b[k]/m
            excess = (v.conj()*(u-v)).sum(axis=1)[:, None]
            du = (u-v)-v*excess
            level = (abs(du)**2).sum(axis=1)
            diff = after[k]/n[:, None]-before[k]*((1+excess)/m)[:, None]
            rate = 2*np.einsum("tji,ti->tj", diff, du.conj()).real
        row = change(level, rate, 15)
        check = change(level, rate, 11)
        row["quadrature_change"] = max(abs(np.subtract(row["by_generator"], check["by_generator"])))
        row["relative_slope_error"] = relative(slopes.sum(axis=1)[12:-12]-derivative(delta, 12),
                                              derivative(delta, 12))
        rows[k] = row
    return dict(generators=SOURCES, readings=rows)
