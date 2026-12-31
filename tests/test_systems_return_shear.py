"""Independent tensor projections, convolution, covariant fields and work."""
import json
from pathlib import Path

import numpy as np
import pytest
from scipy.integrate import quad_vec, solve_ivp
from scipy.linalg import expm

from bhsm.systems import mixed_induction as m
from bhsm.systems import return_shear as sh

ROOT = Path(__file__).resolve().parents[1]
MIXED = json.loads((ROOT/"artifacts/systems/mixed_flow.json").read_text(encoding="utf8"))
PRIOR = MIXED["results"]["induction"]
MU, N = float(PRIOR["mR"]), 2*np.pi**2*float(PRIOR["stiffness"])


@pytest.fixture(scope="module", params=(.01, -.01))
def history(request):
    return request.param, sh.solve(MU, N, request.param)


def test_periodic_solution_and_stress():
    q, a, p, omega = m.orbit(MU, N)
    for t in np.linspace(0., 6., 7):
        u = np.diag(np.exp(-.5j*omega*t*np.diag(m.S[2])))
        rot = expm(t*omega*m.TURN)
        _, _, _, _, stress = m.accounts(u@q@u.conj().T, rot@a, rot@p, MU, N)
        press, x, v = sh.baseline(t, omega, a[0], N)
        np.testing.assert_allclose(sh.tensor(press), stress-np.trace(stress)*np.eye(3)/3,
                                   atol=1.e-12)
        accel = -4*omega**2*np.r_[0., x[1:]]
        np.testing.assert_allclose(accel+8*x, press, atol=2.e-14)
        assert abs(np.trace(stress@sh.tensor(v))) < 1.e-14


def test_free_squeeze_standing_load_and_exact_return():
    k = 1.01
    _, a, _, _ = m.orbit(MU, N)
    r = a[0]
    load = np.array([2*N*r*r*(k*k+1/k**2-2), -2*N*r*r*(k*k-1/k**2), 0.])
    for t in np.linspace(0., 1.8, 9):
        c, s = np.cos(2*t), np.sin(2*t)
        actual = sh.driving(r*np.array([k*c, s/k, 0.]), 2*r*np.array([-k*s, c/k, 0.]),
                            np.zeros(3), N)
        np.testing.assert_allclose(actual-sh.baseline(t, 2., r, N)[0], load, atol=1.e-14)
    for phase in (.41, np.pi, 2*np.pi):
        x, v = (1-np.cos(phase))*load/8, np.sin(phase)*load/sh.W
        target = (1-np.cos(phase))*np.trace(sh.tensor(load)@sh.tensor(load))/8
        assert abs(sh.energy(x, v)-target) < 1.e-17


def test_full_stress_convolution_and_work(history):
    eps, (y, r, omega, end) = history
    for t in (1.11, 2.22, end):
        def kernel(s):
            q, a, p = sh.unpack(y(s))
            _, _, _, _, stress = m.accounts(q, a, p, MU, N)
            tf = stress-np.trace(stress)*np.eye(3)/3
            d = tf-sh.tensor(sh.baseline(s, omega, r, N)[0])
            return np.array([np.sin(sh.W*(t-s))*d/sh.W, np.cos(sh.W*(t-s))*d])

        integrated, err = quad_vec(kernel, 0., t, epsabs=3.e-11)
        assert err < 5.e-10
        z = y(t)
        np.testing.assert_allclose(integrated, [sh.tensor(z[76:79]), sh.tensor(z[79:82])],
                                   atol=2.e-11)
    for t in np.linspace(0., end, 71):
        row = sh.readout(t, y(t), MU, N, r, omega)
        assert max(row["feedback_error"], row["work_error"]) < 8.e-12
    at_end = sh.readout(end, y(end), MU, N, r, omega)
    assert eps*at_end["magnetic_slope"] < 0 < eps*at_end["electric_slope"]
    assert eps*at_end["angle_slope"] > 0


def test_feedback_against_metric_finite_difference(history):
    """Replay the *change* in shear at ±step with two independent spinors."""
    eps, (y, r, omega, _) = history
    end = 2.31
    q, a, p = sh.unpack(y(0.))
    _, u = np.linalg.eigh(q)

    def run(step):
        def metric(t):
            b = step*sh.tensor(y(t)[76:79])
            return expm(-b), expm(2*b)

        def rhs(t, z):
            v, w, aa, pp = z[:4], z[4:8], z[8:11].real, z[11:].real
            inv, g = metric(t)
            h = m.energy_operator(inv@aa, MU)
            j = np.array([(np.vdot(w, op@w)-np.vdot(v, op@v)).real for op in m.Q])
            return np.r_[-1j*h@v, -1j*h@w, g@pp, -4*g@aa+inv@j/N]

        sol = solve_ivp(rhs, (0., end), np.r_[u[:, -1], u[:, 0], a, p],
                        rtol=2.e-12, atol=3.e-14, method="DOP853")
        assert sol.success
        z = sol.y[:, -1]
        _, g = metric(end)
        a1, p1 = z[8:11].real, z[11:].real
        b, e = np.sqrt(a1@g@a1), np.sqrt(p1@g@p1)
        return np.array([b/r, e/(omega*r), np.arcsin(a1@g@p1/(b*e))])

    step = .0001
    row = sh.readout(end, y(end), MU, N, r, omega)
    np.testing.assert_allclose((run(step)-run(-step))/(2*step),
                               [row[k+"_slope"] for k in ("magnetic", "electric", "angle")],
                               atol=1.e-8)


def test_first_exchange_and_refinement(history):
    eps, (y, r, omega, end) = history
    dense, *_ = sh.solve(MU, N, eps, tol=2.e-12)
    for t in (1.11, 2.22, end):
        np.testing.assert_allclose(dense(t), y(t), atol=2.e-10, rtol=0.)
    trial = sh.trial(MU, N, eps, PRIOR)
    assert 1.99 < trial["first_peak"]["differential"] < 2.01
    assert 0 < trial["first_low"]["differential"] < .00006
    assert eps*trial["first_low"]["net"] > 0
    assert trial["first_peak_axial_share"] < 4.e-5
    for when in ("first_peak", "first_low", "six_turns"):
        record = trial[when]
        assert abs(record["net"]-record["moving_baseline"]-record["live_minus_replayed"]) < 2.e-8
