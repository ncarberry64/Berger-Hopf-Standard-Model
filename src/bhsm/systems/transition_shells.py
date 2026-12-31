"""Energy-resolved contact transitions from the lowest charged S3 spinor.

All energies are in units of the heavy mass. See docs/transition_shells.md.
No smearing parameter is used as an intrinsic linewidth.
"""
from fractions import Fraction as Q
from math import isclose, isfinite, pi, sqrt

import numpy as np

from .gap_metric import require


def double_spin(level, sign):
    require(type(level) is int and level >= 0 and sign in (-1, 1), "spinor label")
    return level+(1-sign)//2


def singlet(i, s, j, t, degree):
    """Character coefficient of the pair determinant kernel at twice-spin degree."""
    a, b = double_spin(i, s), double_spin(j, t)
    if degree < abs(a-b) or degree > a+b or (a+b-degree) % 2:
        return 0
    numerator = (2*(a+1+s)*(b+1+t)
                 - s*t*(degree*(degree+2)-a*(a+2)-b*(b+2)))
    require(numerator >= 0 and numerator % 4 == 0, "invalid multiplicity")
    return numerator//4


def individual(parent, daughter, b, n, a):
    """Sum over final spinors with fixed n, a and daughter b, before chiral weights."""
    top = double_spin(0, parent)+double_spin(a, 1)
    return 2*sum(singlet(0, parent, a, 1, degree)*singlet(n, -1, b, daughter, degree)
                 for degree in range(top+1))


def multiplicity(parent, daughter, b, total):
    """Closed spin sum for all neutrino splits n+a=total."""
    h, d = double_spin(0, parent), double_spin(0, daughter)
    require(type(b) is int and b >= 0 and type(total) is int and total >= 0, "level")
    margin = total+1+h-b-d
    if margin < 0 or margin % 2:
        return 0
    x, y = 2*b+3, total+3
    numerator = ((x*x-1)*(2*y-daughter*x-parent)*(6*y+daughter*x+9*parent))
    require(numerator >= 0 and numerator % 192 == 0, "nonintegral shell")
    return numerator//192


def smoothed(r, size, parent, eta, center=None):
    """Return 2 pi times the resolved spectral strength divided by (C M²)².

    Sum only energy cells intersecting the compact triangular window. No
    kinematically accessible shell inside that window is discarded.
    """
    require(0 < r < 1 and size > 0 and parent in (-1, 1)
            and eta > 0 and all(map(isfinite, (r, size, eta))), "smoothed inputs")
    energy = sqrt(1+2.25/size**2)
    if center is None:
        center = energy
    require(center >= 0 and isfinite(center), "energy")
    left = (1-parent*1.5/(size*energy))/2
    h = (1-parent)//2
    width = int(np.ceil(2*size*eta))+2
    steps = np.arange(width)
    result = 0.
    # k <= E_l, so b larger than this can never contribute.
    for start in range(0, int(size*(center+eta))+1, 128):
        b = np.arange(start, start+128)[:, None]
        x = b+1.5
        light = np.sqrt(r+(x/size)**2)
        first = np.floor(size*(center-light-eta)-3).astype(np.int64)
        total = first + steps
        y = total+3.
        window = np.maximum(0., 1-abs(light+y/size-center)/eta)/eta
        for s in (1, -1):
            margin = total+1+h-b-(1-s)//2
            allowed = (total >= 0) & (margin >= 0) & (margin % 2 == 0)
            count = (x*x-.25)*(y-s*x-parent/2)*(3*y+s*x+4.5*parent)/12
            chiral = (1-s*x/(size*light))/2
            result += float(np.sum(np.where(allowed, count*chiral*window, 0.)))
    return left*result/(2*pi**3*size**6)


def audit(weak):
    data = weak["results"]
    low = [multiplicity(h, s, 0, 0) for h in (1, -1) for s in (1, -1)]
    require(low == data["levels"]["spin_sums_signs_in_order_pp_pm_mp_mm"],
            "lowest finite state")
    rows = {}
    for key, channel in data["rates"]["channels"].items():
        r = float(Q(channel["r"]))
        pair2 = float(Q(channel["C_times_M_squared"]))**2
        target = float(channel["partial_width_over_M"])
        require(isclose(target, pair2*float(channel["phase"])/(1536*pi**3), rel_tol=1e-11),
                "archived continuum normalization")
        samples = {}
        for size in (64, 256, 1024, 4096):
            eta = 1/sqrt(size)
            ratio = [smoothed(r, size, h, eta)*pair2/target for h in (1, -1)]
            samples[str(size)] = [format(v, ".9f") for v in ratio]
        require(max(abs(v-1) for v in ratio) < .002, "finite resolution check")
        rows[key] = {"finite_over_saved_continuum": samples,
                     "saved_width_over_M": channel["partial_width_over_M"]}
    return {
        "scope": "conditional intrinsic S3 spinor contact spectral density, first weak order squared",
        "assumptions": ["lowest incident charged state", "all unblocked three-body levels",
                        "frozen round sphere, two distinct massless neutral species",
                        "same local current for every level, no radiative or medium correction"],
        "axes": "MR then parent spatial signs + and -",
        "window": "unit area triangle, half width 1/sqrt(MR) in units of M, centered on E_h/M",
        "lowest_spin_sums": low, "channels": rows,
        "continuum_over_saved_contact_width": "1",
        "recomputes_flat_phase_space": False, "physical_prediction": False,
        "empirical_reference": None, "relative_error": None,
    }
