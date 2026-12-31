"""Curl decomposition, signed back reaction and Maxwell storage on the saved contact."""
import json
from pathlib import Path

import numpy as np
import pytest

from bhsm.systems import axial_response as ar, localization_motion as lm
from bhsm.systems import mixed_induction as mi, relaxation_transverse as rt, renewal_profile as pr


def saved(name):
    path = Path(__file__).resolve().parents[1]/"artifacts"/"systems"/(name+".json")
    return json.loads(path.read_bytes())


@pytest.fixture(scope="module")
def sol():
    old, r, *_ = ar.inputs(*(saved(name) for name in
                            ("parent_return", "mixed_flow", "slice_path", "coupled")))
    return pr.form(old, r, n=40, order=288, shapes=28)


@pytest.mark.parametrize("n", [1, 2, 5, 12])
def test_curl_decomposition(n):
    # Independent Cartesian action on a vector times a normalized scalar harmonic.
    up = np.diag(np.sqrt(np.arange(1, n+1)*np.arange(n, 0, -1)), -1)
    j = np.stack((up+up.T, (up-up.T)/1j, np.diag(np.arange(-n, n+1, 2))))
    full = 2*np.eye(3*(n+1), dtype=complex)
    full += 1j*sum(np.kron(np.cross(axis, np.eye(3)).T, J) for axis, J in zip(np.eye(3), j))
    spectrum = []
    for k in range(-1, n+2):
        spin, curl, proj = rt.angular(n, k)
        embeds = np.array([np.kron(rt.CIRC[s+1], np.eye(n+1)[k-s]) for s in spin]).T
        np.testing.assert_allclose(full@embeds, embeds@curl, atol=2.e-14)
        assert np.linalg.norm(np.hstack(j)@embeds@proj) < 2.e-13
        spectrum.extend(np.linalg.eigvalsh(proj.T@curl@proj))
    np.testing.assert_allclose(sorted(spectrum), [-n]*(n-1)+[n+2]*(n+3), atol=1.e-12)


def test_current_and_hamiltonian():
    rng = np.random.default_rng(143)
    psi = rng.normal(size=(13, 8))+1j*rng.normal(size=(13, 8))
    a = rng.normal(size=(13, 3))
    u = psi.reshape(-1, 4, 2)
    signed = np.einsum("nik,k,njk->nij", u, [-1., 1.], u.conj())
    expected = np.einsum("nij,dji->nd", signed, mi.Q)
    np.testing.assert_allclose(rt.current(psi), expected, atol=1.e-13)
    np.testing.assert_allclose(rt.apply(a, psi).reshape(-1, 4, 2),
                               np.einsum("nd,dij,njk->nik", a, mi.Q, u), atol=1.e-13)


def test_reality_and_interaction(sol):
    grid = lm.Transform(4, lm.field.green(sol, 8))
    state = lm.initial(sol, grid.labels, True)
    wave = rt.Waves(sol, 4)
    psi = grid.synthesize(state)
    j = wave.drive(grid, psi)
    q, p = wave.linear(wave.zero()[0], j, .31)
    raw = grid.synthesize((wave.B@q).reshape(-1, 3)@rt.CIRC, True)
    assert np.max(abs(raw.imag)) < 1.e-13
    apply = grid.analyze(rt.apply(raw.real, psi))
    interaction = np.vdot(state.reshape(-1, 2)*[1, -1], apply)
    assert abs(interaction+np.vdot(q, j)) < 1.e-13
    assert abs(interaction) > .001
    assert abs(wave.energy(q, p)[0]-.5*np.vdot(j, j).real) < 1.e-13


def test_torque_matches_rotation(sol):
    grid = lm.Transform(4, lm.field.green(sol, 8))
    state = lm.initial(sol, grid.labels, True)
    wave = rt.Waves(sol, 4)
    angle = .71
    n, i, j = grid.labels.T
    weights = (j-i)[:, None]+np.repeat([.5, -.5, .5, -.5], 2)
    spin = np.exp(-1j*angle*weights)*state
    old = wave.drive(grid, grid.synthesize(state))
    new = wave.drive(grid, grid.synthesize(spin))
    np.testing.assert_allclose(new, np.exp(-1j*angle*wave.weight)*old, atol=5.e-14)


def test_response_bound(sol):
    bounds = rt.bounds(saved("localization"), sol)
    for k in ("apart", "together"):
        item = bounds[k]
        assert .01 < item["general_mean_floor"] < item["tangent_mean_floor"]
        assert item["tangent_mean_floor"] < item["degree_six_tangent_floor"]
    # Direct finite block singular-value envelope on the depth response.
    wave = rt.Waves(sol, 3)
    g = wave.B.multiply(1/wave.frequency[None, :]).tocsr()
    norm = np.linalg.eigvalsh((g@g.T).toarray())[-1]**.5
    assert .02 < norm < bounds["tangential_factor"] < bounds["general_factor"]


def test_exchange(sol):
    h = rt.trajectory(sol, 4, 4, 64, True)
    assert .41 < h[8, 0] < .44
    assert .004 < max(h[:, 1]) < .005
    assert h[-1, 1] < .06*max(h[:, 1])
    assert np.max(abs(h[:, 1]-h[:, 10])) < 2.e-15
    assert np.max(abs(h[:, 2]-h[:, 11])) < 2.e-15
    assert np.max(abs(h[:, 4]-h[0, 4])) < 4.e-5
