"""Integrated second-order constraints on the closed smooth comparison.

Use the stored first-order phase weights and leading column. Distinct added
shears test admissible budgets, never a physical rule for preparing a state.
"""
import numpy as np
from scipy import linalg as la
from scipy.optimize import brentq, root

from . import coupled_shift, formation_phase
from .gap_metric import require


def family(response, row):
    """Lift a charged phase and arbitrary tensor positions and speeds to the constraints."""
    p, d = response.p, response.d
    h1, h2, _, _ = coupled_shift.profiles(p.mode.a, response.state, p.gamma)
    raw = formation_phase.phase_data(p.mode, response.state, (h1, h2))
    shape = np.r_[d.q.start:d.q.stop]
    scalar = np.r_[d.s:d.q.start]
    shape = np.r_[shape, shape+d.d]
    scalar = np.r_[scalar, scalar+d.d]
    w = np.zeros((d.r, 1+len(shape)))
    w[:d.n, 0] = raw@np.asarray(row["weights"])
    w[shape, 1:] = np.eye(len(shape))
    c = response.constraints
    w[scalar] = la.lstsq(c[:, scalar], -c@w)[0]
    require(np.max(abs(c@w)) < 1.e-10, "dipole compatibility and projected constraints")
    return w


def direct_phase(response, initial):
    """Metric-only budgets when a pure phase changes neither density nor current."""
    p, d = response.p, response.d
    a = p.mode.a
    s0, _, _, delta = response.state[1]
    s, ell = 1+p.gamma*s0, 1.5+p.gamma*delta
    f, df = formation_phase.ec.sm.radial(a.y, 1, 0, d.j+1)
    u, speed = np.split((initial*d.scale[:d.r])[np.r_[d.s:d.q.start, d.s+d.d:d.q.start+d.d]], 2)
    value, derivative, rate = f[:, 1:]@u, df[:, 1:]@u, f[:, 1:]@speed
    gradient = 4*a.y*(1-a.y)*derivative**2 + value**2/a.y
    energy = -6/p.gamma * (a.w@(gradient+(1-2*ell*s*s)*value**2+rate**2))
    angular = -12/p.gamma * (a.w@(value*rate))
    return np.array([energy, angular])


def _one_pair(h, g, pole, pairs):
    """Four intersections of the budget ellipses in the first odd tensor plane."""
    ix = [0, 1, 1+2*pairs]
    hh, gg = h[np.ix_(ix, ix)], g[np.ix_(ix, ix)]

    def residual(q):
        y = np.r_[1., q]
        return np.array([y@hh@y, y@gg@y])

    out = []
    for i in range(2):
        trial = np.eye(2)[i]*np.sqrt(-hh[0, 0]/hh[i+1, i+1])
        for start in (trial, -trial):
            q = root(residual, start, tol=1.e-12).x
            err = max(abs(residual(q)))
            require(err < 1.e-13 and all(la.norm(q-t["data"]) > 1.e-4 for t in out),
                    "distinct balanced shear examples")
            out.append(dict(data=q.tolist(), projection=abs(1+pole[np.array(ix[1:])-1]@q),
                            residual=err))
    return out


def _free_phases(h, g, pole, center, radius2):
    """Test existence with independent complex tensor coefficients and their real images."""
    q = h[1:, 1:]
    inverse = la.solve(q, pole.conj(), assume_a="pos")
    nearest = center-inverse*(1+pole@center)/(pole@inverse)
    cost = np.vdot(nearest-center, q@(nearest-center)).real
    require(cost < radius2, "cancellation inside energy ellipsoid")
    kernel = la.null_space(pole[None, :])
    u = kernel.conj().T
    eigen, axes = la.eigh(u@g[1:, 1:]@kernel, u@q@kernel)
    require(eigen[0] < 0 < eigen[-1], "both angular signs available")
    pair = kernel@axes[:, [0, -1]]
    pivot = pair[np.argmax(abs(pair), axis=0), [0, 1]]
    pair *= np.exp(-1j*np.angle(pivot))

    def point(t):
        return np.r_[1., nearest+np.sqrt(radius2-cost)*(pair@[np.cos(t), np.sin(t)])]

    def angular(t):
        v = point(t)
        return np.vdot(v, g@v).real

    bracket = [angular(0.), angular(np.pi/2)]
    require(bracket[0] < 0 < bracket[1], "angular bracket on cancellation section")
    w = point(brentq(angular, 0., np.pi/2))
    return w, dict(cost_fraction=cost/radius2, angular_bracket=bracket)


