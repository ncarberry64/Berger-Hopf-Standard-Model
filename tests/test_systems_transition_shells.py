"""Check the closed shell expression independently of its character reduction."""
from itertools import product
from math import pi, sqrt

import numpy as np
import pytest
from scipy.integrate import quad

from bhsm.systems import transition_shells as ts


def harmonic_pair(level, sign, angles):
    """Spin-resolved diagonal kernels via squared Clebsch-Gordan coefficients."""
    degree = level+(sign == -1)
    u = np.arange(degree+1)
    waves = np.exp(1j*angles[:, None]*(2*u-degree))
    coeff = [u+1, degree-u+1] if sign == 1 else [degree-u, u]
    return waves@np.array(coeff).T


def test_singlet_by_group_quadrature():
    theta = np.arange(1, 65)*pi/65
    haar = 2*np.sin(theta)**2/65
    modes = {(b, s): harmonic_pair(b, s, theta) for b, s in product(range(5), (1, -1))}
    def det(x, y):
        return x[:, 0]*y[:, 1]+x[:, 1]*y[:, 0]
    for h, s, l, n, a in product((1, -1), (1, -1), range(5), range(5), range(5)):
        incoming = det(modes[0, h], modes[a, 1])
        outgoing = det(modes[n, -1], modes[l, s])
        direct = 2*np.dot(haar, incoming*outgoing.conj())
        assert abs(ts.individual(h, s, l, n, a)-direct) < 1e-10


def test_neutral_multiplicity_and_parity():
    for h, s, b, t in product((1, -1), (1, -1), range(12), range(16)):
        direct = sum(ts.individual(h, s, b, n, t-n) for n in range(t+1))
        assert ts.multiplicity(h, s, b, t) == direct
    with pytest.raises(ValueError):
        ts.multiplicity(1, -1, 1, -1)


@pytest.mark.parametrize("h", [1, -1])
def test_window_sums_individual_states(h):
    r, size, eta = .03, 11, .3
    eh = sqrt(1+2.25/size**2)
    result = 0.
    for b, t in product(range(18), repeat=2):
        k = (b+1.5)/size
        el = sqrt(r+k*k)
        w = max(0., 1-abs(el+(t+3)/size-eh)/eta)/eta
        if w:
            for s in (-1, 1):
                spin = sum(ts.individual(h, s, b, n, t-n) for n in range(t+1))
                result += spin*w*(1-h*1.5/(eh*size))*(1-s*k/el)/4
    assert ts.smoothed(r, size, h, eta) == pytest.approx(result/(2*pi**3*size**6), rel=2e-13)
    assert ts.smoothed(r, 1.5, h, .3) == 0


@pytest.mark.parametrize("r,W", [(.0001, 1.), (.17, .9), (.16, 1.7), (.7, 1.5)])
def test_continuum_by_charged_momentum_integral(r, W):
    # Compare the two neutrino shell integral with the independently saved
    # pair-invariant integrand. Avoid evaluating the closed logarithmic formula.
    def charged(k):
        e = sqrt(k*k+r)
        w = W-e
        return k*k*(3*w*w-k*k+2*w*k*k/e)
    left = quad(charged, 0, (W*W-r)/(2*W), epsabs=1e-14, epsrel=2e-13)[0]
    x = r/W**2
    right = quad(lambda z: (1-z)**2*(z-x)**2/z, x, 1, epsabs=1e-14, epsrel=2e-13)[0]
    assert left == pytest.approx(.75*W**5*right, rel=1e-10)
    # Also test a center away from the parent energy in the spectral measure.
    assert ts.smoothed(r, 2048, 1, .018, center=W) == pytest.approx(
        left/(96*pi**3), rel=.006, abs=0)
