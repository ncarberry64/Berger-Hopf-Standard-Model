"""Unitary formation, off-shell persistence and an inverse exchange check."""
from fractions import Fraction as Q

import numpy as np
import pytest
from scipy.linalg import expm

from bhsm.systems import transition_survival as ts, transition_crossing as tc


def test_eliminate_and_reverse_complex_system():
    g = np.array([.2+.31j, -.1j, .1])
    d = np.array([[2, .2j, .1], [-.2j, 1.5, 0], [.1, 0, 2.4]])
    h = ts.projected_hamiltonian(1., g, d)
    for z in [1+.1j, .6+.3j]:
        full = np.linalg.solve(z*np.eye(4)-h, [1, 0, 0, 0])[0]
        assert full == pytest.approx(ts.resolvent(1., g, d, z))
    for time in [.01, .79, 8.]:
        u = expm(-1j*time*h)
        packet = u[0, 1:].conj()
        packet /= np.linalg.norm(packet)
        assert abs(u[0, 1:]@packet)**2 == pytest.approx(1-abs(u[0, 0])**2)
        assert abs(u[0, 1:]@np.array([packet[1].conj(), -packet[0].conj(), 0])) < 1e-13


def test_mixed_channels_preserve_form_gap():
    k = np.arange(1., 8.)
    # QHQ-a >= half the free diagonal gap, with off-diagonal mixing.
    g = .01*(1+.7j*k)
    d = np.diag(1+(k+2)/2)+.05*np.outer(k, k)
    h = ts.projected_hamiltonian(1., g, d)
    e, v = np.linalg.eigh(h)
    bound = 2*np.sum(abs(g)**2/(2+k))
    assert e[0] < 1 < e[1] and 1-abs(v[0, 0])**2 < bound
    for time in [1., 2., 17., 81.]:
        assert 1-abs(expm(-1j*time*h)[0, 0])**2 < 4*bound


def test_contact_tail_cannot_be_assumed_small():
    a = ts.weighted_sum(1, 4)
    b = ts.weighted_sum(1, 32)
    assert ts.loss_bound(Q(1, 30000), 1, b) > 100*ts.loss_bound(Q(1, 30000), 1, a)
    with pytest.raises(ValueError):
        ts.resolvent(1, [1], [[2]], 1j*-1)
    with pytest.raises(ValueError):
        ts.projected_hamiltonian(1, [1j], [[2j]])


def test_inverse_requires_signed_response_in_open_interval():
    for floor in [Q(1, 200), Q(1, 40)]:
        for load in [Q(1, 3), Q(77), Q(10**10)]:
            assert tc.normalized_suppression((1+load*floor)/(1+load), floor) == load
        for outside in (0, floor, 1, 2):
            with pytest.raises(ValueError):
                tc.normalized_suppression(outside, floor)
