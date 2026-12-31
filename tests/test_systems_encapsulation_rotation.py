"""Rotation invariance and the response of a weak surface to its own geometry."""
import numpy as np
from scipy.special import eval_gegenbauer, roots_legendre

from bhsm.systems import encapsulation_rotation as er


def test_scalar_elimination():
    for degree in range(2, 21):
        k = degree*(degree+2)
        m = -np.array([[6*(k-2), 2*k], [2*k, 6]])
        forcing = np.array([3, 1])
        actual = -forcing@np.linalg.solve(m, forcing)
        assert abs(actual-er.response_weight(degree)) < 1.e-12


def test_projected_derivatives_from_addition_theorem():
    # Differentiate the zonal addition theorem instead of using radial harmonics.
    alpha = 2*np.pi*np.arange(52)/52
    p, q = np.cos(alpha[:, None]), np.cos(alpha)
    t, h = (p+q)/2, (p-q)/2
    bend, turn = er.partial(7)
    for i in range(7):
        for ell, test, expected in [(3+2*i, p, bend[i]), (4+2*i, p*q, turn[i])]:
            mixed = 2*t*eval_gegenbauer(ell-1, 2, t)+8*h*h*eval_gegenbauer(ell-2, 3, t)
            value = np.mean(test*mixed)*(ell+1)*er.response_weight(ell)
            assert abs(value-expected) < 2.e-12


def test_green_derivatives_and_reduced_modes():
    x, w = roots_legendre(450)
    t = (1+x)*np.pi/2
    c, s = np.cos(t), np.sin(t)
    # Recover each kernel coefficient by integrating its first derivative.
    first, second = er.derivatives(t)
    for ell in range(1, 10):
        cross = w@(s**4*first*2*eval_gegenbauer(ell-1, 2, c))
        answer = 0. if ell == 1 else er.response_weight(ell)
        assert abs(cross/(ell*(ell+2)*(ell+1))-answer) < 1.e-11
    ix = slice(60, 385)
    delta = 1.e-6
    left, right = (er.derivatives(t[ix]+d)[0] for d in (-delta, delta))
    np.testing.assert_allclose((left-right)/(2*delta*s[ix]), second[ix], rtol=2.e-6, atol=5.e-6)


def test_joint_limit():
    row = er.audit()
    assert .35564 < row["static_bend_coefficient"] < .35566
    assert row["quadrature_change"] < 1.e-9
    assert abs(row["static_bend_coefficient"]-row["extrapolation"]) < 1.e-5
    terms = row["common_smoothing"]
    assert terms[-1]["bend"] > 200 and terms[-1]["rotation"] > 200
    assert abs(terms[-1]["difference"]-.35565) < .002
