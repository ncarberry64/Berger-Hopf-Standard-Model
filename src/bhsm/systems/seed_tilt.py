"""Two-angle charged beats and separate first-shape slopes on the central tube."""
from math import atan2, comb, cos, hypot, sqrt

import numpy as np
from numpy.polynomial import Polynomial

from .binding_contact import constants
from .formation_gravity import modes
from .forward_tube import flight, sky
from .gap_metric import require


def beat(n, mu):
    """Positive free levels. The spatial overlap uses the unit complex cubic 2w^3."""
    lo, hi = sorted([5, n])
    require(hi-lo == 3, "degree-three difference")
    projection = 2*sqrt((lo+1)*(hi+1))/(hi+1)
    a, b = lo+1.5, hi+1.5
    theta, phi = atan2(mu, a)/2, atan2(mu, b)/2
    energy = hypot(a, mu), hypot(b, mu)
    frequency = energy[1]-energy[0]
    rho = projection*cos(theta-phi)
    current = projection*cos(theta+phi)
    require(abs(frequency*rho-3*current) < 1.e-12, "free beat continuity")
    return dict(levels=[lo, hi], frequency=frequency,
                detuning=[frequency-row["frequency"] for row in modes()],
                spatial_projection=projection, cubic_power_fraction=4*(lo+hi+1)/(hi+1)**2,
                density=rho, hopf_current=current, lapse_vertex=rho*sum(energy)/2)


def powers(x):
    """Powers of the unit-normalized cubic components, starting with z1 cubed."""
    return np.array([comb(3, j)*x**(3-j)*(1-x)**j for j in range(4)])


def moments(order):
    mu, u, v, weight = sky(order)
    span = flight(.5, mu, u, v)[0]
    w = 4*weight*mu**2*span
    return np.array([w.sum(), (w*(u*u+v*v)/2).sum(), 3*(w*(u*u-v*v)**2/4).sum()])


def slope_polynomials(moment):
    """Phi slope on h^2, E, polynomial in t=2x-1. For psi use -t."""
    t = Polynomial([0., 1.])
    v = (1-t*t)/4
    p = 1-3*v
    # Odd under axis exchange. Rows multiply d1,d3 for (3,0) then (2,1).
    c1, c3, m1, m3 = np.array([[153, -234, 81], [9, 30, 9],
                               [-183, 474, -243], [33, -22, -27]])@moment/32
    d1 = t*((1-v)*c1+3*v*m1)
    d3 = t*((1-v)*c3+3*v*m3)
    scale = 3*moment[0]/16
    return (scale*(180*p-80)+5*(d1-d3), scale*(26-44*p)+3*d3-d1)


def slopes(moment, t):
    h2, energy = slope_polynomials(moment)
    return np.array([[h2(z), energy(z)] for z in (t, -t)])


def windows(moment):
    """All open positive-coefficient intervals in |2x-1|."""
    roots = [0., 1.]
    for poly in slope_polynomials(moment):
        roots.extend(abs(float(r.real)) for r in poly.roots() if np.isreal(r) and abs(r) < 1)
    edges = sorted(set(roots))
    return [[a, b] for a, b in zip(edges, edges[1:]) if np.min(slopes(moment, (a+b)/2)) > 0]


def audit(electron):
    mu, _ = constants(electron)
    coarse, fine = moments(64), moments(128)
    intervals = windows(fine)
    require(len(intervals) == len(windows(coarse)) == 1, "one tilt window in absolute imbalance")
    error = float(np.max(abs(np.array(intervals)-windows(coarse))))
    t = 1/sqrt(3)
    x = (1+t)/2
    lo = np.array([1/2, 1/12, 1/32])
    hi = np.array([8/15, 2/21, 4/105])
    columns = np.stack([slopes(e, t) for e in np.eye(3)], axis=-1)
    lower = np.minimum(columns*lo, columns*hi).sum(axis=-1)
    require(error < 1.e-8 and np.min(lower) > .0254 and np.all(fine > lo) and np.all(fine < hi),
            "tilted cube positive for both axes")
    beats = [beat(n, mu) for n in (2, 8)]
    return dict(status="free charged beat projected onto a separate hidden-sky release",
                mass=mu, beats=beats, gravity_frequencies=[m["frequency"] for m in modes()],
                moments=fine.tolist(), slope_rows=["phi", "psi"], slope_columns=["h_squared", "E"],
                phi_polynomials_ascending=[f.coef.tolist() for f in slope_polynomials(fine)],
                positive_absolute_imbalance=intervals[0], endpoint_refinement=error,
                positive_alignment_intervals=[[(1-b)/2, (1-a)/2] for a, b in intervals]
                                             + [[(1+a)/2, (1+b)/2] for a, b in intervals],
                equal_tilt=slopes(fine, 0.).tolist(), axial=slopes(fine, 1.).tolist(),
                example=dict(x=x, powers=powers(x).tolist(), slopes=slopes(fine, t).tolist(),
                             lower_bounds=lower.tolist(), opposed_pair_angular_change=[-5*x, 5*x]),
                orientation_selected=False, source_transfer_derived=False,
                nonlinear_stability_proved=False, physical_prediction=False)
