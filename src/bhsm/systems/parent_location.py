"""Basis-independent location of the relative degree of the compensated doublet."""
from fractions import Fraction as Q
from math import pi

import numpy as np

from .gap_metric import require, fmt
from .parent_transport import upper


def polar(matrix):
    """Unitary part in a fixed local rest frame."""
    left, s, right = np.linalg.svd(matrix)
    require(s[-1] > 0, "rank loss")
    return left@right


def relative(top, bottom):
    """Return the U(2) relative map and a lift-independent equatorial test."""
    T = polar(bottom).conj().T@polar(top)
    return T, abs(np.trace(T))**2 <= 2


def shell_center(a, b):
    """Fold the cancelling spectral angle of the spatial lift into [0,pi]."""
    require(abs(a*b) > 0, "undefined phase")
    return abs(np.angle(-a*b))


def charge_floor(time):
    # L2 per-leg comparison in units of slip. See the Hermitian cancellation
    # in docs/parent_location.md. Two occupied and two subtracted legs.
    rms = upper(time, Q(3, 2)/1800, Q(18, 900), Q(18, 600))
    require(rms < Q(1, 100), "charge error too large")
    floor = Q(99, 100)*4/(3*Q(22, 7))-12*rms
    require(floor > Q(3, 10), "dipole error")
    return floor


def audit(finite, recoil):
    state, slip = finite["results"]["screened"], recoil["slip"]
    mu = Q(state["mu0"])
    step, e = Q(slip["offset_ceiling"]), Q(slip["leg_error_over_offset_below"])
    require(Q(".00044") < mu < Q(".00045") and state["relative_winding"] == -1
            and slip["cycles"] == 8 and e == Q(3, 50) and step == Q(1, 10000),
            "doublet inputs")
    # Frobenius bound for the two columns. The coefficient difference is
    # at least mu/25 for each block globally, including the comparison shell.
    error = Q(3, 2)*e*step
    require(error < mu/25, "degree homotopy fails")
    L = 4*mu
    gap = L**2/2-L**4/24
    # Outside the shell each unperturbed singular value squared
    # >= 2 |u v| (1-cos L), with |u v| >= .24 for both blocks.
    lower = Q(19, 10)*mu
    require(Q(48, 100)*gap > lower**2 and
            (1-mu**2)/4 > Q(24, 100), "shell singular values")
    # Relative eigenphases are within atan(ratio) of the common spin phase.
    ratio = (2*mu/L)/(1-mu**2/gap)
    change = 4*error/(2*lower-error)
    require(ratio+change < Q(3, 5), "relative unitary near scalar")
    require(2-Q(3, 5)**2 > Q(3, 2), "trace gap")
    volume = 4*L/3
    floor = charge_floor(slip["cycles"])
    require((Q(142, 100)+step*e)**2 < Q(202, 100)
            and Q(202, 100)*volume < Q(1, 200), "occupied probability")
    require((1+12*e)*volume/floor < Q(14, 1000), "absolute charge fraction")
    return {
        "status": "conditional on the compensated doublet and fixed rest decomposition",
        "cycles": slip["cycles"], "normal_gap": 0, "rank_two_degree": -1,
        "equatorial_preimage_signed_degree": "-(1/2+1/pi)",
        "absolute_integrated_degree_in_preimage": fmt(.5+1/pi),
        "angular_distance_from_shell_center_below": "4 mu0",
        "normalized_volume_upper": fmt(float(volume)),
        "occupied_probability_fraction_below": "1/200",
        "absolute_signed_charge_fraction_below": "14/1000",
        "integrated_absolute_signed_density_over_offset_above": "3/10",
        "positive_offset_required_for_charge_fraction": True,
        "invariant_under_constant_occupied_basis_change": True,
        "single_particle_identified": False, "physical_prediction": False,
        "empirical_reference": None, "relative_error": None,
    }
