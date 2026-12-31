"""Rotation and shift projections in the full real spatial frame."""
from pathlib import Path
import json

import numpy as np
import pytest

from bhsm.systems import coupled_frame as cf, coupled_geometry as cg, coupled_vertex as cv
from bhsm.systems import formation_phase as fp


@pytest.fixture(scope="module")
def background():
    path = Path(__file__).resolve().parents[1]/"artifacts"/"systems"

    def load(name):
        return json.loads((path/(name+".json")).read_bytes())

    a, state = fp.ec.build(load("electron"), load("circulation"))
    mode = fp.ec.sm.Spectrum(a, state, 1, 12, 31)
    return mode, state


def test_recover_first_tensor(background):
    mode, state = background
    ts = cg.basis(mode.a.y, 4)
    g, h, _ = cf.blocks(mode, state, 10, ts)
    assert abs(g[0, 0]-cv.gyroscopic(mode, state)) < 1.e-13
    np.testing.assert_allclose(h[0], cv.shift(mode, state, 10), atol=1.e-12, rtol=0.)
    assert np.max(abs(g-g.T)) < 1.e-13
    g0, h0, r0 = cf.blocks(mode, state, 0, ts)
    np.testing.assert_array_equal(g0, g)
    assert h0.shape == r0.shape == (len(g), 0)


def test_spin_rotation_from_real_frame_commutators(background):
    mode, state = background
    a = mode.a
    ts = cg.basis(a.y, 4)
    count = 6
    g, h, _ = cf.blocks(mode, state, count, ts)
    _, strains = cf.vector_data(a.y, count)
    s1, s2 = cv.spin(mode, state)

    def contract(left, right):
        skew = left@right-right@left
        return 2*a.w@(s1*skew[:, 2, 0]+s2*skew[:, 0, 1])

    q = np.exp(1j*np.arange(len(g))*1.23)
    rate = np.exp(-1j*np.arange(len(g))*1.56)
    beta = np.exp(1j*np.arange(2*count)*2.43)
    time = shift = 0.
    for phase in np.exp(2j*np.pi*np.arange(8)/8):
        shape = 2*np.einsum("j,yjab->yab", phase*q, ts).real
        dot = 2*np.einsum("j,yjab->yab", phase*rate, ts).real
        lie = 2*np.einsum("j,yjab->yab", phase*beta, strains).real
        time += contract(shape, dot)/32
        shift += contract(shape, lie)/16
    assert abs(time/8-np.vdot(q, 1j*g@rate).real) < 1.e-12
    assert abs(shift/8-2*np.vdot(q, h@beta).real) < 1.e-12


def test_geometric_motion_before_integration_by_parts(background):
    mode, state = background
    a = mode.a
    gamma = a.lam/3
    ts = cg.basis(a.y, 4)
    _, e = cf.vector_data(a.y, 10)
    for eps in (.0, .01):
        scale = 1+eps*((2*a.y-1)**2-1/3)
        u, du = (scale-1)/gamma, eps*4*(2*a.y-1)/gamma
        test = (state[0], (u, du, *state[1][2:]), *state[2:])
        _, _, r = cf.blocks(mode, test, 10, ts)
        direct = -1j*np.einsum("y,yjab,ykab->jk", a.w*scale**2/(4*gamma), ts.conj(), e)
        np.testing.assert_allclose(r, direct, rtol=0., atol=1.e-10)
        if eps == 0:
            assert not np.any(r)
        else:
            assert np.max(abs(r)) > 1.