def _fixed_phases(q, pole, center, radius2):
    """Support plane of the complex projection ellipse for real tensor coefficients."""
    rows = np.stack([pole.real, pole.imag])
    covariance = rows@la.solve(q, rows.T, assume_a="pos")
    target = rows@center+[1., 0.]
    normal = la.solve(covariance, target, assume_a="pos")
    cost = target@normal
    floor = (cost-np.sqrt(radius2*cost))/la.norm(normal)
    require(floor > 0., "energy cannot cancel leading mode on the real slice")
    return dict(cost_fraction=cost/radius2, projection_lower_bound=floor)


def audit(response, row, z, column):
    """Test compact integrated budgets and the freedom remaining after imposing them."""
    d = response.d
    require(tuple(response.orders) == tuple(row["orders"]) and z.imag > 0, "saved growing sector")
    w = family(response, row)
    h, g = (w.T@(a@w) for a in (response.h, response.g))
    h, g = (h+h.T)/2, (g+g.T)/2
    phase = np.array([h[0, 0], g[0, 0]])
    direct = direct_phase(response, w[:, 0])
    stored = np.array([row["energy"], row["angular"]])
    require(max(abs(phase-direct)) < 1.e-12 and max(abs(phase-stored)) < 1.e-12,
            "direct metric and stored phase budgets")

    # The pure growing column and the original launch have different budgets.
    v = column[:d.r]
    norm2 = np.vdot(v, v).real
    growing = np.array([np.vdot(v, a@v).real/norm2 for a in (response.h, response.g)])
    numerator = v.T@(response.g@w)
    recovery = numerator[0]/(v.T@response.g@v)
    require(max(abs(growing)) < 1.e-7 and abs(recovery-1.) < 1.e-6, "growing contribution")
    pole = numerator[1:]/numerator[0]
    q = h[1:, 1:]
    center = -la.solve(q, h[1:, 0], assume_a="pos")
    radius2 = center@q@center-h[0, 0]
    examples = _one_pair(h, g, pole, d.pairs)
    fixed = _fixed_phases(q, pole, center, radius2)
    coeff, free = _free_phases(h, g, pole, center, radius2)
    exemplar = w@coeff
    free["checks"] = dict(
        energy=abs(np.vdot(exemplar, response.h@exemplar)),
        angular=abs(np.vdot(exemplar, response.g@exemplar)),
        linear=max(abs(response.constraints@exemplar)),
        projection=abs(v.T@response.g@exemplar/numerator[0]),
        matter=max(abs(exemplar[:d.s]-w[:d.s, 0])))
    require(max(free["checks"].values()) < 1.e-9, "balanced complex example")
    return dict(
        assumptions=["compact slice without boundary flux", "fixed constants and charged norms",
                     "fixed ray inventory on a canonical transport orbit", "projected smooth stationary state"],
        order=["optical energy", "first angular form"],
        original=phase.tolist(), metric_only=direct.tolist(), growing_per_norm=growing.tolist(),
        equal_axes_energy_phi_psi=[phase[0], phase[1]/2, -phase[1]/2],
        squared_energy_radius=radius2, shear_dimension=len(q),
        examples=examples, fixed_phase=fixed, free_phase=free,
        phase_only_compatible=False, full_constraints_solved=False,
        nonlinear_preparation_selected=False, stabilization_proved=False)
