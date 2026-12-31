"""Odd axial Maxwell pressure through depth, in energy rE and time t/r.

This is an inverse requirement on a proposed geometric drive, with two
existing canonical gauge directions and a projected even source.
"""
from functools import lru_cache

import numpy as np
from scipy.special import roots_legendre

from .gap_metric import require
from .return_radial import ZETA


def grid(order):
    node, weights = roots_legendre(order)
    return (node+1)*np.pi/4, weights*np.pi/4


def labels(x):
    """Signed F and stable weight on the two identity caps."""
    r = np.pi/2 - np.abs(x)
    require(np.all(r >= 0), "depth outside the caps")
    u = r*r
    tail = np.where(r < .01, 4*r**3/(3*np.pi)*(1-u/5+2*u**2/105-u**3/945),
                    (2*r-np.sin(2*r))/np.pi)
    return np.sign(x)*(1-tail), tail*(2-tail)


def profile(x):
    c, s = np.cos(x), np.sin(x)
    return s*c**4, c**3*(1-5*s**2), s*c**2*(25*s**2-13)


@lru_cache(None)
def moments(order):
    x, dx = grid(order)
    c = np.cos(x)
    f, lam = labels(x)
    b, bx, _ = profile(x)
    h = (bx**2+4*(b/c)**2)/ZETA**2
    nu2 = (dx@(c*f*f*h))/(dx@(c*f*f*b*b))
    energy = .5*dx@(lam*c*(h+nu2*b*b))
    return float(np.sqrt(nu2)), float(energy)


def target(x, energy, order=192):
    """Return frequency, amplitude, bare shape and slope, scaled axial drive.

    Multiply the scaled drive by (cos(nu*t/r), sin(nu*t/r)) for the common
    and difference directions. The positions use amplitude times bare shape.
    """
    require(energy > 0, "positive excess energy")
    nu, unit = moments(order)
    a = np.sqrt(energy/unit)
    c, s = np.cos(x), np.sin(x)
    f, lam = labels(x)
    b, bx, bxx = profile(x)
    ratio = np.divide(c**5, lam, where=lam > 0, out=np.zeros_like(c))
    logp_bx = (-s*c**2-8*f*ratio/np.pi)*(1-5*s*s)
    force = (4*s*c*c-bxx-logp_bx)/ZETA**2-nu*nu*b
    return nu, float(a), b, bx, a*force

def axial_reference(caps, projected):
    """Recover the old neutral static axial column without replaying the rotation."""
    column = caps.h/caps.d
    column *= projected/(caps.h@column)
    return caps.basis.T@column, caps.slope.T@column


def corrected_profile(x, alpha):
    """Odd shape, higher tip order and one free coefficient for the second pole."""
    s, c = np.sin(x), np.cos(x)
    b = s*c**6
    bx = c**5*(1-7*s*s)
    bxx = s*c**4*(49*s*s-19)
    q = 1-alpha*s*s
    qx = -2*alpha*s*c
    qxx = -2*alpha*(c*c-s*s)
    return b*q, bx*q+b*qx, bxx*q+2*bx*qx+b*qxx


def cross_load(caps, projected, b, bx):
    x = caps.x
    f, lam = labels(x)
    u, ux = axial_reference(caps, projected)
    return (-2/ZETA**2)*(caps.weight@(f/lam*(bx*ux+4*b*u/np.cos(x)**2)))


def orthogonal(caps, projected):
    """Force the signed cross moment to vanish for both axial background fields."""
    vals = [cross_load(caps, projected, *corrected_profile(caps.x, a)[:2]) for a in (0., 1.)]
    return float(vals[0]/(vals[0]-vals[1]))


def corrected_target(x, energy, alpha, order=192):
    """Second inverse target, including the independent two-pole condition."""
    nodes, weights = grid(order)
    c = np.cos(nodes)
    f, lam = labels(nodes)
    b, bx, _ = corrected_profile(nodes, alpha)
    h = (bx**2+4*(b/c)**2)/ZETA**2
    nu2 = (weights@(c*f*f*h))/(weights@(c*f*f*b*b))
    unit = .5*weights@(lam*c*(h+nu2*b*b))
    a = np.sqrt(energy/unit)
    c, s = np.cos(x), np.sin(x)
    f, lam = labels(x)
    b, bx, bxx = corrected_profile(x, alpha)
    ratio = np.divide(c*c*bx, lam, out=np.zeros_like(c), where=lam > 0)
    drive = (4*b/(c*c)-bxx+s*bx/c+8*f*ratio/np.pi)/ZETA**2-nu2*b
    return float(np.sqrt(nu2)), float(a), b, bx, a*drive

def inertia(x, r):
    """Bare material kinetic density on the round lift, in the r clock."""
    from . import return_material as rm

    join = 2*ZETA*r
    volume = rm.V*(join/rm.RF)**7
    X = 7/join**2
    K = 1+X**3
    y, dy = grid(128)
    I = volume*K*(dy@(np.cos(y)**3*labels(y)[1]))
    return volume/r*(K-3*X**2/(4*I**2))*np.cos(x)**3*labels(x)[1]


def reaction(x, nu, amplitude, alpha, order):
    """Folded label force for the motion whose mean polar moment is zero."""
    y, w = grid(order)
    span = (np.pi/2-x)/(np.pi/2)
    t = x[:, None]+span[:, None]*y
    f, _ = labels(t)
    b, bx, _ = profile(t) if alpha is None else corrected_profile(t, alpha)
    h = f*np.cos(t)*amplitude**2*(nu**2*b*b-(bx**2+4*(b/np.cos(t))**2)/ZETA**2)
    return 16/np.pi*np.cos(x)*np.sin(x)*span*(h@w)

