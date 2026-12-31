"""Phase-independent quadratic cost of removing growing poles from a closed release."""
import numpy as np
from scipy import linalg as la
from scipy.optimize import brentq

from . import timing_constraints as tc
from .gap_metric import require


def lifts(resp):
    """The fixed charged phase, then all shear data, then compatible Maxwell data.

    Initial canonical ray data stay zero. Lapse and shift are reconstructed.
    """
    d, c = resp.d, resp.constraints
    base = tc.family(resp, {"weights": resp.weights})
    scalar = np.r_[d.s:d.q.start, d.s+d.d:d.q.start+d.d]
    fields = c[:, d.n:d.c]
    a = c[:, scalar]
    left = la.null_space(a.T)
    require(left.shape[1] == 2, "two remaining dipole conditions")
    kernel = la.null_space(left.T@fields)
    require(kernel.shape[1] == fields.shape[1]-2, "compatible radiative initial data")
    extra = np.zeros((d.r, kernel.shape[1]))
    extra[d.n:d.c] = kernel
    extra[scalar] = la.lstsq(a, -fields@kernel)[0]
    full = np.column_stack([base, extra])
    require(np.max(abs(c@full)) < 1.e-10 and not np.any(full[d.c:d.s]),
            "constrained family without a prepared incoming ray perturbation")
    return full, base.shape[1]


def reduced(resp, full, v):
    """Quadratic conserved forms and linear pole amplitudes relative to the bare phase."""
    h = full.T@(resp.h@full)
    g = full.T@(resp.g@full)
    # A transpose, not a Hermitian pairing, for the complex symmetric pencil.
    rows = v[:resp.d.r].T@(resp.g@full)
    require(min(abs(rows[:, 0])) > 1.e-14, "launch couples to the tested poles")
    return (h+h.T)/2, (g+g.T)/2, rows/rows[:, :1]


def section(h, rows):
    """Energy ellipsoid and its closest point with simultaneous complex cancellation."""
    q = h[1:, 1:]
    factor = la.cho_factor(q)
    center = -la.cho_solve(factor, h[1:, 0])
    radius2 = center@q@center-h[0, 0]
    require(radius2 > 0., "positive energy allowance")
    m = rows[:, 1:]
    target = rows[:, 0]+m@center
    inverse = la.cho_solve(factor, m.conj().T)
    gram = m@inverse
    normal = la.solve(gram, target, assume_a="pos")
    cost = np.vdot(target, normal).real
    nearest = center-inverse@normal
    actual = np.vdot(nearest-center, q@(nearest-center)).real
    error = max(abs(rows@np.r_[1., nearest]))
    require(error < 1.e-8 and abs(actual-cost) < 1.e-9*max(cost, 1.e-9),
            "check the point and its actual quadratic cost")
    bound = max(0., (cost-np.sqrt(cost*radius2))/np.sum(abs(normal)))
    out = dict(dimension=len(q), budget=radius2, minimum_cost=cost, cost_fraction=cost/radius2,
               lower_bound=bound, gram_condition=np.linalg.cond(gram), projection_error=error)
    return out, nearest


def balance(h, g, rows, data, near):
    """Construct a deliberately matched exception for the two selected projections."""
    q = h[1:, 1:]
    kernel = la.null_space(rows[:, 1:])
    t = kernel.conj().T
    _, vec = la.eigh(t@g[1:, 1:]@kernel, t@q@kernel, driver="gvd")
    pair = kernel@vec[:, [0, -1]]
    pair *= np.exp(-1j*np.angle(pair[np.argmax(abs(pair), axis=0), [0, 1]]))
    length = np.sqrt(data["budget"]-data["minimum_cost"])

    def point(t):
        return np.r_[1., near+length*(pair@[np.cos(t), np.sin(t)])]

    def angular(t):
        x = point(t)
        return np.vdot(x, g@x).real

    ends = [angular(0.), angular(np.pi/2)]
    require(ends[0] < 0 < ends[1], "angular bracket with both modes removed")
    x = point(brentq(angular, 0., np.pi/2))
    # Real Jacobian on all independent complex field data. Full row rank makes
    # both projections independently variable while the two budgets stay fixed.
    grads = np.array([(x.conj()@a)[1:] for a in (h, g)])
    linear = rows[:, 1:]
    j = np.vstack([np.hstack([grads.real, -grads.imag]),
                   np.hstack([linear.real, -linear.imag]),
                   np.hstack([linear.imag, linear.real])])
    smallest = la.svdvals(j/la.norm(j, axis=1)[:, None])[-1]
    require(smallest > 1.e-5, "regular balanced point")
    return x, dict(angular_bracket=ends, smallest_row_normalized_singular=smallest)


def audit(resp, columns, count=2):
    """Simultaneous two-mode test plus an individual witness at any additional pole."""
    full, stop = lifts(resp)
    h, g, rows = reduced(resp, full, columns)
    require(max(abs(tc.direct_phase(resp, full[:, 0])-[h[0, 0], g[0, 0]])) < 1.e-10,
            "phase budget from scalar geometry")
    result = dict(phase_energy=h[0, 0], phase_angular=g[0, 0])
    for name, n in (("shear", stop), ("shear_maxwell", len(h))):
        sub, test = h[:n, :n], rows[:count, :n]
        data, near = section(sub, test)
        data["single_fractions"] = [section(sub, row[None, :])[0]["cost_fraction"] for row in test]
        if name == "shear_maxwell" and data["cost_fraction"] < 1.:
            x, check = balance(h, g, test, data, near)
            w = full@x
            errors = dict(energy=abs(np.vdot(w, resp.h@w)), angular=abs(np.vdot(w, resp.g@w)),
                          constraints=max(abs(resp.constraints@w)),
                          projections=max(abs(test@x)), charged=max(abs(w[:resp.d.n]-full[:resp.d.n, 0])))
            require(max(errors.values()) < 1.e-9, "balanced two-pole illustration")
            data.update(example=dict(check, errors=errors,
                                     remaining_projection_ratios=abs(rows[count:]@x)))
        result[name] = data
    result["other_individual"] = [section(h, row[None, :])[0] for row in rows[count:]]
    return result
