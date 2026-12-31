"""Independent projections, local sources and the initial metric correction."""
import json
from pathlib import Path

import numpy as np
import pytest
from scipy.special import roots_chebyu

from bhsm.systems import parent_antipode as ap
from bhsm.systems import parent_excited as ex
from bhsm.systems import parent_slip

FINITE = json.loads((Path(__file__).resolve().parents[1]/
                     "artifacts/systems/finite_surface.json").read_bytes())
MU = float(FINITE["results"]["screened"]["mu0"])
X, Y, Z = ex.SPIN
I = np.eye(2)
C = np.kron(1j*Y, -1j*Y)


def test_hole_energy_compression_in_negative_doublets():
    for m in (MU, .7):
        E = np.repeat(np.hypot(ex.K, m), 2)
        moment = np.zeros((4, 4), complex)
        for pt in np.vstack([np.eye(4), -np.eye(4)]):
            basis = np.column_stack([np.kron(ex.rest(k, m), U@spin)
                                     for k, U in zip(ex.K, [I, ex.texture(pt)]) for spin in I])
            neg = C@basis.conj()
            gram = neg.conj().T@neg
            moment -= pt[3]*(E[:, None]+E[None, :])*gram/16
        values, vectors = np.linalg.eigh(moment)
        np.testing.assert_allclose(values, ap.launch(m)["hole_moment_eigenvalues"])
        expected = np.block([[I, -I], [-I, I]])/2
        np.testing.assert_allclose(vectors[:, :2]@vectors[:, :2].conj().T, expected, atol=1.e-14)
        assert values[2] > 0 > values[1]


@pytest.mark.parametrize("mu", [MU, .3])
def test_local_stress_charge_and_momentum(mu):
    data = ap.launch(mu)
    E = np.hypot(ex.K, mu)
    rest = [ex.rest(k, mu) for k in ex.K]
    rng = np.random.default_rng(107)
    for raw in rng.normal(size=(9, 4)):
        pt = raw/np.linalg.norm(raw)
        t = -pt[3]
        W = pt[0]*I+1j*np.einsum("i,ijk->jk", pt[1:], ex.SPIN)
        charge, energy, flux = 0., 0., np.zeros(3)
        for s in I:
            first = np.kron(rest[0], s)/np.sqrt(2)
            second = np.kron(rest[1], ex.texture(pt)@s)/np.sqrt(2)
            for sign in (1, -1):
                psi = first+sign*second
                hpsi = E[0]*first+sign*E[1]*second
                grad = [sign*np.kron(rest[1], -Z@sig@W@s)/np.sqrt(2)
                        -.5j*np.kron(I, sig)@psi for sig in ex.SPIN]
                if sign < 0:
                    psi, hpsi = C@psi.conj(), -C@hpsi.conj()
                    grad = [C@v.conj() for v in grad]
                charge += sign*np.vdot(psi, psi).real
                energy += sign*np.vdot(psi, hpsi).real
                for j, v in enumerate(grad):
                    flux[j] += sign*(np.vdot(psi, v).imag
                                     + np.vdot(psi, np.kron(X, ex.SPIN[j])@hpsi).real)/2
        assert charge == pytest.approx(t*data["charge_coefficient"], abs=1.e-14)
        assert energy == pytest.approx(2*sum(E))
        np.testing.assert_allclose(flux, 0, atol=2.e-15)


def test_reversal_intertwines_local_equations():
    # Antiunitarity reverses the free Hamiltonian and preserves velocities.
    for A, sign in [(np.kron(Z, I), -1), *[(np.kron(X, s), 1) for s in ex.SPIN]]:
        np.testing.assert_allclose(C@A.conj()@C.T, sign*A)
    # In the Killing frame the spatial covariant derivative commutes with C.
    for s in ex.SPIN:
        A = -.5j*np.kron(I, s)
        np.testing.assert_allclose(C@A.conj()@C.T, A)
    p = np.array([.5]*4)
    np.testing.assert_allclose(ex.texture(-p), -ex.texture(p))


def test_gauss_quadrupole_and_conformal_gravity_response():
    data = ap.launch(MU)
    t, weights = roots_chebyu(16)
    weights *= 2/np.pi
    lam = 1/(32*np.pi**2)
    u = (1-t*t)*(lam*data["charge_coefficient"]/3)**2/(2*lam)
    assert weights@u == pytest.approx(data["electric_cost"])
    assert weights@(u*(t*t-.25)) == pytest.approx(data["quadrupole_moment"])
    psi0, psi2 = data["conformal_coefficients"]
    psi = psi0+psi2*(t*t-.25)
    lap = (1-t*t)*2*psi2-3*t*2*t*psi2
    np.testing.assert_allclose(-12*psi-4*lap, 2*(2*sum(np.hypot(ex.K, MU))+u),
                               rtol=1e-14)


def test_separate_transport_window_and_no_physical_promotion():
    state = ex.audit(FINITE, parent_slip.audit(FINITE))
    a = ap.audit(FINITE, state)
    assert a["round_transport_interval_in_periods"] == "1/2000"
    assert a["relative_degree_through_interval"] == -1
    assert not a["transport_on_corrected_metric_established"]
    assert not a["physical_prediction"]
