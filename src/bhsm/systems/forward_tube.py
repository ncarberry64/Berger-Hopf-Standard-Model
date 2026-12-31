"""Closed optical paths and the normal load of a perturbed latitude tube."""
from math import pi, sqrt

import numpy as np
from scipy.optimize import brentq
from scipy.special import roots_legendre

from .circulation_moving import Linked
from .circulation_streams import response
from .gap_metric import require


def sky(n):
    """One incident hemisphere with full-sky probability weights."""
    x, w = roots_legendre(n)
    mu = (1+x[:, None])/2
    angle = (np.arange(4*n)+.5)*pi/(2*n)
    r = np.sqrt(1-mu*mu)
    return mu, r*np.cos(angle), r*np.sin(angle), w[:, None]/(16*n)


def flight(a, mu, u, v):
    """Times and complex phase increments for both resting faces."""
    c, b = sqrt(a), sqrt(1-a)
    d, h = a-(1-a)*mu**2-u**2, 2*c*b*mu
    s = np.hypot(d, h)
    t = np.arctan2(h, d)
    p = (d+2*b*b*mu**2+2j*b*mu*u)/s
    q = (d-2*c*c*mu**2+2j*c*mu*v)/s
    return s, (t, p, q), (pi-t, -p.conj(), -q.conj())


def response_one(z, delay, phase, drive, slope):
    """Minus pressure response to one Fourier displacement, before sky weights."""
    r = np.exp(-z*delay)*phase.conj()
    return (drive*z+1j*slope)*(1+r)/(1-r)


def fourth(x, y):
    """The fourth harmonic about the two Hopf directions, averaged over the pair."""
    a, b = x*x, y*y
    f = (35*(a*a+6*a*b+b*b)-30*(a+b)+3)/8
    return f, 2.5*(7*(a+3*b)-3), 2.5*(7*(b+3*a)-3)


def controls(a, n, even, bath):
    """In-phase static load, matching populations. Derivatives divided by L_i."""
    mu, u, v, w = sky(n)
    c, b = sqrt(a), sqrt(1-a)
    x, y = c*u, b*v
    span, (t, _, _), (other, _, _) = flight(a, mu, u, v)

    def moments(f, h, k):
        z = 4*f+x*x*h+y*y*k
        return np.array([2*np.sum(w*mu**2*f),
                         4*np.sum(w*mu**3*z*(1/t+1/other)),
                         2*c/b*np.sum(w*mu**2*span*h),
                         2*b/c*np.sum(w*mu**2*span*k)])

    derivative = even.deriv()
    baseline = moments(bath-even(x*x)-even(y*y), -2*derivative(x*x), -2*derivative(y*y))
    invisible = moments(*fourth(x, y))
    angular = moments(x*x+y*y, 2., 2.)
    unit = moments(np.ones_like(x), 0., 0.)
    return np.array([baseline, invisible, angular, unit])


def isotropic_growth(strength, n):
    """Real growing exponent for the first mode at the balanced central tube."""
    mu, u, v, w = sky(n)
    _, inner, outer = flight(.5, mu, u, v)

    def dispersion(z):
        value = 0.
        for t, p, _ in (inner, outer):
            value += np.sum(2*w*mu**3*response_one(z, t, p, 4., 0.).real)
        return z*z-2+strength*value

    return brentq(dispersion, 0., sqrt(2.)+.001)


def first_shape_bounds():
    """Analytic bounds using the extremal spans at fixed mu."""
    from numpy.polynomial import Polynomial
    x = Polynomial([0., 1.])
    t = sqrt(4/7)
    f = 2.5*x*x*(4-7*x*x)
    hi, lo = (f*(1+x*x)/2).integ(), (f*x).integ()
    return [lo(t)+hi(1.)-hi(t), hi(t)+lo(1.)-lo(t)]


def compare(a, flux, bath):
    coarse = controls(a, 64, flux.even, bath)
    fine = controls(a, 128, flux.even, bath)
    err = np.max(abs(fine-coarse))
    require(err < 2.e-6, "static load quadrature")
    base, hidden, angular, uniform = fine
    require(abs(hidden[0]) < 1.e-11 and max(abs(uniform[2:])) == 0., "hidden pressure")
    # Only the displacement-aligned part is tested on the unpaired sky.
    bound = bath-flux.bath
    return dict(y=a, aligned=base, fourth=hidden, angular=angular, uniform=uniform,
                conservative_free_amplitude=bound,
                minus=base-bound*hidden, plus=base+bound*hidden, max_refinement=err,
                required_per_tension=[1/(a*(1-a)), 1/(1-a), 1/a])


def audit(electron, circulation, identity):
    """Reconstruct the unsaved angular polynomial for the stationary comparison."""
    saved = circulation["results"]
    a = Linked(electron, saved["moving"]["first_above_95"])
    bath = 4.5/a.lam
    flux = response(a, a.lam/3)[3]
    require(abs(saved["streams"]["bath_scale"]-bath) < 1.e-7 and bath > flux.bath,
            "original positive stationary comparison")
    trace = identity["native_trace"]
    samples = {k: trace[k]["y"][0] for k in ("quarter", "half")}
    rows = {k: compare(y, flux, bath) for k, y in {"central": .5, **samples}.items()}
    center = rows["central"]
    require(abs(center["aligned"][0]-saved["streams"]["equatorial_normal_pressure"]) < 1.e-7,
            "same stationary pressure")
    fourth_bounds = first_shape_bounds()
    require(fourth_bounds[0] < center["fourth"][2] < fourth_bounds[1] < 0.,
            "sign of the invisible response")
    growth = []
    for strength in (1., 4., 16.):
        x, y = [isotropic_growth(strength, n) for n in (128, 240)]
        require(abs(y-x) < 1.e-6, "growth resolution")
        growth.append(dict(intensity_per_tension=strength, exponent=y, coarse_difference=abs(y-x)))
    # The same connected path intensities can test the passivity condition.
    # A homogeneous compression multiplies both parts of the intensity in like units.
    ceiling = 2/center["angular"][2]
    require(ceiling > pi, "size stiffness follows in the sufficient region")
    return dict(assumptions=["two-sided specular reflection at a stationary optical tube",
                             "same incident population on both sides, unit reference radius",
                             "slow real displacement-aligned response for first harmonics",
                             "stationary stream comparison is distinct from moving 1431 history"],
                columns=["single_pressure", "size", "first_phi", "first_psi"],
                controls=rows, isotropic_growth=growth, fourth_center_bounds=fourth_bounds,
                central_angular_per_tension_threshold=ceiling,
                same_pressure_shape_sign_selected=False, physical_prediction=False,
                relative_error=None, empirical_reference=None)
