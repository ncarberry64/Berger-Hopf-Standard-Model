"""Independent spatial integration of the first perturbation and checks on the box."""
from fractions import Fraction as Q
from itertools import combinations, product
from pathlib import Path
import json

import numpy as np
import pytest
from scipy.integrate import solve_ivp

from bhsm.systems import cycle_rank as rank
from bhsm.systems.parent_excited import SPIN

BASE = Path(__file__).resolve().parents[1]/"artifacts/systems"
I = np.eye(2)
BASIS = np.array([I, *(1j*q for q in SPIN)])


def spatial_operators():
    """Independent restriction to the exact polynomial space of the first iterate."""
    points = np.array([(a*row+b*col)/np.sqrt(2) for row, col in combinations(np.eye(4), 2)
                       for a, b in product((-1., 1.), repeat=2)])
    rot = np.array([[[np.trace(A.conj().T@B@C).real/2 for C in BASIS]
                     for A in BASIS] for B in BASIS[1:]])
    def samples(x, dx=None):
        if dx is None:
            return np.hstack([np.ones((len(x), 1)), x,
                              np.einsum("ki,kj->kij", x, x).reshape(len(x), -1)])
        return np.hstack([np.zeros((len(x), 1)), dx, (np.einsum("ki,kj->kij", dx, x)
                           +np.einsum("ki,kj->kij", x, dx)).reshape(len(x), -1)])
    P = np.linalg.pinv(samples(points))
    grad = np.array([samples(points, points@R.T)@P for R in rot])
    D = -1.5*np.eye(48)-1j*sum(np.kron(d, q) for d, q in zip(grad, SPIN))
    # curl has frame term -2 times the identity.
    curl = -2*np.eye(72)
    for a in range(3):
        j, k = (a+1)%3, (a+2)%3
        curl[a::3, k::3] += grad[j]
        curl[a::3, j::3] -= grad[k]
    return points, grad, D, curl, lambda ray: samples(ray)@P


def independent_evolution():
    # Generate the Maxwell source from the actual matrix spinors. Do not use
    # the closed-form photon potential or the harmonic coefficient formulas.
    points, grad, D, curl, readout = spatial_operators()
    W = np.einsum("ni,ijk->njk", points, BASIS)
    T = 1j*SPIN[2]@W
    D0 = np.stack([d@points[:, 3] for d in grad], axis=1)/(24*np.pi**2)

    def rhs(t, state):
        E, B, A = state[:216].reshape(3, 72)
        corr = state[216:].reshape(48, 2)
        tex = np.exp(-1j*t)*T
        pair, opposite = (I+tex)/2, (I-tex)/2
        # Upper/lower components have equal norm, X=-1. Charge reversal
        # preserves the current at the opposite point in this frame.
        def current(matrix):
            return -2*np.einsum("naj,iab,nbj->ni", matrix.conj(), SPIN, matrix).real
        j = current(pair)-current(opposite)
        delta = np.einsum("ni,iab,nbj->naj", A.reshape(24, 3), SPIN, pair)
        dc = 1j*(D+1.5*np.eye(48))@corr-1j*delta.reshape(48, 2)
        return np.concatenate([curl@B-j.ravel()/(32*np.pi**2), -curl@E, -E, dc.ravel()])

    initial = np.concatenate([D0.ravel(), np.zeros(240, complex)])
    solution = solve_ivp(rhs, [0., .8], initial, method="DOP853", dense_output=True,
                         rtol=2.e-12, atol=1.e-16)
    assert solution.success
    def sample(t, delta):
        a = np.pi+t+delta
        ray = np.array([[np.sin(a), 0, 0, -np.cos(a)]])
        matrix = solution.sol(t)[216:].reshape(24, 2, 2)
        return np.einsum("in,nab->iab", readout(ray), matrix)[0]
    return sample


def test_independent_spatial_dirac_and_maxwell_evolution():
    sample = independent_evolution()
    for t in (rank.START, Q(1, 3), Q(1, 2), rank.STOP):
        for d in (-rank.SIDE, Q(0), rank.SIDE):
            actual = sample(float(t), float(d))
            expected = complex(rank.correction(t, d))
            np.testing.assert_allclose(actual[0, 0], expected, atol=3.e-15, rtol=1.e-11)
            assert abs(actual[0, 1])+abs(actual[1, 0]) < 1.e-15


def test_consistent_with_local_fourth_order_coefficient():
    # The equal-weight zero-mass limit has real coefficient -5/(288 pi^2).
    for t in (Q(1, 400), Q(1, 1000)):
        with rank.ctx.workprec(120):
            leading = float(rank.correction(t, Q(0)).real)/float(t**4)
        assert leading == pytest.approx(-5/(288*np.pi**2), rel=2.e-5)


def test_rational_bootstrap_and_boundary():
    low, high = rank.remainder()
    better = rank.remainder(0, 0)
    assert 0 < better[0] < low < Q("8e-6")
    assert 0 < better[1] < high < Q(".00015")
    with pytest.raises(ValueError):
        rank.remainder(W=2*rank.WMAX)
    assert min(rank.boundary()) > Q("1e-5")


def test_scope_includes_equal_weights_only_under_budgets():
    result = rank.audit(*(json.loads((BASE/(name+".json")).read_bytes()) for name in
                          ("recovery", "restoration", "induction", "parent_response", "finite_surface")))
    assert result["upper_block_rank_loss_within_budget"]
    assert not result["degree_after_rank_loss_determined"]
    assert not result["physical_prediction"]
