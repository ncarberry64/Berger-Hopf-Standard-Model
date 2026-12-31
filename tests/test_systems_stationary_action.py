"""Independent checks of stationary elimination. No trajectory or accelerator needed."""
from math import comb

import numpy as np
import pytest

from bhsm.systems.stationary_action import StationaryPair, audit


def directional(coeff, x):
    n = len(coeff)-1
    return sum(comb(n, i)*v*x[0]**(n-i)*x[1]**i for i, v in enumerate(coeff))


@pytest.mark.parametrize("basis", [np.eye(2), np.array([[2., -.5], [1., 1.]])])
def test_stationary_pair_matches_direct_polynomial_elimination(basis):
    # z = basis*m - A*x. The stationary z is -B^{-1}D[x,x]/2.
    # The eliminated action contributes -D[x,x]^T B^{-1} D[x,x]/8.
    A = np.array([[1., 2.], [-2., .5]])
    B = np.diag([2., -4.])
    D = np.array([[[2., 1.], [1., 4.]], [[1., 3.], [3., -2.]]])
    K = np.array([[1., 3.], [3., 2.]])
    r, s = np.array([1., -2.]), np.array([3., 1.])
    Z = np.column_stack((-A, basis))
    h = Z.T @ B @ Z
    h[:2, :2] += K
    pair = StationaryPair.build([4., -9., 0., 0.], h, np.eye(2))

    def third(a, b):
        # The first two arguments are tangent, so Z*a and Z*b vanish.
        return np.r_[r*(r @ a[:2])*(r @ b[:2]), 0., 0.] + Z.T @ (a[:2] @ D @ b[:2])

    def fourth(*vectors):
        return np.prod([s @ x[:2] for x in vectors])

    cubic, direct, correction = pair.vertices(third, fourth)
    np.testing.assert_allclose(pair.second, K)
    np.testing.assert_allclose(Z @ pair.lift, 0., atol=1.e-13)
    for t in (-3., -1., 0., 1., 2.):
        x = np.array([1., t])
        charge = x @ D @ x
        assert directional(cubic, x) == pytest.approx((r @ x)**3)
        assert directional(direct, x) == pytest.approx((s @ x)**4, abs=1.e-9)
        value = (s @ x)**4-3*(charge[0]**2/2-charge[1]**2/4)
        assert directional(direct+correction, x) == pytest.approx(value, abs=1.e-9)


def test_excluding_stationary_response_can_reverse_the_quartic_sign():
    pair = StationaryPair.build(np.zeros(3), np.diag([2., 3., -1.]), np.eye(2))
    _, direct, correction = pair.vertices(lambda a, b: np.array([0., 0., a[1]*b[1]]),
                                         lambda *dirs: -np.prod([x[1] for x in dirs]))
    np.testing.assert_allclose(direct+correction, [0., 0., 0., 0., 2.])
    assert direct[-1] == -1.


def test_stationarity_and_domain_guards():
    with pytest.raises(ValueError, match="not stationary"):
        StationaryPair.build(np.ones(3), np.eye(3), np.eye(2))
    with pytest.raises(ValueError, match="singular"):
        StationaryPair.build(np.zeros(3), np.diag([1., 1., 0.]), np.eye(2))
    with pytest.raises(ValueError, match="nonfinite"):
        StationaryPair.build(np.zeros(3), np.eye(3), np.full((2, 2), np.inf))
    with pytest.raises(ValueError, match="nonsymmetric Hessian"):
        StationaryPair.build(np.zeros(3), np.tril(np.ones((3, 3))), np.eye(2))
    pair = StationaryPair.build(np.zeros(3), np.eye(3), np.eye(2))
    with pytest.raises(ValueError, match="nonsymmetric cubic"):
        pair.vertices(lambda a, b: np.array([a[0]*b[1], 0., 0.]), lambda *args: 0.)


def test_refuse_replaced_states_before_loading(tmp_path, monkeypatch):
    from bhsm.systems import stationary_action

    monkeypatch.setattr(stationary_action, "ARCHIVE", "sample.npz")
    (tmp_path/"sample.npz").write_bytes(b"changed")
    with pytest.raises(ValueError, match="saved local states changed"):
        audit(tmp_path)
