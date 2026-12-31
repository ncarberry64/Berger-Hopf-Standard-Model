"""Free Maxwell comparison, total observables and the comparison envelopes."""
from math import pi, sin, cos
from pathlib import Path
import json

import numpy as np
import pytest
from scipy.integrate import solve_ivp

from bhsm.systems import cycle_return as q
from bhsm.systems import parent_excited as ex


BASE = Path(__file__).resolve().parents[1]/"artifacts/systems"
RECORDS = [json.loads((BASE/(name+".json")).read_bytes()) for name in
           ("recovery", "restoration", "induction", "parent_response", "finite_surface")]
MU = float(RECORDS[2]["mu0"])


def test_density_and_current_by_spatial_quadrature():
    X = ex.SPIN[0]
    E = np.hypot(ex.K, MU)
    for s in (0., -.00006, .00004):
        r = np.sqrt(1-s*s)
        low, high = [ex.rest(k, MU) for k in ex.K]
        d = r*(low@high)
        for time in (0., 1., pi, 6.18, 6.4):
            modes = [np.sqrt(1+s)*np.exp(-1j*E[0]*time)*low,
                     np.sqrt(1-s)*np.exp(-1j*E[1]*time)*high]
            D, J = 0., 0.
            for p in np.vstack([np.eye(4), -np.eye(4)]):
                t, v = -p[3], np.array([p[2], -p[1], p[0]])
                direction = np.kron(X, np.einsum("i,ijk->jk", v, ex.SPIN))
                modes4 = (ex.columns(modes, ex.texture(p))[0],
                          ex.columns(modes, ex.texture(-p))[1])
                for sign, psi in zip((1, -1), modes4):
                    f = psi.reshape(4, 2)
                    D += sign*t*np.vdot(f, f).real/8
                    J += sign*np.vdot(f, direction@f).real/24
            angle = time*(E[1]-E[0])
            assert D == pytest.approx(d*cos(angle), abs=2.e-14)
            assert J == pytest.approx(-d*(E[1]-E[0])*sin(angle), abs=2.e-14)


def test_transverse_harmonic_and_frequency():
    # Invariant rotations obtained by differentiating W along i sigma_i W.
    I = np.eye(2)
    B = [I, *(1j*m for m in ex.SPIN)]
    rot = np.array([[[np.trace(a.conj().T@b@c).real/2 for c in B]
                     for a in B] for b in B[1:]])
    v = np.eye(4)[[2, 1, 0]]*np.array([1, -1, 1])[:, None]
    g = -rot[:, 3]
    w = v-g/3
    assert np.linalg.norm(np.einsum("ijk,ij->k", rot, w)) < 1.e-14
    curl = np.array([w[k]@rot[j]-w[j]@rot[k]-2*w[i]
                     for i, j, k in ((0, 1, 2), (1, 2, 0), (2, 0, 1))])
    np.testing.assert_allclose(curl, -3*w)
    assert np.sum(w*w)/4 == pytest.approx(2/3)
    tau = np.linspace(0, 6.4, 32)
    for omega in (1., .91):
        sol = solve_ivp(lambda t, y: [y[1], -9*y[0]-omega*sin(omega*t)],
                        [0, 6.4], [0., 0.], t_eval=tau, rtol=1.e-11, atol=1.e-13)
        expected = -omega*(np.sin(omega*tau)-omega*np.sin(3*tau)/3)/(9-omega**2)
        np.testing.assert_allclose(sol.y[0], expected, atol=1.e-10)


def test_direct_upper_system_below_box_sums():
    solution = solve_ivp(lambda t, v: np.array(q.majorant(*v), float),
                         [0, 6.4], np.zeros(4), t_eval=[1, 2, 3, 4, 5, 6, 6.4],
                         rtol=1.e-11, atol=1.e-14)
    assert np.all(solution.y.T < np.array(q.propagate(), dtype=float))
    assert np.all(solution.y > 0.)


def test_scope_and_integer_return():
    study = q.audit(*RECORDS)
    assert study["no_exact_comoving_pattern_return_through"] == "6.18"
    assert study["nonzero_current_at_prescribed_periods"] == list(range(1, 7))
    assert not any(study[k] for k in ("relative_recovery_excluded", "actual_parent_budgets_proved",
                                      "winding_established_by_moments", "physical_prediction"))
