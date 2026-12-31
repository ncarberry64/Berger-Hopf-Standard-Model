"""Full orbit checks on the even deformation rows and the odd source convolution."""
import json
from pathlib import Path

import numpy as np
import pytest

from bhsm.systems import coupled_response as cp, deformation_optical as op
from bhsm.systems import timing_kinetic as kin, timing_pressure as pressure
from bhsm.systems.deformation_basis import basis


@pytest.fixture(scope="module")
def sample():
    root = Path(__file__).resolve().parents[1]/"artifacts"/"systems"

    def load(name):
        return json.loads((root/(name+".json")).read_bytes())

    row = load("coupled_response")["results"]["scan"][-1]
    response = cp.Response(*cp.fp.ec.build(load("electron"), load("circulation")), row["orders"])
    z, col = cp.restore_leading(response, row)
    saved = load("timing")["results"]["pressure"]
    grid = kin.Orbits(response, 28, 48)
    fields = kin.first_order(grid, col/col[np.argmax(abs(col[:response.d.n]))])
    return grid, fields, {}, z, saved


@pytest.mark.parametrize("key", pressure.KEYS)
def test_full_orbit_against_condensed_response(sample, key):
    grid, fields, cache, z, saved = sample
    b = basis(key, 6)
    matrix, load, checks = op.optical(grid, fields, cache, b, z, saved)
    assert max(checks.values()) < 1.e-8
    assert key in cache["second"] and len(cache["first"]) == 4
    m, n = key
    rng = np.random.default_rng(14)
    left, right = rng.normal(size=(2, len(load)))+1j*rng.normal(size=(2, len(load)))
    i, j = b.count, b.count+len(b.omega)

    def components(coeff):
        h, u, beta = [], [], []
        for t in grid.times:
            a, c, v = grid.orbit(t)
            f, shift, tensor = b.evaluate((abs(a)**2).ravel())
            phase = (a/abs(a))**m*(c/abs(c))**n
            h.append(phase*(f@coeff[:i]).reshape(a.shape))
            bv = np.einsum("nki,k->ni", shift, coeff[i:j]).reshape(v.shape)
            beta.append(phase*kin.dot(v, bv))
            q = np.einsum("nkij,k->nij", tensor, coeff[j:]).reshape(v.shape+(3,))
            u.append(phase[..., None]*kin.mv(q, v))
        h, u, beta = np.stack(h), np.stack(u), np.stack(beta)
        l = -.5*kin.dot(fields[0], u)
        return h, u, l, h+l-beta

    a, u, l, test = components(left)
    c, v, r, w = components(right)
    direct = grid.i0*(a.conj()*r+l.conj()*(c-r)+.5*kin.dot(u.conj(), v))
    ret = grid.invert(grid.direct(grid.jet(w, key), key), key, (m-n)*z.real+2j*z.imag)
    actual = np.vdot(left, matrix@right)
    expected = grid.average(direct+test.conj()*ret)
    np.testing.assert_allclose(actual, expected, atol=1.e-7, rtol=2.e-12)
    if key == (0, 0):
        # Constant Killing shifts consist of the sum and difference of the axes.
        inputs = np.asarray(saved["profiles"])[0, 2:4, 0]@[1., 1j]
        np.testing.assert_allclose(load[i:i+2], [inputs.sum(), inputs[0]-inputs[1]], atol=1.e-9)
        assert np.max(abs(matrix[i:i+2])) < 1.e-9


def test_conjugate_velocity_pairing(sample):
    grid, fields, cache, z, saved = sample
    key = (1, -1)
    b = basis(key, 9)
    _, load, _ = op.optical(grid, fields, cache, b, z, saved)
    energy, brightness, components, _ = op._sources(grid, fields, cache, key, z)
    expected = np.zeros_like(load)
    wt = grid.weights.ravel()/grid.steps
    i, j = b.count, b.count+len(b.omega)
    for k, t in enumerate(grid.times):
        f, _, tensor = op._columns(grid, b, t)
        expected[:i] += f[:, :i].conj().T@(wt*energy[k].ravel())
        expected[i:j] += f[:, i:j].conj().T@(wt*brightness[k].ravel())
        expected[j:] += np.einsum("nki,ni,n->k", tensor.conj(), components[k].reshape(-1, 6), wt)
    np.testing.assert_allclose(load, expected, atol=1.e-9, rtol=0.)
