"""Polynomial checks independent of the cap field and its time scales."""
from math import comb

import mpmath as mp
import pytest

from bhsm.systems.cone_series import Series, constant, incident_row, potential_row


def test_arithmetic_and_moving_integral():
    with mp.workdps(48):
        t = Series(lambda n: (1, 0) if n == 1 else (0,)*(n+1))
        x = Series(lambda n: (0, 1) if n == 1 else (0,)*(n+1))
        v = 3*t-2*x
        u = v.exp()
        inv = 1/(1-v)
        for n in range(8):
            for j in range(n+1):
                coeff = comb(n, j)*3**(n-j)*(-2)**j
                assert mp.almosteq(u[n][j]*mp.factorial(n), coeff)
                assert inv[n][j] == coeff
            assert (3*(1+t*x)).across()[n][0] == {1: 3, 3: 1.5}.get(n, 0)
        assert mp.almosteq((u.time()-3*u).value(6, 1, 1), 0)
        assert mp.almosteq((u.depth()+2*u).value(6, 1, 1), 0)
        assert (constant(3)*t*x).trace().value(3, 1) == 0


def test_incident_and_outgoing_characteristics():
    with mp.workdps(40):
        for n in range(1, 11):
            force = [mp.mpf(1)/(k+3) for k in range(n)]
            L = incident_row(force)
            assert abs(sum(L)) < mp.mpf("1e-36")
            for j, term in enumerate(force):
                assert mp.almosteq((n-j)*L[j]-(j+1)*L[j+1], term)
            q = potential_row(L, mp.mpf(1)/7)
            assert mp.almosteq(q[1], mp.mpf(1)/7)
            assert abs(sum(q)) < mp.mpf("1e-36")
            for j, term in enumerate(L):
                assert abs((n+1-j)*q[j]+(j+1)*q[j+1]-term) < mp.mpf("1e-35")


def test_unknown_degree_and_invalid_operations_are_rejected():
    q = Series()
    with pytest.raises(ValueError):
        _ = q[0]
    with pytest.raises(ValueError):
        q.append((0, 1))
    with pytest.raises(IndexError):
        _ = q[-1]
    with pytest.raises(ValueError):
        _ = q**-1
    with pytest.raises(ZeroDivisionError):
        _ = (1/constant(0))[0]
