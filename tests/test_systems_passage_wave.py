"""Independent checks of the two real quadratures of a free charged wave."""
import json
from pathlib import Path

import numpy as np
import pytest
from scipy.integrate import solve_ivp
from scipy.linalg import eigh

from bhsm.systems import passage_wave as wave


def saved():
    return json.loads((Path(__file__).resolve().parents[1]/"artifacts/systems/weak.json").read_bytes())


def test_canonical_steps_against_full_matrices():
    d, c = wave.radial(8)
    q0 = np.arange(16.).reshape(8, 2)/16
    v0 = q0[::-1].copy()
    h = .013
    inertia = np.array([1., .5, 2.])
    beta = np.array([.25, 1., .3])
    q, v = wave._march(d, c, beta, inertia, q0, v0, h)
    outer = np.outer(c, c)
    p = [a*(np.eye(8)+b*outer)@u for a, b, u in zip(inertia, beta, v)]
    force = [-a*(np.diag(d)+3*b*outer)@x for a, b, x in zip(inertia, beta, q)]
    np.testing.assert_allclose(q[1:]-q[:-1], h*(v[1:]+v[:-1])/2, atol=1.e-13)
    np.testing.assert_allclose(np.diff(p, axis=0), h*(np.array(force[:-1])+force[1:])/2,
                               atol=1.e-11)


def test_geometry_reversal_only_retraces_if_velocity_reversed_too():
    d, c = wave.radial(8)
    rng = np.random.default_rng(7)
    initial = rng.random((2, 8, 2))
    a, b = np.geomspace(1, .6, 50), np.geomspace(.2, .7, 50)
    q, v = wave._march(d, c, b, a, *initial, .01)
    back, reverse = wave._march(d, c, b[::-1], a[::-1], q[-1], -v[-1], .01)
    np.testing.assert_allclose(back[-1], initial[0], atol=1.e-11)
    np.testing.assert_allclose(reverse[-1], -initial[1], atol=1.e-11)
    forward, _ = wave._march(d, c, b[::-1], a[::-1], q[-1], v[-1], .01)
    assert np.linalg.norm(forward[-1]-initial[0]) > .1


def test_direct_ode_against_radial_steps():
    """Solve the two columns independently using a dense, first-order canonical ODE."""
    path = wave.Path.saved(saved(), "tau", .1, order=6)
    plan = wave.schedule(path, saved())
    a, b = plan.stations[0][1], plan.stations[1][1]
    d, c = wave.radial(path.order)
    outer = np.outer(c, c)
    def matrices(t):
        r = np.exp(t/48)
        w = path.beta(a*r)*outer
        return (np.eye(len(c))+w)/r**6, (np.diag(d)+3*w)/r**6
    mass, stiff = matrices(0.)
    vals, col = eigh(stiff, mass)
    def rhs(t, state):
        m, k = matrices(t)
        q, p = np.split(state.reshape(-1, 2), 2)
        return np.vstack([np.linalg.solve(m, p), -k@q]).ravel()
    base = np.sqrt(2)*col[:, 0]
    zero = np.zeros_like(base)
    initial = np.stack([np.r_[base/np.sqrt(vals[0]), zero], np.r_[zero, mass@base]], axis=1)
    T = 48*np.log(b/a)
    sol = solve_ivp(rhs, (0., T), initial.ravel(), method="DOP853", rtol=1.e-11, atol=1.e-13)
    assert sol.success
    q, p = np.split(sol.y[:, -1].reshape(-1, 2), 2)
    m, k = matrices(T)
    gram = (p.T@np.linalg.solve(m, p)+q.T@k@q)*a/(2*b)
    check = wave.propagate(path, a, b, 384)
    np.testing.assert_allclose(check["out"]["phase_extrema"], np.linalg.eigvalsh(gram), atol=1.e-6)


def test_work_and_phase_envelopes():
    controls = wave.audit(saved())["controls"]
    for family in controls.values():
        for case in family.values():
            energy = np.ones(2)
            for leg in ("out", "back"):
                row = case[leg]
                energy += np.sum(row["proper_work_on_leg"], axis=0)
                np.testing.assert_allclose(energy, row["quadrature_energies"], atol=5.e-6)
                lo, hi = row["proper_energy_extrema"]
                assert lo < row["adiabatic_energy"] < hi and row["higher_energy_max"] < .001
    back = controls["tau"]["0.1"]["back"]
    assert back["proper_energy_extrema"] == pytest.approx([.920827, 1.085980], abs=1.e-5)


def test_positive_path_required():
    with pytest.raises(ValueError):
        wave.propagate(wave.Path.saved(saved(), "mu", 1.), 5., 4.)
