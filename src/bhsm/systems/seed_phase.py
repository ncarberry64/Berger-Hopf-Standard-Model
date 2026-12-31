"""Temporal phase, orbital circulation and angular reaction of free cubic releases."""
from math import pi

import numpy as np
from scipy.special import roots_legendre

from .formation_gravity import modes
from .formation_selection import power
from .gap_metric import require


SLOW, FAST = modes()
OMEGA = np.array([SLOW["frequency"], FAST["frequency"]])
SCALE = np.array([SLOW["spatial_change"], FAST["spatial_change"]])
R = np.array([1, -1, 3, -3])


def wave(t, amplitudes):
    """One complex longitude amplitude, with columns rotating forwards and backwards."""
    a = np.asarray(amplitudes, complex)
    require(a.shape == (2, 2), "slow and fast rows with two temporal directions")
    w = np.column_stack((OMEGA, -OMEGA))
    z = a*np.exp(-1j*np.asarray(t)[..., None, None]*w)
    b = z.sum(axis=-1)
    db = (-1j*w*z).sum(axis=-1)
    return b.sum(axis=-1), b@SCALE, db.sum(axis=-1), db@SCALE


def coordinates(t, amplitudes):
    """The three real quadratic coordinates of the projected change before subtraction."""
    h, u, _, du = wave(t, amplitudes)
    return np.stack((abs(h)**2, abs(du)**2+13*abs(u)**2, (u.conj()*du).imag), axis=-1)


def paths(t, amplitudes):
    """Signed flight responses. Opposite r terms need not be complex conjugates."""
    h, u, dh, du = wave(t, amplitudes)
    j = abs(R)
    return (10-5*j)*(h[..., None]+j*u[..., None]+1j*(dh[..., None]+j*du[..., None])/R)


def projection(delta):
    """Highest Hopf group with common time dependence and unit total spatial power."""
    h2, e, angular = np.moveaxis(delta, -1, 0)
    return np.stack((-5*h2/8, (15*h2+6*e)/8, -7.5*angular), axis=-1)


def signed_terms(x, y, m, n):
    """Orbit calculation before even and odd parts are collected."""
    values = []
    for r in R:
        a, b = np.sign(r)*x, np.sign(r)*y
        j = abs(r)
        step = 1.e-20
        w = power(a, b, m, n, j)
        dx = power(a+1j*step, b, m, n, j).imag/step
        dy = power(a, b+1j*step, m, n, j).imag/step
        values.append(4*(3*w+(a-m/j)*dx+(b-n/j)*dy))
    return np.stack(values, axis=-1)


def verify():
    """Check arbitrary phases on the full angular diamond by signed path flux."""
    z, w = roots_legendre(16)
    x, y = (z[:, None]+z)/2, (z[:, None]-z)/2
    weights = np.outer(w, w)/4
    xx = x+y
    paired = 0.
    for m, n in ((3, 0), (2, 1)):
        paired += (signed_terms(x, y, m, n)+signed_terms(y, x, m, n))/4
    case = np.array([[1.+.25j, -.3j], [.3-.1j, -.6+.4j]])
    times = np.array([.15, 1., pi, 6., 12., 27.])
    d = coordinates(times, case)-coordinates(0., case)
    a = abs(paths(times, case))**2-abs(paths(0., case))**2
    h2, e, momentum = d.T
    terms = np.column_stack([5*h2-e+2*momentum, 5*h2-e-2*momentum,
                             3*e-5*h2-18*momentum, 3*e-5*h2+18*momentum])
    b = paired@a.T
    error = np.max(abs(terms-a))
    expected = np.stack((np.ones_like(xx), xx**2, xx**3), axis=-1)@projection(d).T
    error = max(error, np.max(abs(b-expected)))
    for probe, value in ((1., e/4), (x, -.75*momentum), (y, -.75*momentum)):
        error = max(error, np.max(abs(np.einsum("ij,ijt->t", weights*probe, b)-value)))
    require(error < 1.e-11, "complex phases and both angular momenta")
    return float(error)


def rotation(other):
    """Both signs of the fast frequency. The slow amplitude is one."""
    require(other in (-1, 1), "travel direction")
    a, b = OMEGA[0], other*OMEGA[1]
    q, r = SCALE
    # Choose zero initial scale from the two possible angular-neutral controls.
    control = np.zeros((2, 2))
    control[0, 0], control[1, int(other < 0)] = 1., -q/r
    period = 2*pi/abs(a-b)
    delta = coordinates(period/2, control)-coordinates(0., control)
    c = (15+6*q*r*(13+a*b))/4
    peak = projection(delta)[1]
    require(abs(peak-2*q*c/r) < 1.e-11 and c > 0., "phase dependence")
    return dict(fast_direction=other, beat_period=period, preference_per_change_of_overlap=c,
                zero_initial_scale_ratio=-q/r, zero_initial_scale_rate_ratio=-a*q/(b*r),
                half_beat_zero_scale_control=dict(preference=float(peak), energy=float(delta[1]/4),
                                                 angular_per_axis=float(-.75*delta[2])),
                time_fraction_positive_for_phase_0_halfpi_pi=[0., .5, 1.])


def audit():
    return dict(status="quadratic orbit projection for arbitrary free temporal phases",
                assumptions=["same degree-three linear Einstein and transport amplitudes",
                             "one complex time dependence per independent longitude pair",
                             "equal powers and identical time functions for the highest Hopf group formula",
                             "initial orbit mean subtracted, no collisions, forcing or damping"],
                frequency_order=["slow", "fast"], signed_paths=R.tolist(),
                same_sense=rotation(1), opposite_sense=rotation(-1),
                max_signed_orbit_error=verify(), positive_uniform_increment=False,
                traveling_single_frequency_increment=0, phase_selected=False,
                physical_prediction=False, empirical_reference=None, relative_error=None)
