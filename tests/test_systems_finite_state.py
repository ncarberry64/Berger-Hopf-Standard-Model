"""Independent pointwise, representation and pressure checks on the screened pair."""
import json
from math import pi
from pathlib import Path

import numpy as np
import pytest
from scipy.integrate import quad, solve_ivp

from bhsm.systems.finite_state import audit, pair, readout
from bhsm.systems.flow_winding import moments

ROOT = Path(__file__).resolve().parents[1]/"artifacts/systems"
DATA = [json.loads((ROOT/(s+".json")).read_bytes())
        for s in ("flow_support", "knot_response", "electron")]
MU = float(DATA[0]["results"]["winding"]["controls"]["mu"])
D = -MU/(2*np.hypot(1.5, MU))
I = np.eye(2)
X, Y, Z = np.array([[[0, 1], [1, 0]], [[0, -1j], [1j, 0]], [[1, 0], [0, -1]]])
SPIN = np.array([X, Y, Z])


def mu(t):
    return MU*(1+np.sin(pi*t)**2/8)


@pytest.fixture(scope="module")
def evolution():
    def step(t, U):
        return (-1j*(1.5*X+mu(t)*Z)@U.reshape(2, 2)).reshape(-1)
    sol = solve_ivp(step, (0., 3.), I.astype(complex).reshape(-1), dense_output=True,
                    method="DOP853", rtol=2.e-13, atol=1.e-14)
    assert sol.success
    eigen, vectors = np.linalg.eig(sol.sol(1.).reshape(2, 2))
    i = np.argmax(eigen.imag)
    return lambda t: sol.sol(t).reshape(2, 2)@vectors[:, i], np.angle(eigen[i])


def test_persistent_columns_and_spatial_return(evolution):
    state, angle = evolution
    record = audit(*DATA)
    assert record["relative_winding"] == -1
    for t in np.linspace(0., 2., 65):
        now, later = pair(*state(t), D), pair(*state(t+1), D)
        for h, f, r in zip((1, -1), now, later):
            phase = np.exp(1j*h*angle*np.array([1, -1, 1, -1]))
            np.testing.assert_allclose(r, phase*np.array(f), atol=1.e-11)
        u, v, w, r = np.abs(now[0])
        assert min(v-u, w-r) > MU/25
        assert np.vdot(now[0], now[1]) == pytest.approx(0, abs=1.e-13)
        np.testing.assert_allclose(moments(now[0], 1), moments(now[1], -1), atol=1.e-12)


def test_pressure_work_on_a_breath(evolution):
    state, _ = evolution

    def work(t):
        return readout(*state(t), D, mu(t))["trace"]*pi*np.sin(2*pi*t)/8*(MU/mu(t))**2

    def energy(t):
        return readout(*state(t), D, mu(t))["energy"]*MU/mu(t)

    for t in (.21, .47, 1.):
        assert energy(t)-energy(0) == pytest.approx(-quad(work, 0, t)[0], abs=2.e-12)
    assert energy(1.) == pytest.approx(energy(0.), abs=1.e-13)


def test_local_stress_and_charge_use_unprojected_spinors(evolution):
    state, _ = evolution
    alpha = np.array([np.kron(X, q) for q in SPIN])
    for t in (.18, .55, .92):
        target = readout(*state(t), D, mu(t))
        # Momentum and charge differ for the signed pair. Evaluate separately.
        chi = .75+t
        radial = np.array([2., 3., 4.])/np.sqrt(29.)
        sigma_r = radial@SPIN.reshape(3, 4)
        sigma_r = sigma_r.reshape(2, 2)
        stress, flux, charges = np.zeros((3, 3)), np.zeros(3), np.zeros(4)
        energy = 0
        for h, f, spin in zip((1, -1), pair(*state(t), D), I):
            psi, hpsi = np.zeros((2, 4), complex)
            grad = np.zeros((3, 4), complex)
            for sign, rest in zip((1, -1), (f[::2], f[1::2])):
                u = (np.cos(chi/2)*I+1j*sign*np.sin(chi/2)*sigma_r)@spin
                psi += np.kron(rest, u)
                hpsi += np.kron((1.5*sign*X+mu(t)*Z)@rest, u)
                for j in range(3):
                    grad[j] += 1j*sign*np.kron(rest, SPIN[j]@u)/2
            energy += h*np.vdot(psi, hpsi).real
            charges[0] += h*np.vdot(psi, psi).real
            for i in range(3):
                charges[i+1] += h*np.vdot(psi, alpha[i]@psi).real
                flux[i] += h*(np.vdot(psi, grad[i]).imag+np.vdot(psi, alpha[i]@hpsi).real)/2
                for j in range(3):
                    stress[i, j] += h*np.vdot(psi, alpha[i]@grad[j]).imag
        np.testing.assert_allclose(charges, 0, atol=1.e-13)
        assert energy == pytest.approx(target["energy"], abs=1.e-13)
        np.testing.assert_allclose((stress+stress.T)/2, target["trace"]*np.eye(3)/3, atol=1.e-13)
        axis = np.array([0., 0., 1.])
        k0 = np.cos(chi)*axis+(1-np.cos(chi))*radial*radial[2]
        kphi = np.sin(chi)*np.cross(axis, radial)
        np.testing.assert_allclose(flux, 2*(D*k0+kphi), atol=1.e-13)


def test_relative_phase_slip_rotates_reference_dipole(evolution):
    state, _ = evolution
    slip = .1
    for t in (0., .58, 1.2):
        a, b = state(t)
        first, second = pair(a, b, D)
        moved = np.array(second)*np.exp(1j*slip*np.array([0, 1, 0, 1]))
        L, R = moments(first, 1), moments(moved, -1)
        assert complex(*L[:2]) == pytest.approx(2*np.sqrt(1-D**2)*(a*b).conjugate())
        for i in (0, 2):
            assert complex(*R[i:i+2]) == pytest.approx(np.exp(-1j*slip)*complex(*L[i:i+2]))
        assert R[4:] == pytest.approx(L[4:])
        delta = np.array(L[:2])-R[:2]
        assert delta@delta == pytest.approx(2*(1-np.cos(slip))*readout(a, b, D, mu(t))["dipole_squared"])


def test_half_degree_in_dilute_cap(evolution):
    state, _ = evolution
    a, b = state(.1)
    data = readout(a, b, D, mu(.1))
    radius = data["cap_angle"]
    pairs = np.abs(pair(a, b, D)[0]).reshape(2, 2)

    def integrand(t):
        # Great circle angle of each normalized rest column at distance t
        # from the density minimum. Angles decrease from pi and zero.
        first, second = pairs.T
        col = first-second*np.exp(-1j*t)
        phi = np.angle(col)
        derivative = (1j*second*np.exp(-1j*t)/col).imag
        return -2*np.sin(phi[0]-phi[1])**2*(derivative[0]-derivative[1])/pi

    assert quad(integrand, 0, radius)[0] == pytest.approx(.5, abs=2.e-8)
    assert radius < MU
    weight = np.sqrt(data["dipole_squared"])
    fraction = quad(lambda t: 2/pi*np.sin(t)**2*(1-weight*np.cos(t)), 0, radius)[0]
    assert 0 < fraction < float(audit(*DATA)["occupied_fraction_in_half_degree_cap_below"])
