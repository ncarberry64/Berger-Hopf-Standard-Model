"""Fixed ray weights and a perturbed gravitational scale on the optical parent."""
from dataclasses import dataclass

import numpy as np
from scipy.optimize import brentq

from . import circulation_streams as streams
from .gap_metric import require


@dataclass
class Background:
    s: np.ndarray
    ds: np.ndarray
    lap: np.ndarray
    gamma: float
    ell: float
    m: np.ndarray
    energy: np.ndarray
    pressures: np.ndarray


def background(a, circulation, stationary=None):
    """Rebuild the small static correction if it has not already been supplied."""
    old = circulation["results"]["streams"]
    gamma = a.lam/3
    if stationary is None:
        stationary = streams.response(a, gamma)
    f, state, target, flux, c = stationary
    u, du, lap, delta = state
    ell = 1.5+gamma*delta
    geom = streams.corrections(a, state, gamma)
    bath = 1.5/gamma
    e = bath+geom["energy"]
    p = np.array([bath/3+geom[k] for k in ("pressure", "p11", "p22")])
    require(abs(ell-old["lambda_radius_squared"]) < 1.e-13 and
            abs(gamma-old["gamma"]) < 1.e-13 and
            abs(bath-a.w@target["energy"]-old["mean_parent_energy"]) < 1.e-7 and
            abs(bath-flux.bath-old["minimum_population_bound"]) < 1.e-4 and
            abs(a.contrast(c)-old["contrast"]) < 1.e-9, "same population and couplings")
    return Background(1+gamma*u, gamma*du, gamma*lap, gamma, ell, f["scalar"], e, p)


def projected_force(a, bg):
    """Linear lapse-weighted volume response in fixed lapse, zero shift."""
    s = bg.s
    coeff = bg.ell*s**2+bg.gamma*bg.pressures/s**2
    metric = np.max(abs(coeff-2))
    # Polynomial envelope for the fitted equilibrium, including unsampled points.
    n = np.arange(1, a.field_order)
    w = np.sqrt(2*n+1)*abs(a.v[:, 1:].T@(a.w*bg.lap))
    magnitude = sum(w/(4*n*(n+1)))
    grad, lap = sum(w)/4, sum(w)
    floor = 1-magnitude
    envelope = (2*abs(bg.ell-1.5)+2*bg.ell*magnitude*(2+magnitude)
                +2*(lap+2*grad)/floor+3*grad**2/floor**2)
    spin = bg.gamma*a.mu*(1+magnitude)
    ratio = a.w@(s**3*coeff.sum(axis=0))/(3*(a.w@s**3))
    threshold = brentq(lambda x: 2*bg.ell*x**3/3-x-bg.gamma*a.mu/3, 1., 1.001,
                       xtol=1.e-15)
    require(metric < envelope < 1.e-9 and spin < 5.e-7 and abs(ratio-2) < 1.e-9,
            "outward homogeneous acceleration")
    return dict(linear_initial_force_per_volume=round(ratio, 12),
                largest_sampled_metric_coefficient=round(metric, 15),
                spinor_coefficient=round(spin, 14),
                metric_coefficient_envelope=round(envelope, 15),
                simultaneous_ratio_needed_for_turn=round(2/(envelope+spin), 1),
                conformal_expansion_threshold_excess=round(threshold-1, 14))


