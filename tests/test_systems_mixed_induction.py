"""Independent checks of the prepared rotation, feedback and scope."""
import json

import numpy as np
import pytest
from scipy.integrate import solve_ivp

from bhsm.systems import mixed_induction as m
from scripts import bhsm_mixed_flow as study

MU = .000445936596847630147
N = 32*np.pi**2


def test_extreme_gap_and_pressure_from_spatial_operators():
    q, a, p, omega = m.orbit(MU, N)
    h = m.energy_operator(a, MU)
    rotating = h-omega*m.S[2]/2
    d, b = MU**2+2.25, omega/2
    gap = np.sqrt(d+a@a+b*b+2*np.sqrt(2.25*(a@a)+b*b*d))
    np.testing.assert_allclose(np.linalg.eigvalsh(q), [-1, 0, 0, 1], atol=2e-15)
    assert np.trace(q@rotating).real == pytest.approx(2*gap, abs=3e-15)
    j, hm, hf, momentum, pressure = m.accounts(q, a, p, MU, N)
    mechanical = m.S/2+a[:, None, None]*np.eye(4)
    flux = np.array([np.trace(q@(pi/2+(v@h+h@v)/4)).real
                     for v, pi in zip(m.Q, mechanical)])
    spatial = np.array([[np.trace(q@v@pi).real for pi in mechanical] for v in m.Q])
    em = hf*np.eye(3)-N*(np.outer(p, p)+4*np.outer(a, a))
    np.testing.assert_allclose((spatial+spatial.T)/2+em, pressure, atol=1e-14)
    np.testing.assert_allclose(flux+N*np.cross(-p, 2*a), momentum, atol=1e-14)
    assert np.linalg.norm(momentum) < 1e-13
    assert abs(j@p) < 1e-14
    assert abs(hm+hf-pressure.trace()-MU*np.trace(q@m.M).real) < 1e-13
    assert abs(pressure[2, 2]-pressure[1, 1]-N*(p@p)) < 1e-13
    assert 2 < omega < 2.002 and np.linalg.norm(j) > .07


@pytest.mark.parametrize("sign", [-1, 1])
def test_rotating_solution_in_lab_frame(sign):
    q, a, p, omega = m.orbit(MU, N)
    if sign < 0:
        q, a, p = m.M@q@m.M, -a, -p
    for angle in np.linspace(.07, 2*np.pi, 9):
        u = np.diag(np.exp(-.5j*angle*np.diag(m.S[2])))
        c, s = np.cos(angle), np.sin(angle)
        rot = np.array([[c, -s, 0.], [s, c, 0.], [0., 0., 1.]])
        state, r, v = u@q@u.conj().T, rot@a, rot@p
        h = m.energy_operator(r, MU, sign)
        np.testing.assert_allclose(h@state-state@h, omega/2*(m.S[2]@state-state@m.S[2]), atol=2e-14)
        j, _, _, momentum, _ = m.accounts(state, r, v, MU, N, sign)
        np.testing.assert_allclose(-4*r+j/N, -omega**2*r, atol=2e-15)
        assert np.linalg.norm(momentum) < 2.e-14
        assert abs(j@v) < 1.e-14


def test_plane_and_projector_exchange_symmetry():
    q, _, _, _ = m.orbit(MU, N)
    c = np.kron(m.Y, m.X.real)
    for op in (m.energy_operator([.21, .07, 0.], MU), m.S[2], q):
        np.testing.assert_allclose(c@op.conj()@c, -op, atol=2.e-15)
    np.testing.assert_allclose(c@m.Q[2].conj()@c, m.Q[2])


@pytest.mark.parametrize("eps", [-.01, .01])
def test_inertial_six_turns_with_separate_occupied_states(eps):
    q, a, p, omega = m.orbit(MU, N)
    _, u = np.linalg.eigh(q)
    first = np.r_[u[:, -1], u[:, 0], (1+eps)*a, p/(1+eps)]

    def lab(_, y):
        v, w, r, speed = y[:4], y[4:8], y[8:11].real, y[11:].real
        h = MU*m.M+1.5*m.T+sum(t*g for t, g in zip(r, m.Q))
        j = np.array([np.vdot(w, g@w)-np.vdot(v, g@v) for g in m.Q]).real
        return np.r_[-1j*h@v, -1j*h@w, speed, -4*r+j/N]

    t = 12*np.pi/omega
    sol = solve_ivp(lab, (0, t), first, rtol=3e-12, atol=3e-14, method="DOP853")
    assert sol.success
    observed = np.linalg.norm(sol.y[8:11, -1])/a[0]-1
    live = m.disturb(MU, N, eps, tol=2.e-12)
    assert abs(observed-live["final_relative_radius"]) < 1.e-9
    assert abs(observed) > .0099
    reference = m.disturb(MU, N, eps, live=False)
    assert abs(reference["final_relative_radius"]-observed) > 1.e-5
    assert max(abs(sol.y[10])) < 1.e-12
    assert max(abs(sol.y[13])) < 1.e-12


def test_coverage_and_record():
    raw = (study.ROOT/study.OUTPUT).read_bytes().replace(b"\r\n", b"\n")
    data = study.audit()
    assert study.encode(data) == raw
    assert not data["formal_promotion"] and not data["physical_electron_derived"]
    assert not data["FULL_BHSM_COMPLETE"]
    results = json.loads(raw)["results"]
    assert len(results["review"]["topics"]) == 30
    assert len(results["review"]["requirements"]) == 18
    branch = results["induction"]
    assert not branch["localized"] and not branch["scalar_and_gravity_solved"]
    assert min(branch["conserved_energy_excess"].values()) > .00039
    assert abs(branch["weak_charge_component"]) > .49
    assert not branch["exact_full_return_possible"]
    change = branch["initial_work_curvature_difference"]
    assert change["in"] > 0 > change["out"]
    assert not results["joint"]["same_history"]


def test_altered_input_and_incomplete_review_fail(tmp_path):
    for name in (study.GUIDE, study.SYSTEM, study.MATRIX):
        (tmp_path/name).parent.mkdir(exist_ok=True, parents=True)
        (tmp_path/name).write_bytes((study.ROOT/name).read_bytes())
    doc = tmp_path/study.GUIDE
    doc.write_text(doc.read_text(encoding="utf8").replace(".md#stress)", ".md#state)"), encoding="utf8")
    with pytest.raises(ValueError, match="unique review"):
        study.coverage(tmp_path)
    key = next(iter(study.INPUTS))
    (tmp_path/key).parent.mkdir(parents=True, exist_ok=True)
    (tmp_path/key).write_text("{}")
    with pytest.raises(ValueError, match="changed comparison"):
        study.load(tmp_path, key)
