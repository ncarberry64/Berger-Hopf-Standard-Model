"""Inverse stationary ray populations for the projected angular source.

Use the frozen differential only. The Abel construction is an inverse
requirement, not a selection principle for a pure-energy arrangement.
"""
import numpy as np
from numpy.polynomial import Chebyshev
from scipy.special import roots_legendre
from scipy.optimize import brentq

from . import axial_drive as drive, axial_shift as shift, return_contact as rc
from .gap_metric import require

Z = rc.ZETA
AXIS = np.array([-.5, -.5, 1.])


def quadrature(n, end=1.):
    t, wt = roots_legendre(n)
    return (t+1)*end/2, wt*end/2


def at_nodes(c, pose, r):
    """Angular generator and mean axial gap, per dx/2 on the even cap."""
    s = np.cos(c.x)
    tail = (np.pi-2*c.x-np.sin(2*c.x))/np.pi
    lam = tail*(2-tail)
    g = np.zeros_like(s)
    for u, v, ux, j in drive.reconstruction(c, pose, r):
        g += ((ux/Z)**2-(2*u/(Z*s[:, None]))**2-v*v
              -15*lam[:, None]*u*j/(2*np.pi*Z))@AXIS
    return lam*s*shift.momentum(c, pose)[:, 2], lam*s*g


def target(c, pose, r, degree=128):
    """Interpolate smooth factors of -L and -s²g after removing s^6."""
    k, tr = rc.harmonics(c)
    fields = drive.reconstruction(c, pose, r)
    spin = rc.mi.expect(rc.unpack(pose)[0], rc.mi.S)[2]/2
    s = (np.cos(np.pi*(np.arange(degree)+.5)/degree)+1)/2
    x = np.arccos(s)
    cosine = np.cos(np.outer(x, k))@tr
    slope = (-k*np.sin(np.outer(x, k)))@tr
    # Lambda/s^3 extends smoothly to both ends of the half interval.
    a = np.arcsin(s)
    tail = (2*a-2*s*np.sqrt(1-s*s))/np.pi
    small = s < .025
    u = s[small]**2
    tail[small] = 4*s[small]**3/(3*np.pi)*(1+.3*u+9*u**2/56+5*u**3/48)
    lam = tail*(2-tail)
    angular = 15*lam/(2*np.pi*s)*spin
    gap = np.zeros_like(s)
    proj = c.basis*c.weight
    for U, V, _, j in fields:
        q = proj@U
        y, v, dy = cosine@q, cosine@(proj@V), slope@q
        angular += np.cross(y, v)[:, 2]/s**2
        gap += ((dy/Z)**2-(2*y/(Z*s[:, None]))**2-v*v
                -15*lam[:, None]*y*j/(2*np.pi*Z))@AXIS
    # Discrete Chebyshev interpolation at the roots of T_degree.
    from scipy.fft import dct
    def fit(y):
        coeffs = dct(-lam*y/s**3, type=2)/degree
        coeffs[0] /= 2
        return Chebyshev(coeffs, domain=[0., 1.])
    return fit(angular), fit(gap)


def invert(regular, a, order=80):
    """T^{-1}(s^6 regular(s)), divided by a^5. Endpoints are removable."""
    theta, w = quadrature(order, np.pi/2)
    t = np.sin(theta)
    s = np.asarray(a)[..., None]*t
    return (6*regular(s)+s*regular.deriv()(s))@(w*t**6)


def populations(pair, a, order=80):
    """Signed orientation energy and pressure anisotropy per unit impact a."""
    a = np.asarray(a)
    return 2*a**4/Z*invert(pair[0], a, order), a**3*invert(pair[1], a, order)


def minimum(j, d):
    return np.maximum(d, np.hypot(d, np.sqrt(3)*j)-d)


def forward(pair, s, order=100):
    """Integrate distributions back through all turning points."""
    theta, w = quadrature(order, np.pi/2)
    a = np.asarray(s)[:, None]*np.sin(theta)
    j, d = populations(pair, a)
    return (Z*s/np.pi)*((a*j)@w), (2/(np.pi*s))*((a*a*d)@w)


