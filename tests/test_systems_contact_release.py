"""Reconstruct the phase-free cancellation cost without the complex Gram solve."""
import numpy as np
import pytest
from scipy import linalg as la

from bhsm.systems import contact_release as cr, coupled_response as cp, reciprocal_flow as rf
from scripts import bhsm_reciprocal_flow as entry


def test_projection_bound_is_sharp_for_one_mode():
    h = np.diag([-1., 4., 4.])
    rows = np.array([[1., 1j, 0.]])
    data, near = cr.section(h, rows)
    assert data["cost_fraction"] == pytest.approx(4.)
    assert data["lower_bound"] == pytest.approx(.5)
    x = np.r_[1., near/2]
    assert abs((rows@x)[0]) == pytest.approx(.5)
    assert abs(x.conj()@h@x) < 1.e-13


def test_real_least_squares_and_free_phase_release():
    raw = entry.inputs()
    a, state = cp.fp.ec.build(raw["electron"], raw["circulation"])
    resp = cp.Response(a, state, rf.ORDERS[0])
    x = resp.initial(raw["evolving_flow"]["results"]["phase"]["refined"])
    z, v, _, _ = rf.modes(resp, x, None)
    assert z[0].real < 0 < z[1].real
    basis, stop = cr.lifts(resp)
    np.testing.assert_allclose(basis[:, 0], x, atol=1.e-11, rtol=0)
    h, g, rows = cr.reduced(resp, basis, v[:, :2])
    for n in (stop, len(h)):
        matrix, linear = h[:n, :n], rows[:, :n]
        data, near = cr.section(matrix, linear)
        q = matrix[1:, 1:]
        root = la.cholesky(q)
        center = la.solve(q, -matrix[1:, 0])
        f = linear[:, 1:]@la.inv(root)
        b = -linear[:, 0]-linear[:, 1:]@center
        real = np.block([[f.real, -f.imag], [f.imag, f.real]])
        solution = la.lstsq(real, np.r_[b.real, b.imag])[0]
        assert solution@solution == pytest.approx(data["minimum_cost"], rel=1.e-10)
        if n == stop:
            assert data["cost_fraction"] > 1. and data["lower_bound"] > .08
            continue
        assert data["cost_fraction"] < .36
        witness, tests = cr.balance(h, g, linear, data, near)
        y = basis@witness
        assert tests["smallest_row_normalized_singular"] > .1
        assert abs(y.conj()@resp.h@y) < 1.e-9
        assert abs(y.conj()@resp.g@y) < 1.e-9
        assert la.norm(resp.constraints@y) < 1.e-10
        assert la.norm(v[:resp.d.r, :2].T@resp.g@y) < 1.e-12
        assert not np.any(y[resp.d.c:resp.d.s])


def test_pole_contour_vs_eigendecomposition():
    raw = entry.inputs()
    a, state = cp.fp.ec.build(raw["electron"], raw["circulation"])
    r = cp.Response(a, state, rf.ORDERS[0])
    initial = r.initial(raw["evolving_flow"]["results"]["phase"]["refined"])
    z, v, _, _ = rf.modes(r, initial, None)
    # Offset the center on purpose and use the original constrained operator.
    freq, w = rf.residue(r.d, z[0]+.08j*z[0].imag, initial)
    assert abs(freq-z[0]) < 1.e-10
    u = v[:, 0]
    assert la.norm(w-u*(u.conj()@w)/(u.conj()@u)) < 1.e-7
