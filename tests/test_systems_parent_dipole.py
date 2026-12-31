"""First moments from the local stress, independently of the moment formulas."""
import json
from math import pi
from pathlib import Path

import numpy as np
import pytest

from bhsm.systems import parent_dipole as dipole
from bhsm.systems import parent_excited as excited
from bhsm.systems import parent_slip

FINITE = json.loads((Path(__file__).resolve().parents[1]/
                     "artifacts/systems/finite_surface.json").read_bytes())
MU = float(FINITE["results"]["screened"]["mu0"])
X, Y, Z = excited.SPIN
I = np.eye(2)


def projected(tau, delta, mu):
    """The signed eight axis points integrate every cubic on the unit S3."""
    k = np.array([1.5, 2.5])
    E = np.hypot(k, mu)
    rest = np.array([excited.rest(j, mu) for j in k])*np.exp(-1j*E*tau)[:, None]
    D, P, electro = np.zeros((3, 4))
    for point in np.vstack([np.eye(4), -np.eye(4)]):
        u, r = point[0], point[1:]
        W = u*I+1j*np.einsum("i,ijk->jk", r, excited.SPIN)
        T = 1j*Z@W
        # e_j W = i sigma_j W. Use the frame connection on both spin columns.
        g = np.array([[np.trace(1j*s@W).real/2 for s in excited.SPIN],
                      *[[np.trace(q@s@W).real/2 for s in excited.SPIN] for q in excited.SPIN]])
        np.testing.assert_allclose(g@g.T, np.eye(4)-np.outer(point, point), atol=1.e-14)
        energy, flux = 0., np.zeros(3)
        for h, spin in zip((1, -1), I):
            first = np.kron(rest[0], spin)/np.sqrt(2)
            second = np.kron(rest[1], T@spin)/np.sqrt(2)
            derivative = np.array([np.kron(rest[1], -Z@s@W@spin)/np.sqrt(2)
                                   for s in excited.SPIN])
            for sign in (1, -1):
                offset = np.exp(-1j*delta) if h == 1 and sign == -1 else 1.
                psi = first+offset*second
                hpsi = E[0]*first+E[1]*offset*second
                grad = [offset*v-.5j*np.kron(I, s)@psi
                        for s, v in zip(excited.SPIN, derivative)]
                if sign < 0:
                    reverse = np.kron(1j*Y, -1j*Y)
                    psi, hpsi = reverse@psi.conj(), -reverse@hpsi.conj()
                    grad = [reverse@v.conj() for v in grad]
                energy += sign*np.vdot(psi, hpsi).real
                for i, v in enumerate(grad):
                    flux[i] += sign*(np.vdot(psi, v).imag
                                     + np.vdot(psi, np.kron(X, excited.SPIN[i])@hpsi).real)/2
        D += point*energy/8
        P += g@flux/8
        # At launch solve Gauss in the first harmonic. An overall normalization
        # cannot affect the vanishing of the four first moments of field energy.
        field = (1-np.cos(delta))*g[3]+np.sin(delta)*g[0]
        electro += point*(field@field)/8
    np.testing.assert_allclose(electro, 0, atol=1.e-15)
    np.testing.assert_allclose([D[1:3], P[1:3]], 0, atol=1.e-14)
    return np.array([[-D[3], D[0]], [-P[3], P[0]]])


@pytest.mark.parametrize("delta", [0., 1.e-4, .55])
def test_slipped_launch(delta):
    for mu in (MU, .7):
        expected = np.array(dipole.launch(mu, delta))
        np.testing.assert_allclose(projected(0, delta, mu), expected, atol=2.e-15)
        total, overlap, _ = dipole.scales(mu)
        assert np.linalg.det(expected) == pytest.approx(
            -total*overlap**2*np.sin(delta/2)**2/4, rel=1.e-13, abs=1.e-18)


def test_static_and_projected_energy_transfer():
    for tau in (.41, 1.2, pi):
        D, P = dipole.static(MU, tau)
        np.testing.assert_allclose(projected(tau, 0, MU), [D, P], atol=1.e-14)
        step = 1.e-5
        rate = (dipole.static(MU, tau+step)[0][0]-dipole.static(MU, tau-step)[0][0])/(2*step)
        assert rate == pytest.approx(P[0], abs=2.e-10)


def test_hamiltonian_momentum_and_slicing_signs():
    for H in (0., -.3, .7):
        R, coupling, enthalpy = 1.9, .4, 1.1
        # A pure trace perturbation delta K^i_j=f delta^i_j and a time shift f
        # both obey the same compatibility test. Integral f^2 / V = 1/4.
        integrated_gradient_squared = 3/(4*R*R)
        D = -6*H*R/(4*coupling)
        P = -2*R*R*integrated_gradient_squared/coupling
        assert D == pytest.approx(H*R*P)
        D -= 3*H*R*enthalpy/4
        P -= R*R*enthalpy*integrated_gradient_squared
        assert D == pytest.approx(H*R*P)
    state = excited.audit(FINITE, parent_slip.audit(FINITE))
    result = dipole.audit(FINITE, state)
    assert not result["homogeneous_reaction_sufficient"]
