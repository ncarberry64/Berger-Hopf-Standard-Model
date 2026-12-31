"""Moving single meridian. Both incident hemispheres of the saved optical population."""
from math import pi

import numpy as np
from scipy.optimize import brentq

from .gap_metric import require


def _sky(flux, gamma, y, omega, order, azimuths, subset):
    """Integrated torque, its slope and incident and outgoing energy per dy."""
    require(abs(omega) < 1 and gamma > 0, "timelike face and positive coupling")
    x, w = np.polynomial.legendre.leggauss(order)
    angles = 2*pi*np.arange(azimuths)/azimuths
    r = np.sqrt(np.atleast_1d(y)).reshape(-1, 1, 1)
    require(np.all((r > 0) & (r <= 1)), "meridian away from degenerate axis")
    speed = r*omega
    norm = 1-speed**2
    parts = []
    intervals = [(-1., speed), (speed, 1.)]
    if subset:
        require(omega < 0, "negative speed for the recross control")
        intervals = [(2*speed/(1+speed**2), speed)]
    for left, right in intervals:
        s = left+(right-left)*(x[None, :, None]+1)/2
        other = np.sqrt((1-r*r)*(1-s*s))*np.cos(angles)
        intensity = 1.5/gamma-flux.signed(r*s, other)
        # Area dy/(2 pi sqrt(y)), uniform azimuth, normal direction cosine ds/2.
        rel = s-speed
        weight = intensity.mean(axis=2, keepdims=True)*abs(rel)*w[None, :, None]
        weight *= (right-left)/(8*pi*r)
        doppler = (1-2*speed*s+speed*speed)/norm
        factors = (2*r*rel/norm, -4*r*r*(1-speed*s)/norm**2, 1., doppler)
        parts.append([(weight*g).sum(axis=(1, 2)) for g in factors])
    # The second row for the restricted interval integrates only the local derivative.
    # Its moving endpoints are irrelevant to the full-sky derivative.
    return np.sum(parts, axis=0)


def local(flux, gamma, y, omega, order=24, azimuths=40):
    """Rows per dy, per unit weak reflection fraction. Columns correspond to y."""
    return _sky(flux, gamma, y, omega, order, azimuths, False)


def integrated(flux, gamma, omega, end=1., nodes=36, order=24, azimuths=40, *, subset=False):
    """Integrate from zero to end using sqrt(y) to regularize the area element."""
    require(0 < end <= 1, "partial meridian")
    x, w = np.polynomial.legendre.leggauss(nodes)
    y = end*((x+1)/2)**2
    return _sky(flux, gamma, y, omega, order, azimuths, subset)@(w*end*(x+1)/2)


def terminal(flux, gamma, nodes=36, order=24, azimuths=40):
    """Zero whole-face torque on the fixed fresh sky."""
    def force(omega):
        return integrated(flux, gamma, omega, nodes=nodes, order=order, azimuths=azimuths)[0]
    return brentq(force, -.25, .25, xtol=1.e-15)


def audit(flux, gamma):
    require(1.5/gamma > flux.bath, "positive incident sky")
    omega = terminal(flux, gamma)
    torque, slope, incoming, outgoing = integrated(flux, gamma, omega)
    fine = integrated(flux, gamma, omega, nodes=48, order=32, azimuths=56)
    require(abs(omega-terminal(flux, gamma, 48, 32, 56)) < 1.e-12, "terminal speed refinement")
    require(np.max(abs(fine-[torque, slope, incoming, outgoing])) < 1.e-9, "load refinement")
    require(abs(torque) < 1.e-10 and slope < 0 and abs(incoming-outgoing) < 1.e-10,
            "zero net transfer at the torque root")
    # Every stationary ray with nonzero first angular momentum passes one meridian
    # per 2 pi of optical time and reverses that momentum on reflection.
    initial = integrated(flux, gamma, 0.)[0]
    require(abs(pi*initial+5) < 1.e-8, "static momentum inventory")
    for trial in [-.1, -.01, 0., .01, .1]:
        force, deriv, inc, out = integrated(flux, gamma, trial)
        require(deriv < 0 and (trial-omega)*force < 0, "dissipative relative work")
        require(abs(inc-out-trial*force) < 1.e-10, "ray work on translating face")
    turning = brentq(lambda y: local(flux, gamma, y, omega)[0, 0], .4, .9)
    transport = integrated(flux, gamma, omega, turning)[0]
    y = np.linspace(0, 1, 33)
    samples = np.r_[0., local(flux, gamma, y[1:], omega)[0]]
    require(transport > 0 and min(samples[1:23]) > 0 > max(samples[23:]), "opposing torques")
    _, _, incident, _ = integrated(flux, gamma, omega, subset=True)
    require(0 < incident < incoming, "nonempty recross subset")
    return dict(omega=round(float(omega), 14), torque_at_rest=round(float(initial), 10),
                slope=round(float(slope), 9), torque_residual_below=1.e-10,
                incident=round(float(incoming), 9), outgoing=round(float(outgoing), 9),
                torque_zero_y=round(float(turning), 10), transport=round(float(transport), 10),
                transport_power=round(float(omega*transport), 10), y=y.tolist(),
                torque=np.round(samples, 9).tolist(),
                guaranteed_recross_fraction=float(f"{incident/incoming:.9g}"),
                fresh_sky=True, reflection_fraction_factored_out=True,
                inertia_selected=False, closed_recovery_proved=False, physical_prediction=False)
