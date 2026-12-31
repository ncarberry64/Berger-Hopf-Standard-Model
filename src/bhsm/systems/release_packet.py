"""Inverse test for the old pair on the fixed optical slice, normalized Haar measure."""
import numpy as np
from scipy.special import roots_legendre

from .gap_metric import require

M = 5  # angular order of the stored pair


def grid(width, order):
    """Integrate separately on the join and the interior."""
    require(0 < width < .5, "join width")
    x, w = roots_legendre(order)
    intervals = np.array([width, .5-width])
    y = np.array([.5, .5+width])[:, None]+np.outer(intervals, (1+x)/2)
    return y.ravel(), np.outer(intervals, w/2).ravel()


def shape(y, width):
    """First odd radial function with a C2 taper. Return f and s p'/m."""
    s = np.sqrt(y*(1-y))
    u = np.clip((y-.5)/width, 0, 1)
    taper = u**3*(10-15*u+6*u**2)
    slope = 30*(u*(1-u))**2/width
    odd = (2*y-1)*taper
    p = odd*s**M
    dp = (2*taper+(2*y-1)*slope)*s**M-odd*M*(2*y-1)*s**(M-2)/2
    return p/(2*s), s*dp/M


def parameters(energy, lam, width, order=96):
    """Determine phase gradient and amplitude from the two requested budgets."""
    y, w = grid(width, order)
    z = y*(1-y)
    f, d = shape(y, width)
    a = energy/M
    S = w@(z*f*f)
    cost = w@(f*f+d*d)
    c2 = (a*a*S-cost)/(w@(z*z*f*f))
    return dict(width=width, a=a, amplitude=np.sqrt(2*lam*energy/(a*a*S)),
                minimum_energy=M*np.sqrt(cost/S), phase_squared=c2)


def fields(y, params):
    """Complex amplitudes in (radial, q, Hopf) frame. Take the real part after rotation."""
    require(params["phase_squared"] > 0., "outward phase unavailable")
    s = np.sqrt(y*(1-y))
    f, d = shape(y, params["width"])
    c = np.sqrt(params["phase_squared"])
    scale = params["amplitude"]*np.exp(-.5j*M*c*y)
    g = params["a"]*s*f
    zero = np.zeros_like(y)
    E = scale*np.array([f, c*s*s*f+1j*d, zero])
    B = scale*np.array([zero, zero, -g])
    A = scale*np.array([-1j*s*g/M, zero, zero])
    return E, B, A


def ledger(y, w, E, B, lam):
    """Quadratic densities averaged over the two optical angles."""
    s = np.sqrt(y*(1-y))
    u = np.sum(abs(E)**2+abs(B)**2, axis=0)/(4*lam)
    flow = np.cross(E.T, B.T.conj()).real.T/(2*lam)
    first = w@(s*flow[1]+y*flow[2])
    second = w@(-s*flow[1]+(1-y)*flow[2])
    return dict(energy=w@u, mean_y=w@(y*u)/(w@u), angular=[first, second],
                integrated_outward_flux=-w@(2*s*flow[0]), charge=0.)


def audit(energy, lam):
    widths = [.001, .005, .01, .025, .05]
    trials = [parameters(energy, lam, width) for width in widths]
    choice = trials[0]
    y, w = grid(choice["width"], 128)
    E, B, _ = fields(y, choice)
    result = ledger(y, w, E, B, lam)
    require(abs(result["energy"]-energy) < 1.e-10 and result["integrated_outward_flux"] > 0,
            "outgoing energy")
    require(max(abs(np.array(result["angular"])-[M, -M])) < 1.e-10, "angular totals")
    half = np.sqrt(.25-(M/energy)**2)
    return dict(necessary_mean_y=[.5-half, .5+half],
                family_infimum=np.sqrt((2*M+2)*(2*M+4)), trials=trials,
                chosen=choice, ledger=result, outgoing_at_launch_only=True)
