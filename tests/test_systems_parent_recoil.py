"""Full spin and rest matrices, including states outside the axial columns."""
import json
from pathlib import Path

import numpy as np
import pytest
from scipy.integrate import solve_ivp
from scipy.linalg import expm

from bhsm.systems.parent_recoil import audit, charges, quartet, doubled_bound, Q

ROOT = Path(__file__).resolve().parents[1]/"artifacts/systems"
DATA = [json.loads((ROOT/f"{name}.json").read_bytes())
        for name in ("finite_surface", "flow_support", "knot_response")]
I = np.eye(2)
X, Y, Z = S = np.array([[[0, 1], [1, 0]], [[0, -1j], [1j, 0]], [[1, 0], [0, -1]]])
D = float(DATA[0]["results"]["screened"]["d"])
MU = float(DATA[0]["results"]["screened"]["mu0"])


def components(leg):
    _, spin, z = leg
    return [np.outer(I[int(spin < 0)], z[i::2]) for i in range(2)]


def local(A, B, W, mu):
    """V times local charge/current and RV times energy/momentum/pressure."""
    plus, minus = A, W@B
    psi = plus+minus
    moment = plus-minus
    hpsi = 1.5*moment@X+mu*psi@Z
    current = [np.vdot(psi, s@psi@X).real for s in S]
    flux = [.25*np.vdot(psi, s@moment).real+.5*np.vdot(psi, s@hpsi@X).real for s in S]
    stress = np.array([[np.vdot(psi, si@sj@moment@X).real/2 for sj in S] for si in S])
    return np.r_[np.vdot(psi, psi).real, current, np.vdot(psi, hpsi).real,
                 flux, ((stress+stress.T)/2).ravel()]


@pytest.mark.parametrize("offset", [0., .0001])
def test_four_leg_density_matrix_and_all_killing_charges(offset):
    record = audit(*DATA)
    assert not record["single"]["all_six_charges_vanish"]
    assert not record["double"]["pressure_balanced"]
    a = np.sqrt(.5+D)
    b = -np.sqrt(.5-D)*np.exp(.32j)
    legs = quartet(a, b, D, offset)
    fields = [components(x) for x in legs]
    rows = np.array(fields).reshape(4, 8)
    np.testing.assert_allclose(rows@rows.conj().T, np.eye(4), atol=1.e-14)
    for select in ([0, 2], [1, 3]):
        # Both the final and initial occupation matrices are Pauli admissible.
        projector = rows[select].conj().T@rows[select]
        np.testing.assert_allclose(projector@projector, projector, atol=1.e-14)
    for sector in (0, 1):
        density = sum(leg[0]*M[sector]@M[sector].conj().T
                      for leg, M in zip(legs, fields, strict=True))
        np.testing.assert_allclose([np.trace(s@density) for s in S], 0, atol=1.e-14)
    np.testing.assert_allclose(charges(legs[:2]), [1., D], atol=1.e-14)
    np.testing.assert_allclose(charges(legs), [0., 0.], atol=1.e-14)
    signed = []
    x = 2*(a.conjugate()*b).real
    z = abs(a)**2-abs(b)**2
    for W in [I, *(1j*S), expm(.45j*(Z+Y))]:
        values = sum(w[0]*local(A, B, W, MU) for w, (A, B) in zip(legs, fields, strict=True))
        signed.append(values[0])
        if not offset:
            np.testing.assert_allclose(values[:8], [0]*4+[4*D*(1.5*x+MU*z)]+[0]*3, atol=1.e-13)
            np.testing.assert_allclose(values[8:].reshape(3, 3), 2*D*x*np.eye(3), atol=1.e-13)
    assert np.linalg.norm(signed[:4]) == pytest.approx(
        2*np.sqrt((1-D*D)*(1-z*z))*np.sin(offset/2), abs=1.e-14)


def test_transverse_reconstruction_and_inertia():
    rng = np.random.default_rng(18)
    for sign in (-1, 1):
        H = sign*1.5*X+MU*Z
        comm = lambda o: 1j*(H@o-o@H)
        jet = np.array([X, comm(X), comm(comm(X))])
        matrix = np.einsum("ijk,lkj->il", jet, S).real/2
        assert np.linalg.det(matrix) == pytest.approx(-sign*12*MU**2)
        a, b = rng.normal(size=(2, 4))+1j*rng.normal(size=(2, 4))
        Dsig = np.outer(a, a.conj())-np.outer(b, b.conj())
        # The invisible sector after all 12 constraints has double eigenvalues.
        residue = Dsig.copy()
        for rest in (I, *S):
            for spin in S:
                probe = np.kron(rest, spin)
                residue -= np.trace(Dsig@probe)*probe/4
        e = np.linalg.eigvalsh(residue)
        np.testing.assert_allclose(e[::2], e[1::2], atol=1.e-13)
        assert np.linalg.eigvalsh(Dsig)[1:3] == pytest.approx([0, 0], abs=1.e-13)


def test_zero_charge_and_zero_momentum_with_nodes():
    # A and B are maximally entangled. Omitting the node condition gives
    # a false obstruction to *all* one-pair screened data.
    for t in (.0, .3, 1.):
        A = expm(-1j*t*(1.5*X+MU*Z))/2
        B = 1j*expm(-1j*t*(-1.5*X+MU*Z))/2
        for W in [I, *(1j*S), expm(.4j*(X+Z))]:
            diff = local(A, B, W, MU)-local(A, -B, W, MU)
            np.testing.assert_allclose(diff[:4], 0, atol=1.e-13)
        for i in range(2):
            def completion(z):
                return np.column_stack([z, -1j*Y@z.conj()])
            W = completion(-2*A[:, i])@completion(2*B[:, i]).conj().T
            assert np.linalg.det(W) == pytest.approx(1)
            np.testing.assert_allclose((A+W@B)[:, i], 0, atol=1.e-13)


def test_unscreened_envelope_and_failure_outside_interval():
    a, b, c, top = map(float, doubled_bound(8, Q(1, 10000), Q(3, 50)))
    y = solve_ivp(lambda _, e: [a+b*e[0]+c*e[1], e[0]], (0, 8), [0., 0.],
                  atol=1.e-16, rtol=1.e-12)
    assert y.success and y.y[0, -1] == pytest.approx(top, abs=1.e-14)
    assert top < 6.e-6
    with pytest.raises(ValueError, match="four-leg error"):
        doubled_bound(9, Q(1, 10000), Q(3, 50))
