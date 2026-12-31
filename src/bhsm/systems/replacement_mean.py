"""Include work of stationary stresses on the mean metric driven by the bend."""
from copy import copy

import numpy as np
from numpy.polynomial import chebyshev as cheb
from scipy.special import roots_legendre

from . import association_mode as mode, deformation_fields as df, deformation_momentum as momentum
from . import deformation_spin as spin, deformation_gravity as gravity, replacement_work as work
from .gap_metric import require


def optical_mean(bg, wave, count, order):
    """Orbit average of the linear mean metric vertex on stationary directions."""
    y = bg.y
    a, b, c = wave.q.diagonal(axis1=1, axis2=2).T
    table = np.column_stack((wave.h-.5*a, -.5*(b-a)/y, -.5*(c-a)/(1-y),
                             -wave.q[:, 1, 2]/np.sqrt(y*(1-y)),
                             -wave.b[:, 1]/np.sqrt(y), -wave.b[:, 2]/np.sqrt(1-y)))
    use = (y > .002) & (y < .998)
    coeff = cheb.chebfit(2*y[use]-1, table[use], count+2)
    defect = np.max(abs(cheb.chebvander(2*y[use]-1, count+2)@coeff-table[use]))

    def evaluate(p, q, weight):
        x, y = (p+q)/2, (p-q)/2
        f = 1.5/bg.gamma-bg.state[3].signed(x, y)
        # All terms odd in radial speed integrate to zero across a complete orbit.
        phase = np.cos((np.arange(count+4)+.5)*np.pi/(count+4))
        extent = np.sqrt((1-p*p)*(1-q*q))
        h = 0.
        for cos in phase:
            j, a, b, c, v, w = cheb.chebval(p*q+cos*extent, coeff)
            h += j+x*(v+a*x+c*y)+y*(w+b*y)
        return np.sum(weight*f*h)/len(phase)

    u, w = roots_legendre(order)
    whole = evaluate(u[:, None], u[None, :], np.outer(w, w)/4)
    r = (u[:, None]+1)/2
    t = np.arange(4*order)*2*np.pi/(4*order)
    crossing = evaluate(r*np.cos(t), r*np.sin(t), w[:, None]*r*np.pi/(4*len(t)))
    return whole, crossing, defect


def load(bg, field):
    """Stationary charged, electromagnetic and gravitational gradients with Maxwell fixed."""
    m = copy(field)
    for key in ("A", "B", "D", "V", "gradV"):
        setattr(m, key, np.zeros_like(getattr(m, key)))
    m.z = 0.
    charged = bg.w@spin.contract(spin.op(bg, [m]), spin.stationary(bg))
    tensor = np.einsum("yi,yj->yij", bg.D, bg.D)+np.einsum("yi,yj->yij", bg.B, bg.B)
    em = .5*(m.h*tensor.trace(axis1=1, axis2=2)+(m.q*tensor).sum(axis=(1, 2)))
    em -= (m.b*np.cross(bg.D, bg.B)).sum(axis=1)
    de = (bg.w@em)/bg.lam
    jets = gravity._jets(bg.y, m, df.O, 0.)
    series = gravity._Series
    ds = np.zeros((len(bg.y), 3))
    ds[:, 0] = bg.Sr
    eye = series({0:np.broadcast_to(np.eye(3), (len(bg.y), 3, 3))})
    grad = gravity._space(series({0:bg.S, 1:jets["s"]}), series({0:ds, 1:jets["ds"]}),
                          series({0:np.ones_like(bg.S), 1:jets["f"]}), series({1:jets["df"]}),
                          eye-series({1:jets["q"]}), series({1:jets["dq"]}), eye, bg.ell).c[1]
    dg = -(bg.w@grad)/(2*bg.gamma)
    return np.array([charged, de, dg])


def measure(raw, n, i):
    orders = mode.ORDERS[n]
    run = mode.build(raw, i, n, orders)
    sol, _ = mode.quadratic(run, orders)
    mean = sol[df.O]
    longitudinal = momentum.audit(run, {df.O:mean})
    wave = mean.field
    parts = load(run.bg, wave)
    whole, crossing, defect = optical_mean(run.bg, wave, orders[0], n+24)
    low, disk, _ = optical_mean(run.bg, wave, orders[0], n+16)
    changes = dict(optical=-whole.real, charged=-parts[0].real, maxwell=-parts[1].real,
                   required=parts[2].real, crossing=-crossing.real, resident=(crossing-whole).real)
    rate = 2*run.z.imag
    checks = dict(longitudinal=longitudinal['maximum'], regular=defect, reality=max(*abs(parts.imag), abs(whole.imag), abs(crossing.imag)),
                  stationary=abs(sum(parts)+whole), refinement=max(abs(low-whole), abs(disk-crossing)),
                  retained=max(mean.checks.values()), omitted=max(abs(mean.omitted), default=0.))
    require(max(checks['stationary'], checks['refinement'], checks['reality']) < 1.e-8,
            'stationary stress work and consistent directions')
    return dict(n=n, index=i, orders=orders, growth=run.z.imag, checks=checks,
                passed=max(checks.values()) < 5.e-8,
                background_power={k:rate*v for k,v in changes.items()})
