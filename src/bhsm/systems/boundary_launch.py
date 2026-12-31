"""Autonomous illustrative launch from rest with a rotating face and fresh paths."""
from math import pi

import numpy as np
from numpy.polynomial.chebyshev import chebfit, chebval
from scipy.integrate import solve_ivp

from .boundary_recovery import compact, driven, matrices
from .boundary_stream import source, system
from .gap_metric import require


def interpolate(flux, gamma, omega, degree=3):
    """Interpolate collision integrals over the small speed interval, not time histories."""
    def sample(x):
        torque, rates = source(flux, gamma, omega*(x+1)/2, degree, 22)
        return np.r_[torque, rates.ravel()]

    x = np.cos(pi*np.arange(6)/5)
    coeff = chebfit(x, np.array([sample(t) for t in x]), 5)
    for t in [-.7, -.1, .4, .94]:
        require(max(abs(chebval(t, coeff)-sample(t))) < 1.e-10, "collision interpolation")
    return coeff


def launch(model, coeff, omega, inertia, samples=128):
    """Unit time is optical. Inertia is the supporting angular inertia per reflection fraction."""
    a, h, o, _, read, f = model
    degree = len(a)
    rho = 1/pi
    transport, stiffness, _ = matrices(model, rho)
    n, cols = len(h), degree+1
    size = f.shape[1]*cols
    hr = slice(1, 1+size)
    hi = slice(1+size, 1+2*size)
    pos = slice(hi.stop, hi.stop+n)
    vel = slice(pos.stop, pos.stop+n)
    freq = np.tile(2*np.arange(cols), f.shape[1])

    def total(real):
        return real.reshape(-1, cols).sum(axis=1)

    def rhs(_, state):
        speed = state[0]
        load = chebval(2*speed/omega-1, coeff)
        torque = load[0]
        real = state[hr]
        imag = state[hi]
        delta = load[1:]-rho*real-freq*imag
        x, v = state[pos], state[vel]
        src = total(real)
        conjugate = f.T@x
        conjugate[:degree] += a@src[:degree]
        j, e = state[-6:-4]
        return np.r_[torque/inertia, delta, freq*real-rho*imag, v,
                     -stiffness@x-2*rho*transport@v-f@src,
                     -torque-rho*j, -torque*speed-rho*e, rho*j, rho*e,
                     conjugate@total(delta), 2*rho*v@transport@v]

    times = np.linspace(0, 12*pi, samples+1)
    solution = solve_ivp(rhs, (0, times[-1]), np.zeros(vel.stop+6), t_eval=times,
                         method="DOP853", rtol=2.e-11, atol=2.e-14)
    require(solution.success, "combined response")
    measured, ledgers = [], []
    for row in solution.y.T:
        speed = row[0]
        x, v, src = row[pos], row[vel], total(row[hr])
        b = src[:degree]
        measured.append(read@(a@b+o@x))
        j, e, j_out, e_out, work, loss = row[-6:]
        energy = (v@v+x@stiffness@x+b@a@b)/2+x@f@src
        ledgers.append([inertia*speed+j+j_out, inertia*speed**2/2+e+e_out, energy+loss-work])
    require(np.max(abs(np.asarray(ledgers))) < 1.e-10, "angular, ray energy and response work")
    _, end = equilibrium(model, coeff, 1.)
    require(max(abs(solution.y[0]/omega)) <= 1.000001, "angular rate control")
    return dict(inertia_per_fraction=compact(inertia),
                terminal_response=compact(end), terminal_speed_ratio=compact(solution.y[0, -1]/omega),
                end_response_ratio=compact(measured[-1]/end), speed=np.round(solution.y[0]/omega, 7).tolist(),
                signal=np.round(np.array(measured)/end, 7).tolist(),
                time_over_pi=np.round(times/pi, 7).tolist(), work=compact(solution.y[-2, -1]),
                exported=compact(solution.y[-1, -1]), angular_residual_below=1.e-10,
                work_residual_below=1.e-10)


def equilibrium(model, coeff, x):
    rho = 1/pi
    cols = len(model[0])+1
    loading = chebval(x, coeff)[1:].reshape(-1, cols)
    src = loading@(rho/(rho*rho+(2*np.arange(cols))**2))
    return driven(model, src, matrices(model, rho)[1])


def audit(flux, gamma, omega, slope):
    model = system(flux, gamma, 3)
    coeff = interpolate(flux, gamma, omega)
    _, clamped = equilibrium(model, coeff, -1)
    _, free = equilibrium(model, coeff, 1)
    return dict(degree=3, fixed=compact(clamped), moving=compact(free),
                relative_change=compact(free/clamped-1),
                illustrative=launch(model, coeff, omega, -pi*slope),
                inertia_derived=False, material_skin_derived=False)
