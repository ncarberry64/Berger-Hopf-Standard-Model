"""Conditional angular tangent of the identity join, in the saved t/r clock."""
from dataclasses import dataclass

import numpy as np
from scipy.linalg import eigh
from scipy.special import eval_jacobi, roots_legendre

from . import axial_material as am, axial_tensor as at
from .gap_metric import require
from .return_radial import ZETA


def m0(r):
    """Coefficient of Lambda cos(x)^5 using the earlier bare kappa1=1 join."""
    return float(am.inertia(np.array([0.]), r)[0]/16)


def inertia(x, r):
    """Horizontal angular inertia per dx/2. Both caps are included."""
    return m0(r)*am.labels(x)[1]*np.cos(x)**5


def coefficients(r):
    """Keep the alternate frozen gauge conventions separate."""
    rf = 2*r*ZETA
    raw = np.pi**2*rf**5
    X = 7/rf**2
    K = 1+X**3
    vol = np.pi**4*rf**7/2
    x, dx = am.grid(128)
    layer = vol*(dx@(np.cos(x)**3*am.labels(x)[1]))
    k = 1/raw+X**3
    altered = vol/(16*r)*(k-3*X*X/(4*(k*layer)**2))
    return dict(bare=m0(r), action_rescaled=m0(r)/raw,
                frozen_weight_absorbed=m0(r)/(raw*K), changed_linear_term=altered)


def displacements(x, theta, theta_x, gamma, gamma_x):
    """Gradient integrand after factoring out m_vertical/(2 zeta^2)."""
    a = (1+np.sin(x))/2
    b = (1-np.sin(x))/2
    ax = np.cos(x)/2
    return (a*b*theta_x**2+(gamma_x-ax*theta)**2+2*b/a*(gamma-a*theta)**2)


def rigid_turn(x, angle, derivative):
    """Common-right displacement for a rotation of u only."""
    a = (1+np.sin(x))/2
    return angle*a, angle*np.cos(x)/2+derivative*a


@dataclass
class Spectrum:
    lam: np.ndarray
    load: np.ndarray
    moment: np.ndarray
    angular: float
    inertia_clock: float


def spectrum(parent, count=32, order=224):
    """Even, zero-total-generator modes. No wave velocities adjusted in this test."""
    require(order >= 3*count and count >= 2, "join angular quadrature")
    freq, parts, omega, spin = at.contact_profiles(parent)
    r = parent["results"]["radial"]["radius"]
    t, w = roots_legendre(order)
    s = np.sqrt(1-t*t)
    _, lam = at.polar(np.arccos(abs(t)))
    wt = w*lam*s**4/2
    # t=sin x. Lambda has cubic zeros, so Lambda s^4 is comparable to s^7.
    k = np.arange(count)*2
    u = np.array([eval_jacobi(i, 3.5, 3.5, t) for i in k])
    ux = np.zeros_like(u)
    for i in range(1, count):
        ux[i] = .5*(k[i]+8)*s*eval_jacobi(k[i]-1, 4.5, 4.5, t)
    mass = (u*wt)@u.T
    stiff = (ux*wt)@ux.T
    d, tr = eigh(stiff, mass)
    modes = tr[:, 1:].T@u
    field = np.sin(np.outer(np.arccos(t), freq))@parts
    density = omega*lam*(field**2).sum(axis=1)-spin*(15/(2*np.pi))*lam**2*s
    generator = (w/2)@density
    require(abs(generator) < 1.e-10 and abs(d[0]) < 1.e-9 and min(d[1:]) > 0.,
            "zero integrated generator and constant removed")
    load = modes@((w/2)*density)
    moment = modes@(wt*t*t)
    return Spectrum(d[1:], load, moment, (w/2)@(density*t*t), ZETA*at.inertia(ZETA*r))


def stationary(spec, mass):
    """Energy minimum in the angular momenta for a fixed saved wave state."""
    a = 8*mass/spec.inertia_clock
    counter = -spec.load*a/(spec.lam+a)
    flow = np.sum(counter**2)/(2*mass)
    shift = 4/spec.inertia_clock*np.sum((spec.load+counter)**2/spec.lam)
    unscreened = 4/spec.inertia_clock*np.sum(spec.load**2/spec.lam)
    removed = -(spec.moment@counter)
    freq2 = (spec.lam+3)*(1+a/spec.lam)/ZETA**2
    return dict(counter=counter, cost=flow+shift, flow=flow, shift=shift, old_cost=unscreened,
                opposing_moment=removed, fraction=removed/spec.angular,
                least_frequency=np.sqrt(min(freq2)), frequency=np.sqrt(freq2))


