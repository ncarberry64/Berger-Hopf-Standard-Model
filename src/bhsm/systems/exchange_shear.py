"""Work per returned flight for the two reflected shear pressure harmonics."""
from fractions import Fraction as Q

import numpy as np

from .binding_contact import constants
from .cycle_shear import CROSS, RESONANCES, stiffness
from .gap_metric import require
from .organize_flow import array, number
from .recirc_loop import T


def schur_real(n):
    """Exact real part after eliminating degree zero from the shear equation."""
    require(n in RESONANCES, "shear resonance")
    norms = {0: Q(8, 35), 2: Q(4, 21), 4: Q(2, 21)}
    # Face products of degree-two age coefficient m with age coefficient -n.
    cross = {2: {-4: Q(32, 3003), 0: Q(232, 15015), 2: Q(82, 3003), 4: Q(6, 1001)},
             4: {-2: Q(32, 3003), 0: Q(74, 5005), 2: Q(6, 1001), 4: Q(20, 3003)}}
    regular = sum((m*norms[abs(m)] + 2*n*value)/(n+m) for m, value in cross[n].items())
    return Q(244, 5) - n*n - norms[n] - regular - Q(14, 105**2)/stiffness(n)[0]


def impedance(n, eps=.25):
    """Complex load on degree two after eliminating degree zero."""
    require(0 < eps < 1, "partial reflection")
    return complex(float(schur_real(n)), T*(1-eps)/eps*4/21)


def coefficients(electron, eps=.25):
    """Multiply squared positive Fourier mismatches by these per-flight costs."""
    gamma = constants(electron)[1]/3
    out = []
    for n in RESONANCES:
        z = impedance(n, eps)
        out.append(2*n*T*gamma*z.imag/abs(z)**2)
    return np.array(out)


def mismatch(n, pressure):
    """Pressure order is degree zero, degree two within the shear sector only."""
    p = np.asarray(pressure)
    require(n in RESONANCES and p.shape[-1:] == (2,), "two shear components")
    return p[..., 1] + (CROSS/float(stiffness(n)[0]))*p[..., 0]


def replay(weights, two, four):
    """Loss for independent periodic repetitions, scalar or stacked mismatches."""
    w = np.asarray(weights)
    require(w.shape == (2,) and np.isfinite(w).all() and np.all(w > 0), "shear coefficients")
    total = w[0]*np.abs(two)**2 + w[1]*np.abs(four)**2
    require(np.isfinite(total).all(), "finite pressure")
    return total


def summary(weights, rows):
    """Contrast one forcing window repeated indefinitely with actual transient loss."""
    two, four, observed = np.array([[r["shear_two"], r["shear_four"], r["shear"]]
                                    for r in rows]).T
    require(np.isfinite(observed).all() and min(observed) > 0
            and min(two) >= 0 and min(four) >= 0, "saved shear magnitudes and loss")
    price = replay(weights, two, four)
    ratio = price/observed
    return dict(first=rows[0]["turn"], last=rows[-1]["turn"], count=len(rows),
                actual=number(observed.sum()), sum_of_independent_replays=number(price.sum()),
                replay_two=number(weights[0]*(two@two)), replay_four=number(weights[1]*(four@four)),
                replay_over_actual=number(price.sum()/observed.sum()),
                per_flight_ratio_range=array([min(ratio), max(ratio)]),
                replay_larger=int(sum(price > observed)), replay_smaller=int(sum(price < observed)),
                last_actual=number(observed[-1]), last_replay=number(price[-1]))


def audit(electron, record):
    """No trajectory replay. Use only saved mismatches and integrated shear losses."""
    early, late = (record[k]["periods"] for k in ("early", "late"))
    rows = early + late
    require([r["turn"] for r in rows] == list(range(37, 289)) and early[-1]["turn"] == 144,
            "ordered return history")
    require(all(record[k]["restart"]["model"]["eps"] == .25 for k in ("early", "late")),
            "archived reflection")
    weights = coefficients(electron)
    return dict(
        status="conditional exact periodic shear work and sampled transient comparison",
        assumptions=["Two reflected shear vertices in the continuous-age optical model",
                     "Optical period 2 pi, quarter reflection and raw pressure coefficients",
                     "Complex positive Fourier coefficients normalized by the window length"],
        harmonics=list(RESONANCES), coefficient=array(weights),
        required_pressure_ratio=array([-CROSS/float(stiffness(n)[0]) for n in RESONANCES]),
        real_impedance=[str(schur_real(n)) for n in RESONANCES],
        imaginary_impedance=number(impedance(2).imag),
        early=summary(weights, early), late=summary(weights, late), all=summary(weights, rows),
        other_integer_harmonics_cost_zero_in_periodic_response=True,
        lower_bound_on_each_transient=False, physical_prediction=False,
        empirical_reference=None, relative_error=None,
    )
