"""Independent checks of the moving projected wave and the child that drives it."""
import json
from pathlib import Path

import numpy as np
from scipy.integrate import quad, solve_ivp
from scipy.linalg import expm

from bhsm.systems import circulation_wave as cw

ROOT = Path(__file__).resolve().parents[1]
LAMBDA = 1/(32*np.pi**2)
PAULI = np.array([[[0, 1], [1, 0]], [[0, -1j], [1j, 0]], [[1, 0], [0, -1]]])
T = np.kron(PAULI[2], np.eye(2))
M = np.kron(PAULI[0], np.eye(2))
SPIN = np.array([np.kron(np.eye(2), s) for s in PAULI])
CURRENT = np.array([T@s for s in SPIN])


def saved(key):
    return json.loads((ROOT/"artifacts/systems"/(key+".json")).read_bytes())


def contract(matrix, v):
    return np.einsum("i,ijk->jk", v, matrix)


def mean(matrix, psi):
    return np.einsum("i,kij,j->k", psi.conj(), matrix, psi).real


def test_release_crossing_has_sharp_constant_drive():
    data = cw.drive_limits(LAMBDA, 0.)
    reach = data["release_from_rest_zero_time_upper"]
    def f(s, z):
        return z[1], -4*z[0]+2*LAMBDA
    sol = solve_ivp(f, (0., reach), (1.5, 0.), rtol=1.e-12, atol=1.e-13)
    assert np.all(sol.y[0, :-1] > 0.) and abs(sol.y[0, -1]) < 2.e-10
    assert sol.y[1, -1] < -2.99


def test_resonant_impulse_and_constant_amplitude():
    a = 1.5
    data = cw.drive_limits(LAMBDA, 0.)
    omega = data["minimum_constant_amplitude_rate"]
    assert abs(a*(4-omega**2)/LAMBDA-2) < 1.e-6
    assert a*a*omega/LAMBDA > data["minimum_midpoint_angular_momentum"]
    # Resonant co-rotation saturates the projection inequality over each half-period.
    for t in (np.pi/2, np.pi, 2*np.pi):
        def projection(i):
            return quad(lambda s: LAMBDA*np.sin(2*(t-s))*2*np.array(
                [np.cos(2*s), np.sin(2*s)])[i]/2, 0., t)[0]
        def derivative(i):
            return quad(lambda s: LAMBDA*np.cos(2*(t-s))*2*np.array(
                [np.cos(2*s), np.sin(2*s)])[i], 0., t)[0]
        a0 = np.array([projection(i) for i in range(2)])
        p0 = np.array([derivative(i) for i in range(2)])
        np.testing.assert_allclose(p0, 2*np.array([-a0[1], a0[0]]), atol=1.e-12)
        assert abs(4*np.linalg.norm(a0)-2*LAMBDA*t) < 1.e-12


def test_rotating_reference_from_spinor_and_retarded_convolution():
    initial = np.ones(4)/2
    generator = 1.5*(T-CURRENT[0])-SPIN[2]
    for t in (0., .5, cw.TURN, np.pi/2, np.pi, 2*np.pi):
        j, weight, a, p = cw.leading(t, LAMBDA)
        psi = expm(-1j*t*SPIN[2])@expm(-1j*t*generator)@initial
        direction = np.array([np.cos(2*t), np.sin(2*t), 0.])
        np.testing.assert_allclose(mean(CURRENT, psi), [0., 0., j], atol=1.e-12)
        assert abs((1+mean(SPIN, psi)@direction)/2-weight) < 1.e-12
        def drive(s):
            return LAMBDA*mean(CURRENT, expm(-1j*s*generator)@initial)[2]
        assert abs(a-quad(lambda s: drive(s)*np.sin(2*(t-s))/2, 0., t)[0]) < 1.e-12
        assert abs(p-quad(lambda s: drive(s)*np.cos(2*(t-s)), 0., t)[0]) < 1.e-12


def test_live_uniform_feedback_agrees_with_bounds():
    # Independent homogeneous subproblem with a massive particle and uniform compensation.
    mu = float(saved("electron")["results"]["hopf"]["local_static"]["mR"])
    def rhs(t, z):
        a, p, psi = z[:3].real, z[3:6].real, z[6:]
        return np.r_[p, -4*a+LAMBDA*mean(CURRENT, psi),
                     -1j*(1.5*T+mu*M-contract(CURRENT, a))@psi]
    z0 = np.array([1.5, 0., 0., 0., 3., 0., .5, .5, .5, .5], dtype=complex)
    t = np.sort(np.r_[np.linspace(0., 2*np.pi, 81), cw.TURN])
    sol = solve_ivp(rhs, (0., 2*np.pi), z0, method="DOP853", t_eval=t,
                    rtol=1.e-12, atol=1.e-14)
    assert sol.success
    limits = cw.release(LAMBDA, .9375)
    for s, state in zip(t, sol.y.T):
        a, p, psi = state[:3].real, state[3:6].real, state[6:]
        current = mean(CURRENT, psi)
        j = cw.leading(s, LAMBDA)[0]
        assert np.linalg.norm(current-[0., 0., j]) < limits["projected_current_error_upper"]
        stress = ((p@p+4*a@a)*np.eye(3)/2-np.outer(p, p)-4*np.outer(a, a))/LAMBDA
        ref = np.diag([0., 0., 9/LAMBDA])
        assert np.linalg.norm(stress-ref, 2) < limits["stress_error_upper"]
        energy = (p@p+4*a@a)/(2*LAMBDA)+(psi.conj()@(mu*M+1.5*T)@psi).real-a@current
        assert abs(energy-(9/LAMBDA+mu)) < 1.e-8
        if s == cw.TURN:
            spin = (1+mean(SPIN, psi)@a/np.linalg.norm(a))/2
            assert limits["peak_spin_lower"] < spin < limits["peak_spin_upper"]
            assert a[2] >= limits["peak_axial_potential_lower"]
    assert sol.y[2, -1].real < limits["final_axial_potential_upper"] < 0.


def test_integer_bound_against_unrounded_continuous_rates():
    c = np.pi/np.sqrt(6)
    def derivative(t, z):
        y, h, d, f, j = z
        q = LAMBDA*(2+c*y)
        return [2*(c*.046+.00499)*y+.093+(1+4*c*y)*(4*q*y/3+1.5*h),
                2*LAMBDA*(1+c*y)*y, .000892+q*d/3+.5*f, q*d, LAMBDA*(2+4*c*y)*y]
    sol = solve_ivp(derivative, (0., 6.284), np.zeros(5), t_eval=[.872, 6.284],
                    rtol=1.e-12, atol=1.e-15)
    fine = cw.enclose()
    assert np.all(sol.y.T < fine)
    assert np.all(fine < cw.enclose(2048))
    assert fine[1, 2] < .00582


def test_saved_inputs_same_conventions():
    result = cw.audit(saved("electron"), saved("binding"), saved("mixed_flow"))
    assert 146 < result["budget"]["formation_cycles_lower"] < 147
    assert .9316 < result["release"]["cycle_charge_lower"] < .9317
    assert result["release"]["pointwise_incident_projection_lower"] > 2.8
    assert not result["physical_prediction"]
