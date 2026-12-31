"""Independent checks of the paired tensor Hamiltonian and the axial spin connection."""
import json
from pathlib import Path

import numpy as np
import pytest

from bhsm.systems import coupled_geometry as cg, coupled_tensor as ct, coupled_vertex as cv
from bhsm.systems import formation_phase as fp


@pytest.fixture(scope="module")
def sample():
    def load(name):
        path = Path(__file__).resolve().parents[1]/"artifacts"/"systems"/(name+".json")
        return json.loads(path.read_bytes())

    a, state = fp.ec.build(load("electron"), load("circulation"))
    p = fp.ec.Parent(a, state, 12, 19, 45)
    return p.mode, state, cg.basis(a.y, 5)


def test_original_tensor_and_static_limit(sample):
    mode, state, ts = sample
    vec = ct.vertex(mode, state, ts)
    mixed, diagonal = ct.static(mode, state, 12, ts)
    old, _, value = cv.static(mode, state, 12)
    np.testing.assert_allclose(vec[:, 0], cv.vertex(mode, state), atol=1.e-12, rtol=0.)
    np.testing.assert_allclose(mixed[:, 0], old, atol=1.e-12, rtol=0.)
    np.testing.assert_allclose(diagonal, diagonal.T, atol=1.e-12, rtol=0.)
    assert abs(diagonal[0, 0]-value) < 1.e-12
    assert np.max(abs(diagonal[:5, 5:])) > .1


def test_phase_is_cancelled_by_gauge_change(sample):
    mode, state, ts = sample
    # Apply an arbitrary common phase to both columns together with its gradient as A.
    g, d = cv.sm.radial(mode.a.y, 1, 0, 5)
    x, z, *_ = cv.frame(mode)
    phase = fp.phase_data(mode, state, [g, g])
    grad = np.stack((-1j*(2*x*z)[:, None]*d, g/x[:, None], np.zeros_like(g)), axis=1)
    current = np.array([np.zeros_like(x), x*state[0]["current1"], z*state[0]["current2"]]).T
    explicit = .5*np.einsum("y,yijk,yj,ykl->il", mode.a.w, ts.conj(), current, grad)
    vec = ct.vertex(mode, state, ts)
    assert np.max(abs(mode.R@phase)) < 1.e-11
    assert np.max(abs(vec[:len(mode.D)].T@phase+explicit)) < 1.e-11


def test_gauss_in_the_curl_partner(sample):
    mode, state, ts = sample
    gauss, _, _, _ = ct.fields(mode, state, ts)
    assert np.max(abs(gauss[:, :5])) == 0.
    assert np.linalg.norm(gauss[:, 5:]) > 1.e-5
    # Solve for the longitudinal field of one transition before projecting its stress.
    j = np.argmax(np.linalg.norm(gauss, axis=1))
    x, z, *_ = cv.frame(mode)
    g, d = cv.sm.radial(mode.a.y, 1, 0, len(mode.L))
    voltage = mode.a.lam*mode.R[:, j]/mode.L
    er, ep = -2*x*z*(d@voltage), -1j*(g@voltage)/x
    direct = (mode.a.w*state[0]["electric"]/mode.a.lam)@(
        ts[:, :, 0, 0].conj()*er[:, None]+ts[:, :, 0, 1].conj()*ep[:, None])
    np.testing.assert_allclose(gauss[j], direct, atol=1.e-13, rtol=0.)


def test_tensor_adjoint_in_both_families(sample):
    # Differentiate the shifted spinor instead of the stationary spinor.
    mode, state, ts = sample
    a = mode.a
    x, z, *_ = cv.frame(mode)
    p = a.fields(state[-1])[1]
    out = []
    for i, (weight, r, s, pair, _) in enumerate(cv.background(mode, state)):
        for j, side in enumerate((1, -1)):
            sec, vec = mode.sectors[2*i+j]
            grad = [cv.sm.radial(a.y, r+side+k, s+k, n)[1]
                    for k, n in enumerate((sec.size, sec.m-sec.size))]
            for col in vec.T:
                coeff = col.reshape(2, sec.m).T
                u, d = sec.rows(col)
                dr = (2*x*z)[:, None]
                deriv = (dr*(grad[0]@coeff[:sec.size]), dr*(grad[1]@coeff[sec.size:]))
                phi = tuple(((r+side+k)/x-x*p)[:, None]*v for k, v in enumerate([u, d]))
                psi = tuple(((s+k)/z-z*p[::-1])[:, None]*v for k, v in enumerate([u, d]))
                currents = np.stack([np.stack(cv.sm.products(x, z, pair, g)[1:], axis=1)
                                     for g in (deriv, phi, psi)], axis=2)
                values = currents*np.outer([1j*side, 1, 1], [-1j*side, 1, 1])[None, :, :]
                out.append(-.5*weight*np.einsum("y,yijk,yjk->i", a.w, ts.conj(), values))
    np.testing.assert_allclose(ct.matter(mode, state, ts), out, atol=2.e-12, rtol=0.)


def test_exact_invariant_spin_energy():
    # In an invariant frame on the unit sphere, ∇_i e_j = -epsilon_ijk e_k.
    eps = np.zeros((3, 3, 3))
    eps[0, 1, 2] = eps[1, 2, 0] = eps[2, 0, 1] = 1.
    eps = eps-eps.swapaxes(0, 1)
    h = np.array([.5, -.3, -.2])

    def cov(mat):
        return np.einsum("icd,dk->ick", eps, mat)+np.einsum("ikd,cd->ick", eps, mat)

    def energy(t):
        b, c = np.diag(np.exp(-t*h/2)), np.diag(np.exp(t*h/2))
        correction = .25*np.einsum("abc,ai,bk,ick", eps, b, c, cov(b))
        return .5*np.trace(b)+correction

    for t in (-.8, .25, 1.):
        assert abs(energy(t)-.5*np.sum(np.exp(t*h))) < 1.e-14
    curl = np.einsum("bac,ack->bk", eps, cov(np.diag(h)))
    np.testing.assert_allclose(curl, 3*np.diag(h), atol=1.e-14)
    # Real t^2 coefficient is half the Hessian returned for the q* q entry.
    axial = ct.spin_connection(np.diag(h)[None, None], curl[None, None], np.ones(1))
    second = (h@h)/16+axial[0, 0]/2
    assert abs(second-(h@h)/4) < 1.e-14
