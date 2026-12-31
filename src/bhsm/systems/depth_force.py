"""Independent normal variation and polar load at launch. Energy rE, time t/r."""
import numpy as np
from scipy.special import roots_legendre

from . import return_contact as rc
from .gap_metric import require


def labels(x):
    """Identity material. Evaluate Lambda without subtracting from F squared."""
    c = np.cos(x)
    tail = 2*(np.pi/2-x-np.sin(x)*c)/np.pi
    return c, 1-tail, tail*(2-tail)


def moments(c, psi, y, v, occ):
    """Magnetic, tangential electric and radial electric moments in RH units."""
    from . import depth_local as local

    charge, _ = local.charge_and_current(c, local.reconstruct(c, psi), occ)
    flux = c.primitive@charge
    u, ux, speed = c.field@y, c.slope@y, c.field@v
    magnetic = (ux**2).sum(axis=1)+4*(u**2).sum(axis=1)/c.s**2
    electric = (speed**2).sum(axis=1)
    # Here the quadrature measure is sin(rho) d rho / 2 on the two caps.
    radial = (flux/(c.weight*c.s**2))**2/c.norm
    return np.array([magnetic, electric, radial])@(c.w*(1-c.weight))


def impulse(caps, base, kick):
    """Both signs, local variation at fixed displacement, no orbit evolution."""
    _, f, lam = labels(caps.x)
    v = caps.basis.T@rc.unpack(base)[2]
    d = caps.basis.T@rc.unpack(kick-base)[2]
    square, cross = (d*d).sum(axis=1), 2*(v*d).sum(axis=1)
    weight = caps.weight*f*f/lam
    moment = -weight@square
    return dict(energy=round(float(caps.weight@square/2), 13),
                mean_moment=round(float(moment), 13), interference=round(float(weight@cross), 13),
                gradient_per_pole_distance=round(float(16*moment/np.pi), 13))


def control_fields(x):
    """Compact axial data on the interior of the positive cap, prior to scaling."""
    k = 16/3
    a = k*(x-np.pi/16)
    s, t = np.sin(a), np.cos(a)
    b, bx = s**4, 4*k*s**3*t
    bxx = 4*k*k*s*s*(3*t*t-s*s)
    c, f, lam = labels(x)
    curl = 4/c**2
    v = -np.sqrt(bx**2+curl*b*b)/rc.ZETA
    vx = (bx*bxx+curl*b*(bx+np.tan(x)*b))/(rc.ZETA**2*v)
    log_p_x = -np.tan(x)-8*f*c*c/(np.pi*lam)
    acc = (bxx+log_p_x*bx-curl*b)/rc.ZETA**2
    return b, bx, v, vx, acc


def control(energy, order):
    """Odd Maxwell variation in the common field with an even projected source."""
    t, w = roots_legendre(order)
    x, dx = (5+3*t)*np.pi/32, w*3*np.pi/32
    c, f, lam = labels(x)
    b, bx, v, vx, acc = control_fields(x)
    h = (bx*bx+4*b*b/c**2)/rc.ZETA**2
    hd = 2*(bx*vx+4*b*v/c**2)/rc.ZETA**2
    scale2 = energy/(dx@(lam*c*(h+v*v)/2))
    rate = scale2*(dx@(f*f*c*(hd-2*v*acc)))
    # Point pressure and energy passing outward across the earlier inner cut.
    cut = np.pi/8
    c0, _, lam0 = labels(cut)
    _, slope, speed, _, _ = control_fields(cut)
    factor = scale2*lam0*c0/rc.ZETA**2
    require(np.max(abs(h-v*v)) < 1.e-12, "local Maxwell label balance")
    return np.array([factor*slope*slope, -factor*speed*slope, rate])


def audit(parent, mixed, path, coupled):
    energy = float(parent["results"]["contact"]["pulses"]["out"]["impulse_energy"])
    r = np.exp(float(path["log_radius"][1]))
    caps = rc.coefficients(float(mixed["results"]["induction"]["mR"]), r,
                           float(coupled["results"]["local"]["v0"]), 32)
    base, _ = rc.steady(caps)
    data = impulse(caps, base, rc.packet(caps, base, energy, 1))
    require(abs(data["energy"]-energy) < 1.e-13 and abs(data["interference"]) < 1.e-13
            and data["mean_moment"] < 0, "two electric signs")
    pressure, flux, rate = control(energy, 384)
    require(pressure > 0 and flux > 0 and rate < 0 and np.max(
        abs(control(energy, 192)-[pressure, flux, rate])) < 1.e-11, "odd Maxwell control")
    return dict(scope="incremental material variation at launch in rE units",
                assumptions=["independent normal state, no explicit matter dependence on F",
                             "fixed metric and material at rest, symmetric label variation",
                             "saved 32-mode velocity impulse, unchanged initial charge",
                             "separate odd wave with an even projected source"],
                velocity_impulse=data,
                separate_odd_control=dict(pressure_at_cut=round(float(pressure), 12),
                                          outward_power_at_cut=round(float(flux), 12),
                                          moment_derivative=round(float(rate), 12)),
                empirical_reference=None, relative_error=None,
                physical_prediction=False, recovery_established=False)
