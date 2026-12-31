"""Causal bounds and a steady spacetime-stream comparison, in energy rH.

The axial generator is carried by the spacetime differential. An extra
stream term is available only if it is absent from the projected ledger.
"""
import numpy as np
from scipy.special import roots_legendre

from . import axial_tensor as tensor
from .gap_metric import require
from .return_radial import ZETA

KAPPA_MAX = 4/np.sqrt(3.)


def tip_coefficient(parent):
    """Coefficient of s^6 in the frozen transverse wave generator."""
    k, coeff, omega, _ = tensor.contact_profiles(parent)
    slope = k@coeff
    return 8*omega*(slope@slope)/(3*np.pi)


def profile(s, coefficient):
    """Regular polynomial correction at s=cos(x), per dx/2 on the doubled cap."""
    return -coefficient*s**6*(1-8*s**2/7)


def energy_floors(moment):
    """Absolute positive energies for four progressively restricted stream classes."""
    t = 1/np.sqrt(5.)
    return np.array([8., 16., 10*np.sqrt(3/t), 16*np.sqrt(3)])*abs(moment)/ZETA


def geodesic_moments(a, orientation, energy):
    """Complete-route averages. n_z is the unit direction cosine on the Hopf orbit."""
    a, n, e = np.broadcast_arrays(a, orientation, energy)
    require(np.all((a >= 0) & (a <= 1) & (abs(n) <= 1) & (e >= 0)), "causal path data")
    generator = ZETA*a*n*e/2
    gap = a*(3*n*n-1)*e/2
    return np.array([e.sum(), generator.sum(), (generator*(1-a*a)/2).sum(),
                     gap.sum(), (e*(1-a)).sum()])


def witnesses():
    """Attain three stationary bounds, normalized to unit total energy."""
    t = 1/np.sqrt(5.)
    cases = (([1., .5], [1., -1.], [1/3, 2/3]),
             ([1., t], [np.sqrt(t/3), -1/np.sqrt(3*t)], [.5, .5]),
             ([1., .5], [1/np.sqrt(3.), -1/np.sqrt(3.)], [1/3, 2/3]))
    return np.array([geodesic_moments(*case) for case in cases])


def mean_direction(a, amplitude):
    """Difference of sign populations divided by sqrt(3)."""
    require(abs(amplitude) <= KAPPA_MAX, "stream probabilities")
    return amplitude*a**2*(a**2-.75)


def routing(coefficient):
    """Minimum pre-existing energy and sorting in the polynomial cone family."""
    product = 5*np.pi*coefficient/(6*ZETA)
    energy = product/KAPPA_MAX
    cut = np.sqrt(.75)
    switched = 1.5*np.sqrt(3)*KAPPA_MAX*(3*cut**5/35-1/140)
    signed = 81*ZETA*product/4096
    return energy, switched, signed


def combined_energy(parent, coefficient, order):
    """Re-evaluate only the corrected angular constraint on the archived fields."""
    k, coeff, omega, generator = tensor.contact_profiles(parent)
    r = parent["results"]["radial"]["radius"]
    nodes, weights = roots_legendre(order)
    u, du = (nodes+1)/2, weights/2
    rho, dr = np.pi*u/2, np.pi*du/2
    s, identity = tensor.polar(rho)
    points = rho[:, None]*u
    y, w = tensor.polar(points)
    waves = np.sin(points[:, :, None]*k)@coeff
    old = omega*y*w*(waves**2).sum(axis=2)-generator*15/(2*np.pi)*w**2*y**2
    # Exact primitive of the additional generator. It vanishes at both ends.
    residual = rho*(old@du)-coefficient*s**7*np.cos(rho)/7
    scale = ZETA*tensor.inertia(r*ZETA)
    return (4/scale)*dr@(residual**2/(identity*s**5))


def audit(axial, parent, coupled):
    require(float(coupled["results"]["local"]["v0"]) > 0., "saved scalar scale")
    data = axial["results"]["geometry"]
    budget = max(data["budget_rH"])
    m, a, v, floor = data["shift"]["test_moment_gradient_variance_and_bound"]
    missing = m-np.sqrt((4*a+2*v)*budget)
    require(abs(missing-axial["results"]["joint"]["opposing_moment_at_fixed_positions"])
            < 1.e-10 and floor > budget, "fixed launch mismatch")
    limits = energy_floors(missing)
    checks = witnesses()
    require(np.max(abs(checks[:, 1])) < 1.e-14 and
            np.max(abs(checks[:, 2]*limits[1:]+missing)) < 1.e-14 and
            np.max(abs(checks[1:, 3])) < 1.e-14, "route bounds")
    coefficient = tip_coefficient(parent)
    moment = -np.pi*coefficient/256
    energy, switched, paired = routing(coefficient)
    cost = combined_energy(parent, coefficient, 128)
    require(abs(cost-combined_energy(parent, coefficient, 96)) < 1.e-12,
            "corrected constraint quadrature")
    require(missing < -moment < m and cost < min(data["budget_rH"]) and
            (m+moment)**2/(4*a+2*v) <= cost, "feasible frozen support")
    require(missing > ZETA*budget/8 and 2*m/(4*a+2*v)*ZETA/8 < 1.,
            "new-stream cost dominates savings")

    def num(x):
        return round(float(x), 12)

    return dict(
        scope="positive transport and steady null routes in a fixed round differential",
        assumptions=["generator per unit energy uses half the Hopf length",
                     "an additional source is absent from the projected angular ledger",
                     "curve sign populations are prepared on the spacetime side",
                     "no new background energy is taken from the disturbance"],
        unit="rH", required_moment=num(missing), impulse_capacity=num(ZETA*budget/8),
        absolute_energy_floors=dict(zip(
            ["causal", "steady_routes", "nonpositive_mean_axial_gap", "zero_local_axial_gap"],
            map(num, limits))),
        redirected=dict(tip_coefficient=num(coefficient), minimum_background=num(energy),
                        generator_moment=num(moment), mismatch_fraction=num(-moment/m),
                        residual_moment=num(m+moment), shift_cost=num(cost),
                        shift_fraction_of_larger_impulse=num(cost/budget),
                        minimum_sign_swap_fraction_at_minimum_energy=num(switched),
                        opposite_band_generators=[num(-paired), num(paired)],
                        fixed_background_stress_change=0., leading_shift_log_cancelled=True,
                        odd_shear_source=False, sign_selection_derived=False),
        restoration_established=False, physical_prediction=False, empirical_reference=None,
        relative_error=None)