def width_limit(r, budget):
    """Uniform lower inertia and necessary effective frequency on 0 <= w < log(2)/2."""
    join = 2*ZETA*r
    volume = np.pi**4*join**7/2
    volume_floor = volume*22528/(4725*np.pi**2)
    bare = (1+(6/join**2)**3)*(1-3/(4*volume_floor**2))
    inertia_floor = (volume/r)*bare*15675392/(38201625*np.pi**2)
    speed_ceiling = np.sqrt(2*budget/inertia_floor)
    product = 3/(16*np.sqrt(2)*ZETA**2)
    return np.array([inertia_floor, speed_ceiling, product, product/speed_ceiling])


def _num(x):
    return float("%.10g" % x)


def control(caps, projected, r, energy, alpha, order=128):
    """Compare the required source, cap force and initial kinetic work."""
    x, dx = grid(order)
    f, lam = labels(x)
    s, c = np.sin(x), np.cos(x)
    tau = 4*c*c/np.pi
    jp = tau*(tau*c*(1+f*f)-3*s*f*lam)/(lam*lam)
    require(np.min(jp) > 0, "positive polar virial")
    if alpha is None:
        nu, a, b, bx, source = target(x, energy)
        shape, slope = profile(caps.x)[:2]
    else:
        nu, a, b, bx, source = corrected_target(x, energy, alpha)
        shape, slope = corrected_profile(caps.x, alpha)[:2]
    w = dx*lam*c
    curl = 4*(b/c)**2/ZETA**2
    h = (bx/ZETA)**2+curl
    energy_check = .5*a*a*(w@(nu*nu*b*b+h))
    pressure = energy_check-a*a*(w@curl)
    moment = a*a*(dx@(c*f*f*(h-nu*nu*b*b)))
    cross = a*cross_load(caps, projected, shape, slope)
    virial = a*a*(dx@(jp*b*b))/ZETA**2
    demand = a*(dx@(c*f*f*source*b))
    norm = np.sqrt(w@(source*source))
    minimum = virial/(a*np.sqrt(w@((f*f*b/lam)**2)))
    require(abs(energy_check-energy) < 1.e-14 and abs(moment) < 1.e-14 and
            abs(virial+demand) < 1.e-14 and 0 < minimum <= norm, "axial load and work")
    load = reaction(x, nu, a, alpha, 80)
    m = inertia(x, r)
    width = c*s
    mw = dx@(m*width*width)
    fw = -dx@(width*load)
    local_work = dx@(load*load/m)
    require(0 < fw*fw/mw < local_work, "material response hierarchy")
    return dict(frequency=_num(nu), amplitude=_num(a), energy=_num(energy_check),
                reversal_alpha=alpha if alpha is None else _num(alpha),
                axial_pressure_radial=_num(pressure), difference_cross_coefficient=_num(cross),
                weighted_drive_pairing=_num(demand), drive_norm=_num(norm),
                necessary_drive_norm=_num(minimum), peak_opposite_power=_num(nu*a*abs(w@(source*b))/2),
                width_mass=_num(mw), width_force=_num(fw),
                relative_width_curvature=_num(fw*fw/(mw*energy)),
                relative_local_curvature=_num(local_work/energy))


def audit(depth, parent, mixed, path, coupled):
    from . import return_contact as rc

    prior = parent["results"]["contact"]
    energy = depth["results"]["force"]["velocity_impulse"]["energy"]
    require(energy == prior["pulses"]["out"]["impulse_energy"], "same smaller excess")
    larger = prior["pulses"]["in"]["impulse_energy"]
    r = np.exp(float(path["log_radius"][1]))
    require(abs(r-parent["results"]["radial"]["radius"]) < 1.e-9, "same angular clock")
    caps = rc.coefficients(float(mixed["results"]["induction"]["mR"]), r,
                           float(coupled["results"]["local"]["v0"]), 32)
    projected = prior["projected_neutral"][2]
    alpha = orthogonal(caps, projected)
    symmetric = control(caps, projected, r, energy, None)
    two_sided = control(caps, projected, r, energy, alpha)
    require(6.e-7 < symmetric["difference_cross_coefficient"] < 7.e-7 and
            abs(two_sided["difference_cross_coefficient"]) < 1.e-16, "independent polar moments")
    floor, speed, product, threshold = width_limit(r, larger)
    require(floor > 1300 and speed < .000789 and threshold > 149, "available width energy")
    # Only the scale of the projection residual is significant at machine precision.
    two_sided["difference_cross_coefficient"] = "absolute value below 1e-16"
    return dict(symmetric_target=symmetric, two_sided_target=two_sided,
                width=dict(upper_energy=larger, minimum_inertia=_num(floor),
                           maximum_speed=_num(speed), necessary_product=_num(product),
                           necessary_frequency=_num(threshold)),
                assumptions=["fixed cap metric, projected even charge and canonical gauge pair",
                             "odd inverse drive, not inferred from the parent",
                             "width kinetic budget excludes release from the background",
                             "quadratic join inertia on a conditional round lift at the saved radius"],
                scope="necessary polar reaction and inverse source in rE units",
                physical_prediction=False, restoration_established=False)
