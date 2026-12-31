"""Which parts of a return can be changed by moving the observation events?"""
import numpy as np
from scipy.linalg import eigvalsh
from scipy.special import roots_legendre
from scipy.spatial import ConvexHull

from . import association_slip as sl, association_mode as mode, timing_series
from .gap_metric import require


def bounds(x, w, basis):
    """Residual after fitting an arbitrary complex linear combination of basis functions."""
    root = np.sqrt(w.ravel()[:, None]/w.sum())
    z = x*root
    rms = np.linalg.norm(z, axis=0)
    z /= rms
    gram = z.conj().T@z
    q, _ = np.linalg.qr(root*basis)
    z -= q@(q.conj().T@z)
    covariance = z.conj().T@z
    return dict(rms=rms, gram=timing_series.pair(gram), residual=timing_series.pair(covariance),
                separate=np.diag(covariance).real, relative=eigvalsh(covariance, gram),
                pair_relative=eigvalsh(covariance[:2, :2], gram[:2, :2]),
                absolute=eigvalsh(covariance))


def returns(z, count):
    """Endpoint and first-exit multipliers relative to the single half-slip coefficient."""
    require(count >= 1 and isinstance(count, int), "positive half turns")
    arg = -1j*np.pi*(z-round(z.real))
    require(round(z.real) % 2 == 1, "odd carrier")
    points = np.arange(count+1) if arg == 0 else np.expm1(np.arange(count+1)*arg)/np.expm1(arg)
    if count == 1:
        residence = 0.
    elif count == 2 or arg.imag == 0:
        residence = abs(points[count-1])
    else:
        p = points[:-1]
        residence = ConvexHull(np.column_stack((p.real, p.imag))).area/2
    return dict(half_turns=count, endpoint=abs(points[-1]), residence=residence,
                growth=np.exp(count*np.pi*z.imag))


def audit(raw, n, order):
    u, w = roots_legendre(order)
    theta = np.arange(order*2)*np.pi/order
    v = (u+1)*np.pi/4
    p, q = np.cos(v), np.sin(v)
    angles = np.r_[np.pi/4-v, 5*np.pi/4-v]
    # Direct evaluation at grazing azimuths paired with the opposite sky.
    x, y = sl.orbit(u[:, None], theta[None, :], 0.)[2:]
    columns, grazing, modes = [], [], []
    for i in (1, 2, 0):
        run = mode.linear(raw, i, n)
        z, d = run.z, run.response.d
        flux, bath = run.bg.state[3], 1.5/run.bg.gamma
        field = sl.geometry(run)
        eta, _ = sl.displacement(run)
        r = -np.exp(-1j*np.pi*z)
        bend = (1-r)*eta
        for sky, result in ((theta, columns), (angles, grazing)):
            gen = sl.integrate(field, z, u[:, None], sky[None, :], order+1)
            slip = sl._gradient(u, w, gen)+bend
            if result is grazing:
                result.append(slip[order//2])
            else:
                result.append(((1+r)*slip).ravel())
        err = max(abs(d.h@run.w-z*(d.g@run.w)))
        require(err < 1.e-8 and z.imag > 0, "growing mode")
        modes.append(dict(index=i, growth=z.imag, frequency=z.real, residual=err,
                          intervals=[returns(z, k) for k in (1, 2, 4, 20, 200)]))
        del run
    weight = (bath-flux.signed(x, y))**.75*w[:, None]/(4*order)
    sky = np.stack(columns, axis=1)
    radial = np.broadcast_to(u[:, None], weight.shape).ravel()
    basis = np.column_stack((np.ones_like(radial), radial))
    gweight = np.concatenate([p*q*w*(bath-flux.signed(s*(p+q)/2, s*(p-q)/2))**.75 for s in (1,-1)])
    tangent = np.stack(grazing, axis=1)
    rates = np.array([m["growth"] for m in modes])
    weighted = (gweight@abs(tangent))*np.expm1(np.pi*rates)/(4*np.pi*rates)
    return dict(order=order, n=n, modes=modes, marker=bounds(sky, weight, basis[:, :1]),
                marker_and_clock=bounds(sky, weight, basis),
                grazing=bounds(tangent, gweight, np.ones((len(tangent), 1))),
                grazing_loss_numerator=weighted)