def constrained(a, bg, alpha, degree=16):
    """Resolve the double root of the Hamiltonian constraint before solving for expansion."""
    s, ds, lap = bg.s, bg.ds, bg.lap
    k = 4*a.y*(1-a.y)
    basis = a.v[:, 1:degree+1]
    diff = a.dv[:, 1:degree+1]
    n = np.arange(1, degree+1)
    spec = 4*n*(n+1)
    coef = np.zeros(degree)
    for _ in range(7):
        u, du = basis@coef, diff@coef
        lu = -basis@(spec*coef)
        w = s**2*(1+alpha*u)
        dw = 2*s*ds*(1+alpha*u)+alpha*s**2*du
        lw = (2*s*lap+2*k*ds**2)*(1+alpha*u)+alpha*(4*s*k*ds*du+s**2*lu)
        radius = s+alpha*w
        q = ((3-6*bg.ell*s**2)*w**2-2*w*lw+k*dw**2
             -4*bg.ell*alpha*s*w**3-bg.ell*alpha**2*w**4)
        rate2 = -(a.w@q)/(3*(a.w@radius**4))
        source = q+3*rate2*radius**4-2*(s**3-1)*lu-6*s*s*k*ds*du
        residual = source-2*lu
        if max(abs(residual)) < 1.e-13:
            break
        coef = -(basis.T@(a.w*source))/(2*spec)
    require(rate2 > 0 and max(abs(residual)) < 1.e-11, "perturbed scalar constraint")
    # Outward expansion above equilibrium, contraction below it.
    rate = alpha*np.sqrt(rate2)
    return (radius, ds+alpha*dw, lap+alpha*lw, rate, max(abs(residual)),
            -4*alpha*(s*dw+w*ds+alpha*w*dw))


def launch(a, bg, alpha, degree=16):
    s, ds, lap, h, residual, shear = constrained(a, bg, alpha, degree)
    gamma = bg.gamma
    energy = bg.energy+a.mu*bg.m*(s-bg.s)
    trace = bg.pressures.sum(axis=0)
    accel = bg.ell/3-gamma*(energy+trace)/(6*s**4)
    normal = a.w@(bg.pressures[0]/s**4)
    grad = 4*a.y*(1-a.y)
    check = 3*s**2-2*s*lap+grad*ds**2+(3*h*h-bg.ell)*s**4-gamma*energy
    lower = 2*bg.ell*(a.w@s)**3/3-a.w@s-gamma*a.mu/3
    require(max(abs(check)) < 1.e-12 and min(accel*alpha) > 0. and
            max(abs(shear)) > 1.e-16, "initial geometry and directional force")
    return dict(displacement=alpha, mean_scale=round(a.w@s, 12),
                uniform_normal_expansion_rate=round(h, 12),
                mean_normal_pressure=round(normal, 9),
                local_geodesic_acceleration_range=[round(v, 12) for v in (min(accel), max(accel))],
                hamiltonian_residual_below=1.e-12, scaled_constraint_residual_below=1.e-11,
                conformal_phase_stress_defect_per_displacement=round(max(abs(shear/alpha)), 15),
                conformal_mean_acceleration_lower=round(lower, 12))


def audit(circulation, a, stationary=None):
    bg = background(a, circulation, stationary)
    rows = [launch(a, bg, x) for x in (-.001, -.00001, .00001, .001)]
    fine = launch(a, bg, .001, degree=20)
    require(abs(fine["uniform_normal_expansion_rate"]-rows[-1]["uniform_normal_expansion_rate"])
            < 1.e-11 and rows[2]["conformal_mean_acceleration_lower"] > 0,
            "gravity scale resolution")
    return dict(status="fixed-population constraint data and linear gravitational volume response",
                assumptions=["saved static optical solution and gravity parameters",
                             "fixed particle mass, normalized charged pair and conserved neutral rays",
                             "initial conformal spatial displacement and uniform physical expansion",
                             "linear volume equation at fixed lapse and zero shift",
                             "conformal continuation test is conditional on all directional equations"],
                gamma=round(bg.gamma, 14), lambda_radius_squared=round(bg.ell, 14),
                initial_mean_normal_pressure=round(a.w@(bg.pressures[0]/bg.s**4), 9),
                linear=projected_force(a, bg), launches=rows,
                conformal_continuation_with_these_data=False,
                full_nonlinear_instability_proved=False, physical_prediction=False,
                empirical_reference=None, relative_error=None)
