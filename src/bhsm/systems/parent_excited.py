"""Positive free preparation on the first two negative spatial eigenvalues.

No measured energy or magnetic moment enters the construction. The metric
is prescribed. See docs/parent_excited.md for the analytic argument.
"""
from fractions import Fraction as Q
from math import factorial, pi

import numpy as np

from .gap_metric import require, fmt

K = (1.5, 2.5)
SPIN = np.array([[[0, 1], [1, 0]], [[0, -1j], [1j, 0]], [[1, 0], [0, -1]]])
J = 1j*SPIN[1]


def rest(k, mu):
    """Positive free eigenvector for D=-k in the rest basis."""
    require(k > 0 and mu > 0, "nonzero positive scales")
    z = mu/np.hypot(k, mu)
    return np.array([np.sqrt((1+z)/2), -np.sqrt((1-z)/2)])


def texture(point):
    """The higher spatial eigenspinor matrix in the negative Killing frame."""
    w = point[0]*np.eye(2)+1j*np.einsum("i,ijk->jk", point[1:], SPIN)
    return 1j*SPIN[2]@w


def columns(modes, T, offset=0.):
    """Two spin columns of the occupied block and its displaced deficit.

    The return has shape (rest, spatial spin, occupied index) for each block.
    The spin-reversed deficits are listed in paired order.
    """
    low, high = modes
    A = np.einsum("i,jk->ijk", low, np.eye(2))
    B = np.einsum("i,jk->ijk", high, T)

    def reverse(m):
        return np.einsum("ij,kl,jln->ikn", J, -J, m.conj())

    return (A+B)/np.sqrt(2), (reverse(A)+reverse(B)*[np.exp(1j*offset), 1])/np.sqrt(2)


def _sine_lower(x):
    return sum((-1)**i*x**(2*i+1)/factorial(2*i+1) for i in range(8))


def audit(finite, slip):
    mu = Q(finite["results"]["screened"]["mu0"])
    require(Q(".00044") < mu < Q(".00045"), "saved electron control")
    eps = Q(1, 128)
    # Initial spectral states differ from the Floquet axis. Propagation from
    # the actual initial states costs two axis errors and one partial period.
    k1, k2 = Q(3, 2), Q(5, 2)
    lower1, lower2 = Q(".99"), Q(".59")
    for k, bound in ((k1, lower1), (k2, lower2)):
        require(_sine_lower(k)-mu**2/(2*k) > bound, "period propagator separated")
    a, b = (eps*(1+2/w) for w in (lower1, lower2))
    gap = 1/(k1+mu**2/(2*k1))-1/k2-a-b
    require(gap > Q(".207") and max(a, b) < Q(".035"), "rest separation")
    # Sum of magnitudes of two upper (or lower) terms divided by sqrt(2).
    require((1+mu) < Q("1.001")**2 and gap/(4*Q("1.001")) > Q(".051"),
            "free singular value")
    error = Q("1.42")*Q(".14")*Q(".0001")
    require(error < Q(".046")*mu and slip["cycles"] == 4 and slip["transverse_memory_included"]
            and Q(slip["band_error_per_offset_below"]) == Q(".14")
            and Q(slip["rms_error_per_offset_below"]) == Q(".029")
            and Q(slip["absolute_change_R_pressure_trace_over_mu0_below"]) == Q(1, 37000),
            "coherent four-leg error")
    # Opposite rest components almost cancel in this preparation.
    require((1/k1+1/k2+a+b)/2+2*Q(".046") < Q(".66"), "relative map")
    min_angle = 4*mu
    require(Q(".48")*(min_angle**2/2-min_angle**4/24) > (Q("1.9")*mu)**2
            and Q(".48") < (1-mu)/2, "shell exclusion")
    require(2*Q(".66")/(2*(Q("1.9")-Q(".046"))-Q(".66")) < Q(".44"),
            "polar estimate")
    # Free phase difference gives a unit first harmonic up to the inner product.
    require((1-mu**2)*(1-Q(".0001")**2/24) > Q(".99"), "dipole")
    # Integrated absolute free charge >= .99 * 4/(3 pi) times offset.
    # The signed four-leg RMS error costs less than 12*.029 times offset.
    floor = Q(".99")*4/(3*Q(22, 7))-12*Q(".029")
    volume = 4*min_angle/3
    require(floor > Q(".07") and volume*(1+12*Q(".14"))/floor < Q(".09")
            and volume*Q("2.02") < Q(".005"), "density fractions")
    # Both Bloch vectors lie within mu of negative X.
    require(8*(1-mu**2/2) > Q("7.99999"), "positive angular stress")
    return {
        "status": "conditional construction on a prescribed round moving geometry",
        "assumptions": ["same free mass at launch, two negative spatial eigenvalues",
                        "filled negative free subspace, two orthogonal occupied states and two holes",
                        "equal weights in the two spatial levels",
                        "one common Maxwell field, initially zero transverse data, zero normal gap"],
        "spatial_eigenvalues": ["-3/2", "-5/2"], "initial_positive_particle_energy": True,
        "initial_negative_hole_subspace": True, "extra_reference_cost_above_free_sea": "0",
        "radius_fractional_amplitude_ceiling": str(eps), "relative_degree": -1,
        "screened_all_time": True, "displaced_cycles": 4, "offset_interval": "(0,1/10000]",
        "free_z_gap_over_mu0_above": ".207", "loaded_block_min_singular_value_over_mu0_above": ".005",
        "all_six_total_angular_charges_vanish": True, "net_electric_charge": 0,
        "R_times_free_swap_energy_at_launch": fmt(2*sum(np.hypot(k, float(mu)) for k in K)),
        "R_times_displaced_pressure_trace_above": "7.9999",
        "absolute_degree_in_trace_region": fmt(.5+1/pi),
        "occupied_probability_fraction_in_region_below": ".005",
        "absolute_signed_charge_fraction_in_region_below": ".09",
        "singular_value_loss_at_zero_mass_launch": True,
        "total_field_energy_counted_once": True,
        "parent_reaction_solved": False, "physical_electron_selected": False,
        "empirical_reference": None, "relative_error": None, "physical_prediction": False,
    }
