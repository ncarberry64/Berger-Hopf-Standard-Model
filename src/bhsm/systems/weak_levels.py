"""Thresholds and nonzero matrix elements on a frozen round intrinsic surface."""
from fractions import Fraction as Q
from itertools import product
from math import pi, sqrt

import numpy as np

from .gap_metric import require
from .weak_rates import inputs, pairs, show


def threshold2(r):
    """First equality of one positive energy with three, in (M R)^2."""
    require(0 <= r < 1, "need a lighter daughter")
    return 18*(1+r)/(1-r)**2


def energies(r):
    """Return the exact pair E_heavy R, E_light R at the first equality."""
    x = threshold2(r)
    low = ((1-r)*x-9)/6
    high = low+3
    require(low >= Q(3, 2) and low**2 == r*x+Q(9, 4)
            and high**2 == x+Q(9, 4), "first crossing")
    return high, low


def contractions():
    """Spatial spin sums for a single incident spin, stripped of C/V and chiral weights.

    One frame of Killing spinors is constant and the other is g in SU(2).
    Products use at most three factors of g or its conjugate. Haar moments
    through degree three equal those of the eight signed quaternion axes.
    """
    eye = np.eye(2, dtype=complex)
    pauli = (np.array([[0, 1], [1, 0]]), np.array([[0, -1j], [1j, 0]]),
             np.diag([1, -1]))
    axes = (eye, *(1j*s for s in pauli))
    frames = [{1: eye, -1: sign*g} for g in axes for sign in (-1, 1)]

    def overlap(a, b, c, d):
        return (np.vdot(a, b)*np.vdot(c, d)
                - sum(np.vdot(a, s@b)*np.vdot(c, s@d) for s in pauli))

    result = {}
    for h, l in product((1, -1), repeat=2):
        vectors = []
        for i in range(2):
            vector = []
            for n, j, k in product(range(2), repeat=3):
                amp = sum(overlap(f[-1][:, n], f[h][:, i], f[l][:, j], f[1][:, k])
                          for f in frames)/len(frames)
                vector.append(amp)
            vectors.append(vector)
        gram = np.array(vectors) @ np.array(vectors).conj().T
        factor = {(1, -1): 8, (-1, 1): 2}.get((h, l), 0)
        require(np.array_equal(gram, factor*eye), "integrated Killing spin contraction")
        result[(h, l)] = factor
    return result


def channel(yh, yl, p, initial, factors):
    """Spin-summed squared transition Hamiltonian in units 1/R², at resonance."""
    r = (yl/yh)**2
    x = threshold2(r)
    high, low = energies(r)
    coupling = p*yh**2/(2*x)  # C / R²
    squares = {}
    for (h, l), factor in factors.items():
        left_h = (1-h*Q(3, 2)/high)/2
        left_l = (1-l*Q(3, 2)/low)/2
        # V = 2*pi² R³. Generate pi^4 R² times the squared matrix element.
        value = coupling**2*factor*left_h*left_l/4
        require((value > 0) == (h != l), "allowed chiral overlap at resonance")
        key = ("+" if h > 0 else "-")+("+" if l > 0 else "-")
        squares[key] = show(float(value)/pi**4)
    require(initial**2 < x, "saved initial control crosses the threshold")
    return {"first_MR_squared": str(x), "first_MR": show(sqrt(x)),
            "first_vR": show(sqrt(2*x/yh**2)),
            "first_vR_over_reference_vR": show(sqrt(x/initial**2)),
            "initial_MR": str(initial), "reference_below_threshold": True,
            "resonant_R_squared_times_spin_summed_matrix_element_squared": squares}


def audit(baseline, matching, state):
    y, p = inputs(baseline, matching)
    saved = state["results"]["shared_background"]
    require(saved["order"] == list(y)
            and "m_tau/p_i=1 at reference" in " ".join(saved["assumptions"])
            and not saved["physical_prediction"], "lowest-mode reference preparation")
    factors = contractions()
    return {
        "scope": "one frozen round surface, leading local current contact",
        "assumptions": ["free positive-energy levels before the contact",
                        "lowest initial spinor, no external energy or spectator",
                        "two distinct massless neutral species, no blocking"],
        "spin_sums_signs_in_order_pp_pm_mp_mm": list(factors.values()),
        "channels": {
            key: channel(big, small, p, Q(3, 2)*big/y["tau"], factors)
            for key, big, small in pairs(y)
        },
        "reference_is_initial_kinematic_control_only": True,
        "continuous_decay_rate_inferred": False, "physical_prediction": False,
        "empirical_reference": None, "relative_error": None,
    }
