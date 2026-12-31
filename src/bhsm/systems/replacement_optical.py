"""Incremental work on one geometric harmonic by tagged passing populations."""
import numpy as np
from numpy.polynomial import chebyshev as cheb
from scipy.special import roots_legendre

from . import association_exchange as exchange, association_slip as sl
from .gap_metric import require


def _fit(run):
    """Remove the common azimuthal phase and polar factors of the metric fields."""
    y = run.bg.y
    x, w = np.sqrt(y), np.sqrt(1-y)
    field = run.fields[sl.df.A]
    q = field.q
    values = np.column_stack((field.h/x, q[:, 0, 0]/x, q[:, 1, 1]/x, q[:, 2, 2]/x,
                              q[:, 0, 1]/(x*w), q[:, 0, 2]/(1-y), q[:, 1, 2]/w))
    degree = run.response.d.m+2
    use = (y > .001) & (y < .999)
    poly = cheb.chebfit(2*y[use]-1, values[use], degree)
    require(np.max(abs(cheb.chebvander(2*y[use]-1, degree)@poly-values[use])) <
            2.e-10*max(1., np.max(abs(values))), "regular optical prestress")
    return poly


def _direct(poly, z, dz, x, y):
    """Angular mean U per squared amplitude, including the real partner."""
    a, b = abs(z), np.sqrt(1-abs(z)**2)
    h, rr, pp, ss, rp, rs, ps = cheb.chebval(2*a*a-1, poly)
    r, p, s = (z.conj()*dz).real/(a*b), x/a, y/b
    qr = a*rr*r+a*b*rp*p+b*b*rs*s
    qp = a*b*rp*r+a*pp*p+b*ps*s
    qs = b*b*rs*r+b*ps*p+a*ss*s
    qvv = r*qr+p*qp+s*qs
    return .5*(abs(qr)**2+abs(qp)**2+abs(qs)**2)-.25*abs(qvv)**2-(a*h.conj()*qvv).real


def _prestress(run, poly, p, q, weights, count):
    # Midpoints avoid both polar axes, including square quadrature on the diagonals.
    a, b = np.sqrt((1+p)*(1+q))/2, np.sqrt((1-p)*(1-q))/2
    x, y = (p+q)/2, (p-q)/2
    f = 1.5/run.bg.gamma-run.bg.state[3].signed(x, y)
    phases = np.exp(1j*np.pi*(np.arange(count)+.5)/count)[:, None]
    out = 0.
    for start in range(0, count, 8):
        e = phases[start:start+8]
        value = _direct(poly, a*e+b/e, 1j*(a*e-b/e), x, y)
        out += np.sum(weights*f*value)
    return out/count


def _group(z, actions, direct):
    """Force paired with the conjugate displacement. Positive power goes to geometry."""
    energy, angular = actions
    response = z.conjugate()*angular-energy
    force = -2*(response+direct)
    storage = energy+2*response.real+direct
    power = z.imag*force.real-z.real*force.imag
    return dict(in_phase=force.real, quadrature=force.imag, power=power, storage=storage,
                reference=energy, angular=angular, direct=direct)


def measure(run, order, count):
    """Retarded crossing group, complement and sum at fixed stationary background."""
    require(count % 2 == 0 and count > 2*run.response.d.m+2, "optical samples")
    parts = exchange.partition(run, order, count)
    poly = _fit(run)
    u, w = roots_legendre(order)
    p, q = np.meshgrid(u, u, indexing="ij")
    whole = _prestress(run, poly, p.ravel(), q.ravel(), np.outer(w, w).ravel()/4, count)
    r = (u+1)/2
    theta = np.arange(4*order)*2*np.pi/(4*order)
    p, q = np.outer(r, np.cos(theta)), np.outer(r, np.sin(theta))
    weights = np.repeat(w*r, len(theta))*np.pi/(4*len(theta))
    disk = _prestress(run, poly, p.ravel(), q.ravel(), weights, count)
    data = {key: _group(run.z, parts[label], prestress) for key, label, prestress in (
        ("whole", "whole", whole), ("crossing", "crossing", disk),
        ("resident", "resident", whole-disk), ("disk", "instantaneous_disk", disk),
        ("edge", "transport_at_edge", 0.))}
    checks = dict(power=max(abs(g["power"]+2*run.z.imag*g["storage"]) for g in data.values()),
                  partition=max(abs(data["whole"][k]-data["crossing"][k]-data["resident"][k])
                                for k in data["whole"]))
    return dict(**data, checks=checks)
