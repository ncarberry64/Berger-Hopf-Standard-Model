"""Nonlinear constraint, local rest blocks and charge balance in one state."""
import json
from pathlib import Path

import mpmath as mp
import numpy as np
import pytest
from scipy.integrate import solve_bvp

from bhsm.systems import recovery_joint as study
from bhsm.systems import recovery_scalar as scalar

BASE = Path(__file__).resolve().parents[1]/"artifacts/systems"
INPUTS = [json.loads((BASE/(k+".json")).read_bytes())
          for k in ("restoration", "induction", "parent_response", "finite_surface", "baseline")]
MU = float(INPUTS[1]["mu0"])
W = scalar.inertia(MU, INPUTS[-1])


@pytest.mark.parametrize("s,gamma", [(0., 2.e-10), (.00005, 5.e-6), (-.00005, 1.e-8)])
def test_constraint_by_independent_radial_boundary_value_problem(s, gamma):
    # f=(u-1)/gamma. Enforce regularity at zero using scipy's singular term
    # and vanishing derivative at the equator by reflection.
    row = scalar.launch(MU, s, W)
    mass = 4*MU*row["z"]
    def ode(theta, y):
        f, df = y
        u = 1+gamma*f
        e = (row["matter_energy"]-mass+4/3*row["longitudinal"]*np.sin(theta)**2)/u**3
        e += mass/u+row["scalar_kinetic"]/u**7
        ratio = f*(u**4+u**3+u**2+u)
        smooth = np.zeros_like(theta)
        positive = theta > 0
        t = theta[positive]
        smooth[positive] = 2*(1/t-1/np.tan(t))
        return np.array([df, smooth*df-(6*ratio+2*e)/8])
    grid = np.linspace(0, np.pi/2, 41)
    sol = solve_bvp(ode, lambda left, right: np.array([left[1], right[1]]),
                    grid, np.array([-.67*np.ones_like(grid), np.zeros_like(grid)]),
                    S=np.diag([0., -2.]), tol=2.e-10)
    assert sol.success
    f, f2 = study.conformal(MU, s, W, gamma)
    assert f == pytest.approx(sol.y[0, 0], abs=5.e-11)
    assert f2 == pytest.approx(sol.sol(0, 1)[1], abs=5.e-10)
    # The scalar momentum is uniform per coordinate volume, not per proper volume.
    u = 1+gamma*sol.y[0]
    velocity = row["phase_rate"]/u**6
    np.testing.assert_allclose(W*u**6*velocity, row["momentum"], rtol=5.e-15)


@pytest.mark.parametrize("j", [0, 1])
def test_quadratic_zero_by_direct_evolution_of_both_rest_vectors(j):
    # Exponentiate the two initial local rest Hamiltonians, evaluate the
    # spin projection of the half-density gradient term and solve for the
    # missing initial weight. No nearly cancelling double-precision squares.
    with mp.workdps(64):
        mu = mp.mpf(str(MU))
        signs = (1, -1)
        energies = [mp.sqrt(k*k+mu*mu) for k in [mp.mpf("1.5"), mp.mpf("2.5")]]
        vectors = [mp.matrix([sign*mp.sqrt((1+sign*mu/e)/2) for sign in signs]) for e in energies]
        s = (vectors[1][j]**2-vectors[0][j]**2)/(vectors[1][j]**2+vectors[0][j]**2)
        X = mp.matrix([[0, 1], [1, 0]])
        Z = mp.diag([1, -1])
        tau = mp.mpf("1e-19")
        for gamma in (0., 5.e-11, 2.e-10, 5.e-6):
            for cos_angle in (0., .4, 1.):
                w = 2*cos_angle**2-1
                row = study.curvature(MU, j, W, gamma, w)
                u = 1+mp.mpf(row["pole_u_minus_one"])
                a2 = -2*mp.mpf(row["pole_u_second"])/u**3
                nu = mp.mpf(row["aligned_frequency_offset"])
                evolved = []
                for i, v in enumerate(vectors):
                    H = (nu-(mp.mpf("1.5")+i)/u**2)*X+mu*Z
                    evolved.append(mp.expm(-1j*H*tau)*v -
                                   tau**2*a2*row["angular_speed"]*w*(X*v)/2)
                p, q = [abs(value[j])**2 for value in evolved]
                slope = ((q-p)/(p+q)-s)/tau**2
                assert float(slope) == pytest.approx(row["critical_s_second_order"], rel=2.e-9, abs=2.e-23)
                if gamma == 0:
                    assert float(slope) == pytest.approx(
                        scalar.edge(MU, j, W)["aligned_s_second_order"], rel=1.e-8)


def test_untruncated_bounds_and_opposite_regimes():
    report = study.audit(*INPUTS)
    assert report["continuum"]["outward_gamma_range_closed"] == ["2e-10", "5e-6"]
    for g in (2.e-10, 1.e-8, 5.e-6):
        for z in np.linspace(-1, 1, 9):
            for j in (0, 1):
                shift = study.curvature(MU, j, W, g, z)["critical_s_second_order"]
                assert (2*j-1)*shift > .00024*g
    assert study.curvature(MU, 1, W, 5.e-11)["critical_s_second_order"] < -2.e-14
    assert report["explicit_duration_for_entire_open_weight_window"] is None
    assert not report["physical_prediction"]