def evolution(spec, mass, times):
    """Horizontal only, from zero material momentum and zero deformation."""
    comparison = stationary(spec, mass)
    freq = comparison["frequency"]
    counter = comparison["counter"]
    phase = np.outer(times, freq)
    current = counter*(1-np.cos(phase))
    theta = -freq*counter*np.sin(phase)*ZETA**2/(mass*(spec.lam+3))
    shift = 4/spec.inertia_clock*(((current+spec.load)**2)@(1/spec.lam))
    flow = (current**2).sum(axis=1)/(2*mass)
    gradient = mass/(2*ZETA**2)*((theta**2)@(spec.lam+3))
    return current, theta, np.stack([shift, flow, gradient], axis=-1)


def _rounded(value):
    return float("%.10g" % value)


def audit(axial, parent, coupled):
    """Cost and free motion of a spacetime-side angular test in a frozen background."""
    r = parent["results"]["radial"]["radius"]
    joint = axial["results"]["joint"]
    required = joint["fraction_of_original_mismatch"]
    budget = max(joint["disturbance_budgets"])
    require(float(coupled["results"]["local"]["v0"]) > 0., "saved contact")
    spec = spectrum(parent, 48, 240)
    low = spectrum(parent, 32, 192)
    prior = axial["results"]["geometry"]["shift"]
    require(abs(spec.angular-prior["test_moment_gradient_variance_and_bound"][0]) < 1.e-9,
            "same signed-depth moment")
    values = {}
    for name, mass in coefficients(r).items():
        solution = stationary(spec, mass)
        if name == "bare":
            require(abs(solution["old_cost"]-prior["shift_at_saved_state"]) < 2.e-11,
                    "saved shift energy")
            require(solution["cost"] < budget and solution["fraction"] > required,
                    "bare tangent energy comparison")
        if name == "action_rescaled":
            require(solution["cost"] > budget and solution["fraction"] < required,
                    "sensitivity to normalization")
        compare = stationary(low, mass)
        require(abs(solution["fraction"]-compare["fraction"]) < 1.e-9 and
                abs(solution["cost"]-compare["cost"]) < 2.e-11, "even basis comparison")
        item = {k: _rounded(solution[k]) for k in
                ("old_cost", "cost", "flow", "shift", "opposing_moment", "fraction", "least_frequency")}
        item["mass_prefactor"] = _rounded(mass)
        item["below_larger_budget"] = bool(solution["cost"] < budget)
        item["exceeds_moment_floor"] = bool(solution["fraction"] > required)
        values[name] = item

    times = np.linspace(0, 2*np.pi*ZETA, 1025)
    current, _, energy = evolution(spec, m0(r), times)
    fractions = -current@spec.moment/spec.angular
    require(np.ptp(energy.sum(axis=1)) < 2.e-16 and fractions[0] == 0. and
            min(fractions) < 0. and max(fractions) > 1.,
            "free perturbation conservation")
    return dict(
        status="conditional angular tangent on the spacetime side with frozen projected wave profiles",
        energy_unit="rH", clock="proper time divided by r", numerical_basis_counts=[48, 32],
        assumptions=["axial generator one half in the invariant coframe",
                     "no extra FR current, the projected generator has zero total",
                     "fixed wave positions, velocities, metric and join width",
                     "horizontal tangent and fixed connection for the free perturbations"],
        moment_required=required, alternatives=values,
        rigid_current_from_FR=0, independent_momentum_of_pure_energy=False,
        free_horizontal=dict(minimum_sampled_fraction=_rounded(min(fractions)),
                             maximum_sampled_fraction=_rounded(max(fractions)),
                             energy_rH=_rounded(energy[0].sum()), samples=len(times),
                             full_vertical_equation_enforced=False),
        regular_shift_demonstrated=False, physical_normalization_selected=False,
        physical_prediction=False, recovery_established=False,
        empirical_reference=None, relative_error=None)
