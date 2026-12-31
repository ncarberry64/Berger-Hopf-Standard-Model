"""Differential frame topology, charge parity and the shifted radial domain."""
import json
from pathlib import Path

import numpy as np
import pytest
from scipy.linalg import expm

from bhsm.systems import axial_response as ar, renewal_profile as pr, return_contact as rc
from bhsm.systems import differential_spin as ds, mixed_induction as mi


@pytest.fixture(scope="module")
def data():
    folder = Path(__file__).resolve().parents[1]/"artifacts"/"systems"
    def saved(name):
        return json.loads((folder/(name+".json")).read_bytes())
    old, r, *_ = ar.inputs(*(saved(name) for name in
                            ("parent_return", "mixed_flow", "slice_path", "coupled")))
    # A different trial space than the main audit.
    return saved("renewal"), pr.form(old, r)


def test_rank_bound(data):
    previous, sol = data
    out = ds.audit(previous, sol)
    pair = ds.frame(sol, sol.contact.pose)
    bound = out["frame"]["rank_loss_energy_lower_bound"]
    assert bound > .90
    p = sol.contact.caps.weight
    m = sol.material.P*sol.dx
    # Minimum in the relaxed space where angular B,E may be varied independently.
    u, s, v = np.linalg.svd(pair, full_matrices=False)
    correction = -s[-1]*np.outer(u[:, -1], v[-1])
    profiles = (m/p)[:, None, None]*correction/np.sum(m*m/p)
    assert np.linalg.matrix_rank(pair+np.einsum("i,ijk->jk", m, profiles), tol=1.e-12) == 1
    assert (p@np.sum(profiles**2, axis=(1, 2)))/2 == pytest.approx(bound, abs=1.e-9)
    assert out["frame"]["frame_lift_2pi_4pi"] == [-1, 1]


def test_charge_legs_and_transition(data):
    _, sol = data
    report = ds.occupation(sol)
    q = rc.unpack(sol.contact.pose)[0]
    _, u = np.linalg.eigh(q)
    pair = np.outer(u[:, -1], u[:, 0].conj()).reshape(2, 2, 2, 2)
    # Identity in spin indices is the singlet in End(C^2).
    singlet = np.linalg.norm(np.trace(pair, axis1=1, axis2=3))**2/2
    assert singlet == pytest.approx(report["transition_singlet_fraction"], abs=1.e-9)
    assert report["relative_z"] == pytest.approx(-.9985502, abs=1.e-6)
    assert sum(report["leg_charges"]) == 0


def test_spin_rotation_for_other_axis():
    direction = np.array([1., 2., 3.])/np.sqrt(14)
    generator = np.einsum("i,ijk->jk", direction, mi.S)/2
    op = expm(-2j*np.pi*generator)
    np.testing.assert_allclose(op, -np.eye(4), atol=1.e-13)
    np.testing.assert_allclose(np.kron(op, op.conj()), np.eye(16), atol=1.e-13)
    np.testing.assert_allclose(sum(S@S for S in mi.S)/4, .75*np.eye(4))


def test_boundary_power():
    assert not ds.branches(2, 2.)[1]["bare_h1_zero_trace"]
    assert ds.branches(2, np.nextafter(2., 0.))[1]["bare_h1_zero_trace"]
    assert all(row["bare_l2"] for row in ds.branches(2, pr.A))
    assert not ds.branches(0, pr.A)[0]["bare_l2"]
    assert all(row["bare_h1_zero_trace"] for row in ds.branches(3, pr.A))
    assert 2.5 < (3*pr.A-1)/2 < 3.5


def generators(j):
    m = np.arange(-j, j+1.)
    up = np.diag(np.sqrt((j-m[:-1])*(j+1+m[:-1])), -1)
    return np.stack([(up+up.T)/2, (up-up.T)/2j, np.diag(m)])


@pytest.mark.parametrize("n", [2, 3, 4])
def test_diagonal_rotation_and_branch_mixing(n):
    j = n/2
    J = generators(j)
    F = np.kron(J, np.eye(2))+np.kron(np.eye(n+1), generators(.5))
    spin = np.kron(np.eye(n+1), generators(.5))
    eigs, basis = np.linalg.eigh(sum(g@g for g in F))
    hi = basis[:, eigs > j*(j+1)]
    lo = basis[:, eigs < j*(j+1)]
    mixed = [2*lo.conj().T@op@hi for op in spin]
    np.testing.assert_allclose(sum(g.conj().T@g for g in mixed), 2*n/(n+1)*np.eye(n+2),
                               atol=2.e-13)
    for branch in ds.branches(n, pr.A):
        f = branch["active_f"]
        total = np.kron(generators(f), np.eye(n+1))+np.kron(np.eye(int(2*f+1)), J)
        spectrum = np.linalg.eigvalsh(sum(g@g for g in total))
        spins = np.sqrt(spectrum+.25)-.5
        assert list(np.unique(np.round(spins, 8))) == branch["point_fixing_spins"]
        assert np.mean(np.isclose(spins, .5)) == pytest.approx(branch["half_fraction_uniform_spectator"])
        assert branch["point_fixing_2pi"] == -1
        assert branch["active_2pi"] == (-1)**(n+1)
