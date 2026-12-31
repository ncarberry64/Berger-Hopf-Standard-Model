"""Use local spinors, field power and conformal Ricci curvature at launch."""
import json
from math import cos, pi, sin
from pathlib import Path

import numpy as np
import pytest

from bhsm.systems import induction_phase as study
from bhsm.systems.parent_excited import J, K, SPIN, rest

ROOT = Path(__file__).resolve().parents[1]/"artifacts/systems"
DATA = [json.loads((ROOT/(name+".json")).read_bytes())
        for name in ("induction", "parent_response", "finite_surface")]
MU = float(DATA[0]["mu0"])
X, Y, Z = SPIN
I = np.eye(2)
LAM = 1/(32*pi*pi)


def gram(point, angle):
    """Return signed local number current, RV-scaled energy and spatial momentum."""
    W = point[0]*I+1j*np.einsum("i,ijk->jk", point[1:], SPIN)
    T = 1j*Z@W
    low, high = (rest(k, MU) for k in K)
    E, F = np.hypot(K, MU)
    inverse = np.kron(J, -J)
    total = np.zeros(8)
    for h in I:
        A = np.kron(low, h)/np.sqrt(2)
        B = np.exp(1j*angle)*np.kron(high, T@h)/np.sqrt(2)
        for sign in (1, -1):
            psi = A+sign*B
            rhs = E*A+sign*F*B
            grad = [sign*np.exp(1j*angle)*np.kron(high, -Z@s@W@h)/np.sqrt(2)
                    -.5j*np.kron(I, s)@psi for s in SPIN]
            if sign < 0:
                psi, rhs = inverse@psi.conj(), -inverse@rhs.conj()
                grad = [inverse@d.conj() for d in grad]
            total[0] += sign*np.vdot(psi, psi).real
            total[4] += sign*np.vdot(psi, rhs).real
            for i, s in enumerate(SPIN):
                velocity = np.kron(X, s)
                total[1+i] += sign*np.vdot(psi, velocity@psi).real
                total[5+i] += sign*(np.vdot(psi, grad[i]).imag+
                                    np.vdot(psi, velocity@rhs).real)/2
    return total


@pytest.mark.parametrize("angle", [-.78, .22, pi/2])
def test_pointwise_signs_and_power(angle):
    row = study.phase(MU, angle)
    for p in (np.array([1., 0., 0., 0.]), np.array([0., 0., 1., 0.]),
              np.array([1., -2., -3., 4.])/np.sqrt(30)):
        u, t = p[0], -p[3]
        cross = np.cross([0, 0, 1], p[1:])
        axis = np.array([0., 0., u])
        actual = gram(p, angle)
        np.testing.assert_allclose(actual[:4], np.r_[4*row["charge_moment"]*t,
                                   row["current_on_v"]*(axis-cross)], atol=2.e-14)
        np.testing.assert_allclose(actual[4:], np.r_[2*sum(np.hypot(K, MU)), 0, 0, 0], atol=2.e-14)
        electric = 4*LAM*row["charge_moment"]*(axis+cross)/3
        assert electric@actual[1:4] == pytest.approx(row["matter_power_mean"]
                   +row["matter_power_Q"]*(t*t-.25)+row["matter_power_U"]*(u*u-.25), abs=1.e-14)


def test_geometric_scalar_response_by_trace_and_divergence():
    row = study.phase(MU, .64)
    C = -row["field_energy_Q"]
    A, B = row["B_rate_Hess_Q_over_gamma"], row["B_rate_Q_identity_over_gamma"]
    for t in (0., .4, .9, 1.):
        Q = t*t-.25
        g2 = np.diag([1-t*t, 0., 0.])
        hess = 2*(g2-t*t*np.eye(3))
        # First variation of mixed Ricci via the conformal connection difference.
        psi = row["metric_Q_over_gamma"]
        ric = -psi*(hess+(np.trace(hess)+4*Q)*np.eye(3))
        em = C*((.25-t*t)*np.eye(3)-2*(g2-.25*np.eye(3)))
        np.testing.assert_allclose(ric-em, A*hess+B*Q*np.eye(3), atol=1.e-15)
    assert -6*A+B-(-8*A+3*B) == pytest.approx(row["total_momentum_rate_grad_Q"])
    assert 8*row["total_momentum_rate_grad_Q"] == pytest.approx(
        row["total_energy_Q_second_time_derivative"])


def test_phase_reversal_and_curvature():
    report = study.audit(*DATA)
    assert not report["phase_return_established"]
    step = .001
    a, b, c = (study.phase(MU, t) for t in (-step, 0, step))
    for k in ("R_energy", "metric_Q_over_gamma", "charge_acceleration"):
        assert a[k] == c[k]
    for k in ("charge_rate", "current_on_v", "matter_power_mean"):
        assert a[k] == -c[k]
    U = float(DATA[1]["results"]["antipodal"]["R_electric_energy_at_launch"])
    delta = (a["R_Gauss_energy"]-2*b["R_Gauss_energy"]+c["R_Gauss_energy"])/step**2
    assert abs(delta+2*U) < 2.e-9 and b["R_phase_curvature"] < 0