def previous_spin(c, pose, degree=80):
    """Smooth coefficient of the old negative axial term divided by s^6."""
    spin = rc.mi.expect(rc.unpack(pose)[0], rc.mi.S)[2]/2
    def shape(s):
        a = np.arcsin(s)
        tail = (2*a-2*s*np.sqrt(1-s*s))/np.pi
        return 15*spin/(2*np.pi)*(tail*(2-tail)/s**2)**2
    return Chebyshev.interpolate(shape, degree, domain=[0., 1.])


def integrate(pair, old, intervals=80):
    """Resolve sign changes before integrating absolute and minimum energies."""
    def diff(a):
        return invert(pair[0], a)

    root = brentq(diff, .8, .99)
    t, w = quadrature(intervals)
    a, weight = np.r_[root*t, root+(1-root)*t], np.r_[root*w, (1-root)*w]
    j, d = populations(pair, a)
    existing = (2/Z)*a**4*invert(old, a)
    replace = existing+j
    return a, weight, j, d, existing, replace, root


def audit(c, pose, r, parent):
    pair = target(c, pose, r)
    l, g = at_nodes(c, pose, r)
    s = np.cos(c.x)
    require(max(abs(l+s**6*pair[0](s))) < 1.e-10 and max(abs(g+s**4*pair[1](s))) < 1.e-10,
            "smooth reconstructed profiles")
    fl, fg = forward(pair, s[::9])
    require(max(abs(fl+l[::9])) < 1.e-9 and max(abs(fg+g[::9])) < 1.e-9, "Abel return")
    old = previous_spin(c, pose)
    a, w, j, d, existing, new, root = integrate(pair, old)
    moment = Z/4*(w@(a*(1-a*a)*j))
    both = minimum(j, d)
    signed = Z/2*(w@(a*j))
    old_gap = rc.pressure(c, pose)[0]
    require(abs(signed) < 2.e-11 and abs(w@(a*d)+old_gap) < 1.e-9, "integrated moments")
    require(abs(moment+.026774292034) < 1.e-9, "opposing moment")
    baseline = rc.budget(c, pose)[0]
    generator = abs(rc.mi.expect(rc.unpack(pose)[0], rc.mi.S)[2]/2)
    field_gap = 0.
    for u, v, ux, _ in drive.reconstruction(c, pose, r):
        field_gap += c.weight@(((ux/Z)**2-(2*u/(Z*s[:, None]))**2-v**2)@AXIS)
    gross = 2*generator/Z
    available = (sum(baseline[:2])
                 +max(x["impulse_energy"] for x in parent["results"]["contact"]["pulses"].values()))
    gap_floor = (3*gross**2/available-available)/2
    floor = field_gap+np.hypot(field_gap, np.sqrt(3)*gross)
    average_min = w@np.maximum(abs(existing), abs(new))
    require(w@abs(new) < average_min < available < np.sqrt(3)*gross < floor,
            "kinematic fit but pressure obstruction")
    require(max(existing) < 0 and max(new) < 0, "one return orientation")
    return dict(
        assumptions=["uniform orbital phase on the frozen differential", "null streams",
                     "axial generator and time-averaged pressure only"],
        residual=dict(signed_generator_below=2.e-11, moment=round(moment, 10),
                      sign_change=round(root, 10),
                      additional_absolute_energy_floor=round(w@abs(j), 9),
                      zero_axial_pressure_gap_floor=round(np.sqrt(3)*(w@abs(j)), 9),
                      minimum_for_both_profiles=round(w@both, 9),
                      radial_pressure_of_minimum=round(w@((1-a)*both), 9),
                      axial_gap=round(w@(a*d), 9), forward_error_below=1.e-9),
        single_return=dict(
            integrated_generator=round(-generator, 10), original_profile_floor=round(w@abs(existing), 9),
            cancelling_profile_floor=round(w@abs(new), 9), common_inventory_floor=round(average_min, 9),
            generous_budget=round(available, 9), axial_pressure_lower=round(gap_floor, 9),
            required_gap=round(-field_gap, 9), energy_floor_including_mean_gap=round(floor, 9),
            independent_spin_added=False, stress_compatible=False),
        orientation_rule_derived=False, physical_prediction=False)
