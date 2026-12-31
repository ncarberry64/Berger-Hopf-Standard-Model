"""One-cut flux obstructions for positive optical lapses on the unit three-sphere."""
from functools import lru_cache

import numpy as np
from scipy.optimize import brentq, minimize_scalar
from scipy.special import roots_legendre

from .gap_metric import require


def volume(t, cap):
    """Optical volume inside the geometric coordinate t, normalized to one."""
    return (t-np.sin(t)*np.cos(t))/np.pi if cap else t


def coordinate(y, cap):
    if not cap:
        return y
    if y > .5:
        return np.pi-coordinate(1-y, True)
    return brentq(lambda t: volume(t, True)-y, 0., np.pi/2)


def primitive(t, d, cap):
    """Antiderivative of (y-d) dy / |grad y|^2, evaluated in physical coordinates."""
    if cap:
        if np.isscalar(t) and ((not t and not d) or (t == np.pi and d == 1.)):
            return -.5
        return -(t-np.pi*d)/(2*np.tan(t))
    if np.isscalar(t) and t == d and d in (0., 1.):
        return 0.
    return -(d*np.log(t)+(1-d)*np.log1p(-t))/4


def envelope(q, a, cap):
    """Breakpoints in normalized volume and minimum beta times mean lapse at a."""
    require(0. < q <= a < 1., "positive net charge on one cut")
    left = a-q
    x = coordinate(a, cap)
    height = primitive(x, left, cap)-primitive(coordinate(left, cap), left, cap)

    def endpoint(r):
        return primitive(x, r, cap)-primitive(coordinate(r, cap), r, cap)-height

    right = 1. if endpoint(1.) <= 0. else brentq(endpoint, a, 1.)
    return left, right, height


@lru_cache(maxsize=4)
def rule(order):
    return roots_legendre(order)


def cost(q, a, cap, order=64):
    """Integral of the cubed lower envelope, independent of beta."""
    lo, hi, height = envelope(q, a, cap)
    mid = coordinate(a, cap)
    nodes, w = rule(order)

    def integrate(end, d):
        edge = coordinate(end, cap)
        t = mid+(edge-mid)*(nodes+1)/2
        lapse = height+primitive(t, d, cap)-primitive(mid, d, cap)
        jac = 2*np.sin(t)**2/np.pi if cap else 1.
        return abs(edge-mid)/2*(w@(jac*lapse**3))

    return integrate(lo, lo)+integrate(hi, hi)


def threshold(beta, cap, order=64):
    """Bounded direct optimization. No assumption of global convexity."""
    def at(q):
        fit = minimize_scalar(lambda a: cost(q, a, cap, order), bounds=(q, 1.), method="bounded",
                              options={"xatol": 1.e-10})
        require(fit.success, "cut location search")
        return min((fit.fun, fit.x), (cost(q, q, cap, order), q))

    q = brentq(lambda x: at(x)[0]-beta**3, .2, .7, xtol=1.e-12)
    energy, a = at(q)
    left, right, h = envelope(q, a, cap)
    require(abs(energy/beta**3-1.) < 1.e-8, "one-cut volume")
    return np.array([q, a, left, right, h])


def comparison(beta, cap):
    maximum = 4/np.pi**2 if cap else 1.
    naive = 7*(2*beta*maximum)**3
    jensen = brentq(lambda q: q**7-naive*(1-7*q*q/36)**3, 0., 1.)
    trial = threshold(beta, cap)
    q, a, left, right, h = threshold(beta, cap, 128)
    require(abs(q-trial[0]) < 1.e-7 and 0 < left < a < right <= 1. and
            q < jensen < naive**(1/7) < .8, "shape improvement")
    return dict(coarse_ceiling=round(naive**(1/7), 9), jensen_ceiling=round(jensen, 9),
                estimated_supremum=round(q, 8), cut_volume=round(a, 7),
                left=round(left, 7), right=round(right, 7), scaled_height=round(h, 7),
                quadrature_shift=round(abs(q-trial[0]), 11))


def audit(beta):
    return dict(status="one-cut angular ceiling and numerical search of the sharp envelope",
                assumptions=["positive optical lapse with mean cube one at the instant tested",
                             "beta times lapse Laplacian equals one minus nonnegative unit return",
                             "one cap or one solid Hopf tube, arbitrary return placement",
                             "no upper density, work or regularity restriction on limiting sequence"],
                beta=round(beta, 12), cap=comparison(beta, True), tube=comparison(beta, False),
                optimizer_globally_verified=False, physical_prediction=False,
                empirical_reference=None, relative_error=None)
