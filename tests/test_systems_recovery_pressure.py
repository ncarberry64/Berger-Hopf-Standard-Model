"""Independent material derivatives of the pushed, normalized half-density."""
from math import pi

import numpy as np
import pytest
from scipy.special import roots_legendre

from bhsm.systems.recovery_pressure import moments, separate


def quadrature(n=144):
    z, w = roots_legendre(n)
    x, weights = (z+1)*pi/4, w*pi/4
    c, s = np.cos(x), np.sin(x)
    F = (2*x+np.sin(2*x))/pi
    tau = 4*c*c/pi
    L = 1-F*F
    G = np.sqrt(15/(2*pi))*c*L
    dG = np.sqrt(15/(2*pi))*(-s*L-2*c*F*tau)
    return x, weights, c, s, F, tau, G, dG


def test_normal_variation_and_nonlocal_moments():
    x, w, c, s, F, tau, G, dG = quadrature()
    # Equivalent first variation at the outer endpoint under normalization.
    # Multiplying the bulk label by (1-h) gives delta F=-F, delta tau=-tau.
    # Variation of G under this operation has zero endpoint traces.
    dF = 2*np.sqrt(15/(2*pi))*c*F**2-G/2
    dFx = 2*np.sqrt(15/(2*pi))*(-s*F**2+2*c*F*tau)-dG/2
    A, B, J, D = moments(pi*pi)
    assert abs(w@(G*dF)) < 1.e-13
    assert 2*w@(dG*dFx) == pytest.approx(J, abs=2.e-12)
    zeta = w@(G*G/c)
    assert 2*w@(G*dF/c)/zeta == pytest.approx(A, abs=2.e-13)

    def pushed(h):
        jac = np.exp(-h)*c*c+np.exp(h)*s*s
        derivative = 2*np.sinh(h)*s*c
        radius = np.sqrt(c*c+np.exp(2*h)*s*s)
        return np.array([w@(G*G*radius/c)/zeta, w@(jac*dG+derivative*G)**2-.25])
    h = 1.e-5
    np.testing.assert_allclose((pushed(h)-pushed(-h))/(2*h), [B, D], atol=2.e-9, rtol=0)


def test_no_both_conditions_for_one_coefficient():
    A, B, J, D = moments(pi*pi)
    assert separate()
    assert abs(A*D-B*J) > .05
    for pressure in (.01, 1, 8.002258267):
        assert pressure*(B-A*D/J) > .0079*pressure
        assert pressure*(A-B*J/D) < -.0149*pressure
