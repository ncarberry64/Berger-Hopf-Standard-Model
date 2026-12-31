"""Closed specular return at one phi meridian, with both sides illuminated."""
from math import pi

import numpy as np

from .gap_metric import require
from .selection_rays import intensity

RETURN = 2*pi


def coefficients(flux, gamma, order):
    """Normalized volume convention. x is the local phi component of velocity."""
    nodes, weights = np.polynomial.legendre.leggauss(order)
    r = (1+nodes[:, None, None])/2
    x = np.r_[1+nodes, -1-nodes][None, :, None]/2
    z = np.cos(np.pi*np.arange(2*order)/order)[None, None, :]
    y = r*r
    u, v = r*x, np.sqrt((1-y)*(1-x*x))*z
    # dy times normalized sky measure, splitting the two signs at grazing incidence.
    w = r*weights[:, None, None]*np.r_[weights, weights][None, :, None]/(8*order)
    f, fu, fv = intensity(flux, 1.5/gamma, u, v)
    g, gu, gv = intensity(flux, 1.5/gamma, -u, v)
    even = (f+g)/2
    du, dv = (fu-gu)/2, (fv+gv)/2
    jump = 2*(u*(4*even+u*du+v*dv)-y*du)
    torque = np.sum(w*x*abs(x)*f)/pi
    drag = 2*np.sum(w*r*abs(x)*even)/pi
    echo = np.sum(w*x*abs(x)*jump)/pi
    return np.array([torque, drag, echo])


def response(speed, drag):
    """Linear torque on the face. Axis zero labels consecutive visits at a given phase."""
    speed = np.asarray(speed, dtype=float)
    incoming = np.zeros_like(speed[0])
    torque = []
    for now in speed:
        torque.append(drag*(2*incoming-now))
        incoming = now-incoming
    return np.asarray(torque)


def audit(flux, gamma):
    raw = coefficients(flux, gamma, 28)
    require(max(abs(raw-coefficients(flux, gamma, 38))) < 1.e-8, "closed sky quadrature")
    first, drag, echo = raw
    require(abs(first*RETURN+10) < 1.e-8, "first angular impulse")
    require(drag > 0 and abs(echo-2*drag) < 1.e-8, "return coefficient")
    visits = np.array([[1., 0.], [1., 1.], [1., -1.], [1., 2.], [1., .5]])
    work = -np.sum(response(visits.T, drag)*visits.T, axis=0)/drag
    require(max(abs(work-[1., 0., 4., 1., .25])) < 1.e-12, "delayed work")
    return dict(meridian_modulus="2*pi", return_time_at_rest="2*pi",
                first_torque=round(float(first), 10),
                static_impulses=[-10, 10], initial_even_drag=round(float(drag), 8),
                first_even_echo=round(float(echo), 8),
                even_pulse_work_ratios=dict(one=1, repeated=0, reversed=4),
                closed_long_time_drag_at_constant_speed=0,
                echo_scope="velocity-linear torque on the reflection-even sky at fixed finite delays",
                open_bath=False, full_recovery_derived=False, physical_prediction=False)
