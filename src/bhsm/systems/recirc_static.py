"""Repeated partial reflection at one optical meridian. No replacement of rays."""
from math import pi

import numpy as np

from .boundary_echo import RETURN
from .gap_metric import require
from .selection_rays import intensity
from .transfer_band import angular, rectangle


def visits(speed, eps, drag, incoming=0.):
    """Torque and incident moment b, including b after the last visit. Axis zero is visit."""
    require(0 <= eps <= 1 and 0 < drag < np.inf, "fraction and positive drag")
    speed = np.asarray(speed, float)
    require(speed.ndim and len(speed) and np.isfinite(speed).all(), "finite speed coefficients")
    b = np.empty((len(speed)+1, *speed.shape[1:]))
    b[0] = incoming
    require(np.isfinite(b[0]).all(), "finite incident coefficient")
    for n, now in enumerate(speed):
        b[n+1] = (1-2*eps)*b[n]+2*eps*now
    return eps*drag*(b[:-1]-speed), b


def recovery_tail(eps, count):
    """Optimal subsequent amplitudes for one unit launch, with no terminal constraint."""
    require(0 < eps <= 1 and isinstance(count, int) and count > 0, "fraction and later visits")
    step = 2*eps**2/(1-eps+eps*count)
    return 2*eps-step*(np.arange(count)+1/(2*eps))


def moments(flux, gamma, order):
    """Columns for erasing initial odd intensity and adding one unit of steady speed.

    Rows are angular momentum, three current moments and the direct drift diagnostic.
    Fold across u=0. The mean encounter latitude y at fixed labels is |u|.
    """
    u, v, w = rectangle(0., 1., order)
    f, fu, fv = intensity(flux, 1.5/gamma, u, v)
    g, gu, gv = intensity(flux, 1.5/gamma, -u, v)
    du = (fu-gu)/2
    z = 2*(f+g)+u*du+v*(fv+gv)/2
    changes = np.stack([(g-f)/2, u*z-abs(u)*du], axis=-1)
    symbols = (angular(u+v, u-v, 3)-angular(v-u, -u-v, 3)).mean(axis=-2)/2
    rows = np.concatenate([np.broadcast_to(u, v.shape)[..., None], symbols], axis=-1)
    projected = np.einsum("ij,ijr,ijc->rc", w, rows, changes)
    j = np.arange(1, 4)
    read = np.array([-8*np.sqrt(2)/15, 8*np.sqrt(3)/35, 16/35])
    direct = (read*gamma/(2*j*(j+2)))@projected[1:]
    return np.vstack([projected, direct])


def free_limit(drag, inertia, initial_speed, initial_ray_momentum):
    """Shared linear speed for a strictly partial reflector and a freely moving support."""
    require(0 < drag < np.inf and 0 < inertia < np.inf, "positive finite inertias")
    return (inertia*initial_speed+initial_ray_momentum)/(inertia+drag*RETURN/2)


def audit(flux, gamma):
    """Finite optical controls. All free-motion results are linear coefficients."""
    matrix = moments(flux, gamma, 24)
    require(np.max(abs(matrix-moments(flux, gamma, 32))) < 1.e-9, "orbit quadrature")
    erased, ray_inertia = matrix[0]
    drag = ray_inertia/pi
    require(abs(erased-5) < 1.e-9 and abs(drag-297.7734363) < 1.e-7,
            "agreement with saved static impulse and even drag")
    eps = .25
    torque, b = visits(np.zeros(8), eps, drag, -erased/ray_inertia)
    impulse = torque*RETURN
    require(abs(impulse.sum()+ray_inertia*b[-1]+erased) < 1.e-11, "held momentum")
    launch = np.array([[1., 1., 1.], [0., 1., -1.]])
    loads, _ = visits(launch, eps, drag)
    work = -np.sum(loads*launch, axis=0)/(eps*drag)
    require(max(abs(work-[1., 1.5, 2.5])) < 1.e-12, "single, repeated and reversed pulses")
    recovered = {}
    for count in (1, 9):
        drive = np.r_[1., recovery_tail(eps, count)]
        loads, _ = visits(drive, eps, drag)
        ratio = 1+loads@drive/(eps*drag)
        require(abs(ratio-eps**2*count/(1-eps+eps*count)) < 1.e-12, "recoverable work")
        recovered[str(count)] = round(float(ratio), 10)
    inertia = ray_inertia
    speed = free_limit(drag, inertia, 0., -erased)
    delta = matrix[:, 0]+speed*matrix[:, 1]
    require(abs(inertia*speed+delta[0]) < 1.e-10, "free momentum")
    return dict(
        status="conditional static transport and linear motion about the paired optical sky",
        reflection_fraction=eps, return_time_at_rest="2*pi", odd_multiplier=1-2*eps,
        static=dict(impulses=np.round(impulse, 10).tolist(),
                    ray_momentum_after_eight=round(float(ray_inertia*b[-1]), 10),
                    limiting_support_impulse=-5, work=0,
                    limiting_direct_drift_change=round(float(matrix[-1, 0]), 13)),
        even_pulse=dict(work_over_single=work.round(10).tolist(),
                        maximum_recovered_fraction_by_later_visits=recovered,
                        supremum_recovered_fraction=eps),
        free_linear=dict(initial_support_speed=0, initial_ray_momentum_coefficient=-5,
                         ray_inertia=round(float(ray_inertia), 8), support_to_ray_inertia=1,
                         speed=round(float(speed), 13),
                         support_momentum=round(float(inertia*speed), 10),
                         ray_momentum=round(float(ray_inertia*speed), 10),
                         current_change=delta[1:4].round(10).tolist(),
                         direct_drift_change=round(float(delta[-1]), 13)),
        open_bath=False, geometry_feedback=False, physical_inertia_selected=False,
        electron_recovery_derived=False, physical_prediction=False)
