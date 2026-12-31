"""Angular spectral signs at the saved pressure launch."""
import json
from pathlib import Path

import numpy as np
import pytest

from bhsm.systems import axial_response as ar, binding_spectrum as bs, localization_motion as lm
from bhsm.systems import mixed_induction as mi, relaxation_frame as rf, relaxation_material as rm
from bhsm.systems import renewal_profile as pr


@pytest.fixture(scope="module")
def reference():
    path = Path(__file__).resolve().parents[1]/"artifacts"/"systems"

    def read(key):
        return json.loads((path/(key+".json")).read_bytes())

    old, r, *_ = ar.inputs(*(read(k) for k in ("parent_return", "mixed_flow", "slice_path", "coupled")))
    sol = pr.form(old, r, n=40, order=288, shapes=28)
    model = rm.Material(sol, 6)
    p = read("relaxation")["results"]["pressure"]
    center = p["balanced_width"], p["balanced_shear"]
    return model, center, model.tangent(*center)


def test_free_signs_and_high_floor(reference):
    m, _, (c, _, _) = reference
    mass = m.sol.contact.caps.mu
    free = c.copy()
    free[[8, 10, 11, 12]] = [0., 1., 1., 1.5]
    b = bs.bounds(c, m.y0, mass, 3.12171)
    for n in range(20):
        exact = np.repeat([n+.5, n+1.5], [2*n, 2*n+4])
        np.testing.assert_allclose(np.sort(abs(np.linalg.eigvalsh(bs.sector(n, free, 0., 0.)))), exact)
        mag = np.sort(abs(np.linalg.eigvalsh(bs.sector(n, c, m.y0, mass))))
        assert mag.min() > b["low_floor"]-1.e-8
        high = mag[4:] if n == 0 else mag[2:] if n == 1 else mag
        assert np.all(high > b["high_floor"]-1.e-8)


def test_uniform_low_subspace(reference):
    m, _, (c, _, _) = reference
    grid = lm.Transform(1, np.zeros((3, 3)))
    rng = np.random.default_rng(512)
    free = c.copy()
    free[[8, 10, 11, 12]] = [0., 1., 1., 1.5]
    for sign in (1, -1):
        x = np.empty((5, 4), complex)
        for n in (0, 1):
            eig, U = np.linalg.eigh(bs.sector(n, free, 0., 0.))
            V = U[:, abs(eig-sign*1.5) < 1.e-7]
            shape = n+1, V.shape[1]
            rows = (rng.normal(size=shape)+1j*rng.normal(size=shape))@V.T
            x[grid.labels[:, 0] == n] = rows.reshape(-1, 4)
            e, W = np.linalg.eigh(bs.sector(n, c, m.y0, m.sol.contact.caps.mu))
            low = W[:, (e*sign > 0) & (e*sign < 2)]
            assert np.linalg.norm(low-V@(V.conj().T@low), 2) < .01430
        density = np.sum(abs(grid.synthesize(x/np.linalg.norm(x)))**2, axis=-1)
        assert np.max(abs(density-1)) < 1.e-12


def test_angular_ceiling_by_angle_search(reference):
    m, _, (c, _, _) = reference
    b = bs.bounds(c, m.y0, m.sol.contact.caps.mu, 3.12171)
    p = np.linspace(0, b["tail_sum_ceiling"], 1025)
    angle = np.arcsin(np.sqrt(p))+np.arcsin(np.sqrt(p[::-1]))+2*np.arcsin(b["uniform_sine"])
    assert abs(max(np.sin(angle))-b["any_region_ceiling"]) < 1.e-8
    assert b["available"] < b["any_region_floor"] < b["collar_floor"]


def test_exact_sign_path_and_axial_inventory(reference):
    m, _, (c, _, _) = reference
    labels = lm.modes(6)
    u, _, ret = bs.projection(m.sol, c, m.y0, 6)
    assert np.all((.7 < ret) & (ret < .8))
    n, i, j = labels.T
    G = (j-i)[:, None]+mi.S[2].diagonal()/2

    def motion(x):
        return np.einsum("ijk,ij->k", abs(x.reshape(-1, 4, 2))**2, G)

    expected = motion(lm.initial(m.sol, labels, True))
    for t in np.linspace(0., 1., 9):
        v = bs.envelope(u, t)
        np.testing.assert_allclose(motion(v), expected, atol=1.e-12)
        np.testing.assert_allclose(v.reshape(-1, 2).conj().T@v.reshape(-1, 2), np.eye(2), atol=1.e-12)
        for degree in range(7):
            eig, U = np.linalg.eigh(bs.sector(degree, c, m.y0, m.sol.contact.caps.mu))
            for k in (0, 1):
                rows = v[n == degree, k::2].reshape(degree+1, -1)
                assert np.linalg.norm(rows@U[:, eig*(-1)**k < 0].conj()) < 1.e-12


def test_gradient_against_frozen_state_energy(reference):
    m, center, tangent = reference
    c = tangent[0]
    u, *_ = bs.projection(m.sol, c, m.y0, 4)
    grid = lm.Transform(4, np.zeros((9, 9)))
    frame = rf.Frame(m.sol, 4, 6)
    grad = bs.pressure_gradient(u, tangent, m, frame, grid)
    charge = grid.fields(u)[2][:, 0]
    signs = np.array([1., -1.])

    def energy(a):
        data = m.values(*a)
        kernel = data[18:][m.table(lm.modes(8))]
        cost = .5*kernel[1:]@abs(charge[1:])**2+frame.shift(u, data[14:18])[1]
        for n in range(5):
            rows = u[grid.labels[:, 0] == n].reshape(n+1, -1, 2)
            H = bs.sector(n, data, m.y0, m.sol.contact.caps.mu)
            cost += np.sum(((H@rows)*rows.conj()).real@signs)
        return cost
    step = 1.e-5
    for axis, exact in zip(np.eye(2), grad):
        slope = (energy(center+axis*step)-energy(center-axis*step))/(2*step)
        assert abs(slope-exact) < 1.e-7


def test_continuous_path_energy(reference):
    m, _, tangent = reference
    row = bs.trajectory(m, tangent, 6)
    E = row["path_energy"]
    assert min(row["bernstein"]) > 0
    assert min(np.diff(E)) > 0 and E[-1]-E[0] > 3.
    assert row["charge_over_collar_lower"] > .95
