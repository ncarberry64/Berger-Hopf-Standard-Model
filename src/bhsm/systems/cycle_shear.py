"""Zero loss of the two reflected tensor shears in the continuous-age model."""
from fractions import Fraction as Q
from math import sqrt

import numpy as np

from .gap_metric import require
from .organize_flow import environment, number
from .preparation_waves import Waves


RESONANCES = (2, 4)
CROSS = sqrt(14)/105


def stiffness(n):
    """Exact diagonal entries on allowed strains, before the exceptional cross term."""
    require(isinstance(n, int) and n >= 0, "nonnegative integer harmonic")
    if n == 0:
        return Q(8), Q(48)
    first = Q(44, 5) - n*n
    if n in RESONANCES:
        return first, None
    return first, Q(244, 5) - n*n - Q(32, 21*(4-n*n)) - Q(64, 21*(16-n*n))


def transfer(n):
    """Map the allowed scaled strain coefficients to minus sqrt(gamma) times P."""
    d0, d2 = stiffness(n)
    if d2 is None:
        return np.array([[float(d0)], [-CROSS]])
    return np.diag([float(d0), float(d2)])


def _age_symbol(waves, n):
    """Solve the zero-trace transport with the original cut Gram, no time evolution."""
    mask = waves.split > 0
    face = waves.q[mask][:, mask]
    width = 1 if n in RESONANCES else 2
    # Each shear vertex is an age polynomial in exp(2i age) through degree two.
    ages = 2*np.pi*np.arange(9)/9
    samples = np.array([(waves.rotation(a) @ waves.k)[mask][:, [1, 3]] for a in ages])
    modes = {m: (np.exp(-1j*m*ages) @ samples.reshape(9, -1)).reshape(6, 2)/9
             for m in (-4, -2, 0, 2, 4)}
    result = np.diag(waves.freq2[[1, 3]] - n*n)[:, :width].astype(complex)
    # At zero frequency h=-K.a. Otherwise enforce ell(0)=0 by a free age wave.
    trace = np.zeros((6, width), complex)
    for m, symbol in modes.items():
        p = symbol[:, :width]
        if n and n+m == 0:
            require(np.linalg.norm(p) < 1.e-12, "resonant forcing removed")
            continue
        h = -p if n == 0 else -m*p/(n+m)
        trace += h + p
        result += symbol.conj().T @ face @ h
    if -n in modes:
        result -= modes[-n].conj().T @ face @ trace
    return result


def audit(electron):
    """Compare exact transfer with the existing isotropic vertices at every low mode."""
    waves = Waves(environment(electron, 5, 5, 7))
    mask = waves.split > 0
    face = waves.q[mask][:, mask]
    margin = np.linalg.eigvalsh(face)[0]
    require(margin > 0 and abs(waves.scale) > 0, "independent shear columns")
    errors = [np.max(abs(_age_symbol(waves, n) - transfer(n))) for n in range(10)]
    require(max(errors) < 1.e-10, "shear pressure transfer")
    nearest = min((abs(d), n, j) for n in range(9)
                  for j, d in zip((0, 2), stiffness(n)) if d is not None)
    require(nearest == (Q(767, 10395), 7, 2), "nonzero integer stiffness")
    return dict(
        status="conditional necessary and sufficient pressure test for the isolated shear response",
        assumptions=["Continuous age, fixed 2 pi flight, partial reflection on one meridian",
                     "Only degree zero and two shears with isotropic optical weights",
                     "Raw stress of a given source, bounded smooth motion, zero loss"],
        period_in_flights=1, face_min_eigenvalue=number(margin),
        excluded_degree_two_strain_harmonics=list(RESONANCES),
        required_degree_two_per_degree_zero_pressure={
            str(n): number(-CROSS/float(stiffness(n)[0])) for n in RESONANCES},
        weakest_diagonal=dict(degree=2, harmonic=7, stiffness=str(stiffness(7)[1])),
        checked_harmonics=list(range(10)), symbol_error_below=1.e-10,
        pressure_scale=number(waves.scale), free_shear_cycle=False,
        charged_source_established=False, physical_prediction=False,
        empirical_reference=None, relative_error=None,
    )
