"""Checks for propagation and pressure work with more than one tensor polarization."""
from copy import copy
import json
from pathlib import Path

import numpy as np
import pytest
from scipy.special import roots_legendre

from bhsm.systems import coupled_rays, coupled_sky as sky, equilibrium_marker, selection_rays


@pytest.fixture(scope="module")
def stationary():
    path = Path(__file__).resolve().parents[1]/"artifacts"/"systems"
    a, state = equilibrium_marker.ec.build(
        *[json.loads((path/(s+".json")).read_bytes()) for s in ("electron", "circulation")])
    return state, a.lam/3


def test_saved_single_tensor_block(stationary):
    state, g = stationary
    n, count, order, depth = 8, 4, 40, 6
    res, fixed = sky.kernels(state, g, n, count, order, depth)
    ids = np.r_[0:n+2, n+1+2*depth:len(fixed)]
    cut = np.ix_(ids, ids)
    old = coupled_rays.residues(state, g, n, count, order)
    for k, val in old.items():
        np.testing.assert_allclose(g*res[k][cut], g*val, rtol=0., atol=1.e-12)
    direct = coupled_rays.static(state, g, n, count, order)
    np.testing.assert_allclose(g*fixed[cut], g*direct, rtol=0., atol=1.e-12)


def test_uniform_all_tensor_polarizations():
    n, c, levels = 2, 3, 10
    res, fixed = sky.kernels(None, 1., n, c, 44, levels)
    q = slice(n+1, n+1+2*levels)
    np.testing.assert_allclose(fixed[q, q], .125*np.eye(2*levels), atol=1.e-12, rtol=0.)
    for k, val in res.items():
        assert np.max(abs(val-np.diag(np.diag(val)))) < 1.e-11
        pair = np.diag(val)[q]
        np.testing.assert_allclose(pair[:levels], pair[levels:], atol=1.e-12, rtol=0.)
        for j, coefficient in enumerate(pair[:levels]):
            if abs(k) > 1+2*j:
                assert abs(coefficient) < 1.e-12
    # For a uniform population and odd flight frequencies, static susceptibility
    # of each transverse tensor cancels the fixed-covector term.
    zero = fixed-sum(b/k for k, b in res.items())
    assert np.max(abs(zero[q])) < 1.e-11


def test_opposite_rotation_and_both_families(stationary):
    state, g = stationary
    n, c, depth = 4, 3, 5
    params = (g, n, c, 40, depth)
    res, fixed = sky.kernels(state, *params)
    reflected = list(state)
    reflected[3] = copy(state[3])
    reflected[3].odd = -reflected[3].odd
    opp, rev = sky.kernels(reflected, *params)
    sign = np.r_[np.ones(n+1+2*depth), -np.ones(2*c)]
    for k, block in res.items():
        np.testing.assert_allclose(g*block, -g*opp[-k]*np.outer(sign, sign), atol=1.e-12, rtol=0.)
    np.testing.assert_allclose(fixed, rev, atol=1.e-11, rtol=0.)
    i = n+1
    assert np.max(abs(res[1][i:i+depth, i+depth:i+2*depth])) > .01


def test_full_phase_projection_with_angular_origin(stationary):
    # Use a time grid different from the production sample and all four quadrants.
    state, g = stationary
    m, depth, count, grid = 2, 4, 2, 28
    x, y, a, b, w, _, drive, slope = coupled_rays._grid(state, g, grid)
    t = .041+np.arange(37)*2*np.pi/37
    samples = np.stack([sky._sample(u, x, y, a, b, m, count, depth)[0] for u in t])
    blocks = sky.residues(state, g, m, count, grid, depth)
    for k in range(-10, 11):
        f = np.einsum("i,ijk->jk", np.exp(-1j*k*t)/len(t), samples)
        if k in blocks:
            direct = f.conj().T@((w*(k*drive-slope))[:, None]*f)
            np.testing.assert_allclose(g*blocks[k], g*direct, atol=1.e-12, rtol=0.)
        else:
            assert np.max(abs(f)) < 1.e-12


def test_direct_energy_at_fixed_latitude(stationary):
    # Independent covariance over all directions at fixed positions, with no orbit interpolation.
    state, g = stationary
    count = 5
    actual = g*sky.static(state, g, 1, 0, 40, count)[2:, 2:]
    y, weights = roots_legendre(32)
    y, weights = (1+y)/2, weights/2
    v, w = selection_rays.sky(24)
    v = np.array(v)
    value = np.zeros_like(actual)
    for t, wt, T in zip(y, weights, sky.geometry.basis(y, count), strict=True):
        u, b = np.sqrt(t)*v[1], np.sqrt(1-t)*v[2]
        f = g*w*selection_rays.intensity(state[3], 1.5/g, u, b)[0]
        tv = T@v
        h = np.sum(tv*v, axis=1)
        sample = -.25*(h.conj()*f)@h.T
        for component in tv.transpose(1, 0, 2):
            sample += .5*(component.conj()*f)@component.T
        value += wt*sample.real
    np.testing.assert_allclose(value, actual, rtol=0., atol=1.e-12)
