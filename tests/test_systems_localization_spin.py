"""Separated packets, spin under point-fixing rotations and initial current."""
import json
from math import comb
from pathlib import Path

import numpy as np
import pytest
from scipy.special import beta, betaincc

from bhsm.systems import axial_response as ar, localization_spin as ls
from bhsm.systems import mixed_induction as mi, renewal_profile as pr, return_contact as rc


@pytest.fixture(scope="module")
def data():
    folder = Path(__file__).resolve().parents[1]/"artifacts"/"systems"

    def saved(name):
        return json.loads((folder/(name+".json")).read_bytes())

    old, r, *_ = ar.inputs(*(saved(name) for name in
                            ("parent_return", "mixed_flow", "slice_path", "coupled")))
    sol = pr.form(old, r, n=40, order=288, shapes=28)
    return ls.audit(saved("differential"), sol), sol


@pytest.mark.parametrize("c", [0., .5])
def test_haar_moments(c):
    # Incomplete beta integrals of t^k on the positive cap.
    def moment(power, k):
        def term(j):
            a = (k+j+1)/2
            return comb(power, j)*(-c)**(power-j)*beta(a, 1.5)*betaincc(a, 1.5, c*c)/np.pi
        return sum(map(term, range(power+1)))

    norm, mean, second, grad, low = ls.moments(c)
    total = moment(4, 0)
    target = [total, moment(4, 1)/total, moment(4, 2)/total,
              4*(moment(2, 0)-moment(2, 2))/(3*total)]
    np.testing.assert_allclose([norm, mean, second, grad], target, rtol=1.e-11)
    raw = np.array([moment(2, 0), 2*moment(2, 1), 4*moment(2, 2)-moment(2, 0)])
    np.testing.assert_allclose(low, raw**2/total, rtol=1.e-11)


@pytest.mark.parametrize("n", [0, 1, 2, 3])
def test_correlated_orbit_and_spin(data, n):
    report, _ = data
    # A character in j tensor j* corresponds to the identity matrix.
    j, dim = n/2, n+1
    m = np.arange(-j, j+1.)
    up = np.diag(np.sqrt((j-m[:-1])*(j+1+m[:-1])), -1)
    active = [(up+up.T)/2, (up-up.T)/2j, np.diag(m)]
    ident = np.eye(dim)
    orbital = [np.kron(a, ident)-np.kron(ident, a.T) for a in active]
    pauli = [mi.X, mi.Y, mi.Z]
    spin = np.array([1., 2.j])/np.sqrt(5.)
    psi = np.kron(ident.ravel()/np.sqrt(dim), spin)
    total = [np.kron(op, mi.I)+np.kron(np.eye(dim**2), s/2)
             for op, s in zip(orbital, pauli)]
    np.testing.assert_allclose(sum(op@op for op in total)@psi,
                               report["kinematic_single_leg_spin_squared"]*psi, atol=2.e-14)
    d3 = 1.5*np.eye(2*dim**2) + sum(2*np.kron(np.kron(a, ident), s)
                                    for a, s in zip(active, pauli))
    eigs, basis = np.linalg.eigh(d3)
    weights = abs(basis.conj().T@psi)**2
    assert sum(weights[eigs < 0]) == pytest.approx(n/(2*n+2))
    failed = sum(weights[abs(eigs) <= pr.A+.5])
    assert failed == pytest.approx([1., 1., 1/3, 0.][n])
    if n == 2:
        for key in ("added", "removed"):
            p = report[key]["angular_modes_zero_one_two"]
            target = p[0]+p[1]+p[2]*failed
            assert target == pytest.approx(report[key]["failed_separated_leading_powers"], abs=2.e-10)


@pytest.mark.parametrize("key,sign", [("added", 1), ("removed", -1)])
def test_motion_and_spin_texture(data, key, sign):
    report, sol = data
    rec = report[key]
    xi = np.linalg.eigh(rc.unpack(sol.contact.pose)[0])[1][:, -1 if sign == 1 else 0]
    scale = np.array(report["inverse_lengths"])
    # A different angular rule. Six directions integrate quadratic polynomials
    # exactly. All angular integrands below have degree at most two in Im(g).
    u, w = np.polynomial.legendre.leggauss(48)
    end = np.arccos(rec["edge"])
    theta = np.repeat((u+1)*end/2, 6)
    t = sign*np.cos(theta)
    n = np.sin(theta)[:, None]*np.tile(np.vstack([np.eye(3), -np.eye(3)]), (len(u), 1))
    haar = np.repeat(w, 6)*end*np.sin(theta)**2/(6*np.pi)
    raw = sign*t-rec["edge"]
    factor = np.sqrt(haar@raw**4)
    amp = raw**2/factor
    e_amp = -2*sign*raw[:, None]*n/factor
    q_xi = mi.Q@xi
    change = -(e_amp*scale)@q_xi
    parallel = change@xi.conj()
    derivative = 2*amp*parallel.real
    assert abs(haar@derivative) < 1.e-13
    drift = np.array(rec["velocity_in_invariant_frame"])
    np.testing.assert_allclose((haar*derivative)@n, sign*rec["centroid_radius"]*drift,
                               atol=1.e-10)
    orthogonal = change-parallel[:, None]*xi
    rate = np.sqrt(haar@np.sum(abs(orthogonal)**2, axis=1))
    assert rate == pytest.approx(rec["projected"]["orthogonal_spinor_rate"], abs=1.e-9)

    d = drift/np.linalg.norm(drift)
    test = (t[:, None]*d+np.cross(n, d))*scale
    operators = np.einsum("ni,ijk->njk", test, mi.Q)
    norm2 = np.linalg.norm(operators, ord=2, axis=(1, 2))**2
    expected = ((haar*derivative)@(n@d))**2/(4*(haar*amp**2)@norm2)
    assert expected == pytest.approx(rec["projected"]["necessary_mean_infidelity"], abs=1.e-10)
    assert 0 < rec["resolved"]["necessary_mean_infidelity"] < expected
    assert rec["resolved"]["orthogonal_spinor_rate"] > rate

    # Diagonalize at every point before Jensen. For any stationary candidate
    # the subtracted current term has zero integral against that candidate.
    multiplier = ((haar*derivative)@(n@d))/(2*(haar*amp**2)@norm2)
    witness = np.outer(xi, xi.conj())-multiplier*operators
    top = np.linalg.eigvalsh(witness)[:, -1]
    sharper = 1-(haar*amp**2)@top
    bound = rec["projected"]["spectral_infidelity_bound"]
    assert expected < bound < sharper
    assert bound == pytest.approx((1-np.sqrt(1-4*expected))/2, abs=1.e-10)
