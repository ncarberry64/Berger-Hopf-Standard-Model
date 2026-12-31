"""Apply the conformal Dirac operator with independent spatial stencils."""
import json
from math import cos, exp, sin, sqrt
from pathlib import Path

import numpy as np
import pytest

from bhsm.systems import recovery_metric as metric
from bhsm.systems.parent_excited import K, SPIN, rest

ROOT = Path(__file__).resolve().parents[1]/"artifacts/systems"
DATA = [json.loads((ROOT/(name+".json")).read_bytes()) for name in
        ("restoration", "induction", "parent_response", "finite_surface")]
MU = float(DATA[1]["mu0"])
I = np.eye(2)
X, _, Z = SPIN


def directional(f, W, axis, h=.003):
    def at(n):
        return f((cos(h*n)*I+1j*sin(h*n)*axis)@W)
    return (at(-2)-8*at(-1)+8*at(1)-at(2))/(12*h)


@pytest.mark.parametrize("gamma", [-.07, 0., .06])
@pytest.mark.parametrize("j", [0, 1])
def test_implicit_zero_with_all_three_frame_derivatives(gamma, j):
    row = metric.node(MU, j, gamma)
    s = row["s_at_launch"]
    low, high = (rest(k, MU) for k in K)
    A, B = sqrt((1+s)/2)*low, sqrt((1-s)/2)*high
    W = 1j*Z

    def initial(w):
        return np.kron(A, I[:, 0])+np.kron(B, (1j*Z@w)[:, 0])

    M, C = metric.geometry(MU, s)

    def psi(w):
        t = (1j*Z@w).trace().real/2
        return -gamma*(M+C*(t*t-.25))

    def hamiltonian(f):
        def apply(w):
            lifted = lambda y: exp(-psi(y)/2)*f(y)
            D = -1.5*lifted(w)
            for axis in SPIN:
                D -= 1j*np.kron(I, axis)@directional(lifted, w, axis)
            return exp(-psi(w)/2)*np.kron(X, I)@D+MU*np.kron(Z, I)@f(w)
        return apply

    H = hamiltonian(initial)
    index = 2*j
    assert abs(initial(W)[index]) < 1e-14
    f_s = A[j]/(2*(1+s))+B[j]/(2*(1-s))
    f_theta = directional(initial, W, Z)[index]
    jac = np.array([[f_s, f_theta.real], [0, f_theta.imag]])
    f_time = -1j*H(W)[index]
    ds, velocity = np.linalg.solve(jac, [-f_time.real, -f_time.imag])
    assert abs(ds) < 1e-10
    assert velocity == pytest.approx(row["angular_rate"], abs=1e-10)
    assert velocity*exp(psi(W)) == pytest.approx(row["proper_speed"], abs=1e-10)
    f_tt = -hamiltonian(H)(W)[index]
    mixed = -1j*directional(H, W, Z)[index]
    f_aa = directional(lambda w: directional(initial, w, Z), W, Z)[index]
    rhs = f_tt+2*velocity*mixed+velocity**2*f_aa
    second, angular = np.linalg.solve(jac, [-rhs.real, -rhs.imag])
    assert abs(angular) < 2e-9
    assert second/2 == pytest.approx(row["quadratic"], abs=2e-9)


def test_constraint_and_linear_variation():
    results = metric.audit(*DATA)
    assert not results["physical_prediction"] and not results["parent_solved"]
    for j in (0, 1):
        row = metric.node(MU, j)
        s = row["s_at_launch"]
        M, C = metric.geometry(MU, s)
        a1, a2 = [rest(k, MU) for k in K]
        e1, e2 = np.hypot(K, MU)
        c = (4*(a1@a2))**2*(1-s*s)/(18*32*np.pi**2)
        for t in (-1, -.25, 0, .5, 1):
            density = 2*((1+s)*e1+(1-s)*e2)+c*(1-t*t)
            assert 12*M-20*C*(t*t-.25) == pytest.approx(2*density, abs=1e-14)
        h = 1e-5
        for field, rate in [("angular_rate", "angular_rate_per_gamma_at_zero"),
                            ("quadratic", "quadratic_per_gamma")]:
            slope = (metric.node(MU, j, h)[field]-metric.node(MU, j, -h)[field])/(2*h)
            assert slope == pytest.approx(row[rate], rel=1e-8)
        assert row["quadratic_per_gamma"] == pytest.approx(
            row["mean_per_gamma"]+row["quadrupole_per_gamma"], abs=1e-14)
    compare = results["lower_edge_balance_gamma_over_time_squared"]
    assert 5.91 < float(compare["static"]) < float(compare["epsilon_1_over_128"]) < 5.93
