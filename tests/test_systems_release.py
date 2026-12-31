"""Independent flux, field, propagation and source tests for de-encapsulation."""
import json

import numpy as np
import pytest
from scipy.integrate import solve_ivp
from scipy.special import roots_legendre

from scripts import bhsm_release as driver
from bhsm.systems import (capture_collision as previous, release_front as front,
                          release_packet as packet, release_propagation as wave,
                          release_radiation as band, release_source as source)


@pytest.fixture(scope="module")
def record():
    return json.loads((driver.ROOT/driver.OUTPUT).read_bytes())


@pytest.fixture(scope="module")
def target(record):
    r = record["results"]
    total = driver.load(driver.ROOT, "artifacts/systems/circulation.json")["results"]
    return packet.parameters(total["moving"]["selected"]["pair_energy"], 1/(32*np.pi**2),
                             r["packet"]["chosen"]["width"])


@pytest.mark.parametrize("branch", ["open", "through", "matched"])
def test_cut_integral_and_both_boundary_terms(branch):
    x, w = roots_legendre(32)
    for t in (-.174, -.05, .02, .075, .097):
        q = front.cut(t, .1, branch)
        points = sorted(set([-q, q, 0., min(q, abs(t)), -min(q, abs(t))]))
        measured = np.zeros(3)
        for lo, hi in zip(points, points[1:]):
            for s, weight in zip((hi+lo+(hi-lo)*x)/2, w*(hi-lo)/2):
                xs, xt = front.local(s, t, branch)
                assert abs(xs@xt) < 1.e-14 and abs(xs@xs+xt@xt-1) < 1.e-14
                measured += weight*np.r_[1., xt]
        np.testing.assert_allclose(measured, front.inventory(t, .1, branch), atol=1.e-13)
        dt = 2.e-7
        delta = front.inventory(t+dt, .1, branch)-front.inventory(t-dt, .1, branch)
        np.testing.assert_allclose(delta/(2*dt), front.rate(t, .1, branch), atol=2.e-7)


def test_open_tips_characteristics_and_gap():
    for t in [.01, .05, .09]:
        for sign in [-1, 1]:
            xs, xt = front.local(sign*1.e-12, t, "open")
            assert np.linalg.norm(xs) < 1.e-11 and abs(xt@xt-1) < 1.e-13
            for branch in ["open", "through"]:
                np.testing.assert_allclose(front.local(sign*t, t, branch),
                                           front.local(sign*(t-1.e-9), t, "open"), atol=2.e-9)
        assert front.cut(t, .1, "open") > 0
    assert front.cut(.1, .1, "open") == 0 < front.cut(.1, .1, "through")
    assert 2*front.primitive(.001)[0]/1.e-9 == pytest.approx(np.pi, rel=1.e-6)
    assert previous.area(0., 0., False) == pytest.approx(1.)


@pytest.mark.parametrize("v", [0., .35, 1., 1.2])
def test_causal_constraint_on_sharp_release(v):
    loss, velocity, area = front.edge(.12, v)
    assert area > 0
    assert loss[0]-loss[1:]@velocity == pytest.approx(0., abs=1.e-14)
    assert loss[0]**2-loss[1:]@loss[1:] == pytest.approx((v*v-1)*area, abs=1.e-14)
    assert 1-velocity@velocity == pytest.approx((1-v*v)*area, abs=1.e-14)


def test_diamond_areas_against_direct_surface_metric():
    x, w = roots_legendre(28)
    for h in [.1, .25]:
        angle = previous.profile(h*(x+1)/2)
        a, b = np.meshgrid(angle, angle)
        measured = [np.cos((a+b)/2)**2, np.sin((a-b)/2)**2, np.cos((a-b)/2)**2]
        for test, expected in zip(measured, front.diamonds(h).values()):
            assert h**2*(w@test@w)/8 == pytest.approx(expected, abs=1.e-16)


def test_angular_cap(record):
    d = record["results"]["strip_band"]
    n = d["angular_order"]
    matrix = np.diag(np.full(2*n, .5), 1)
    edge = np.linalg.eigvalsh(matrix+matrix.T)[-1]
    assert edge == pytest.approx(np.cos(np.pi/(2*n+2)))
    assert edge < d["momentum_fraction"]
    assert d["tail_factor"] < 2.e-14
    assert band.concentration(.1, .5, n) == 1.


def test_maxwell_constraints_and_electric_potential(target):
    y = np.array([.50031, .50087, .61, .83, .965])
    s = np.sqrt(y*(1-y))
    E, B, A = packet.fields(y, target)
    def radial(y):
        return 2*np.sqrt(y*(1-y))*packet.fields(y, target)[0][0]
    h = 2.e-8
    derivative = (radial(y+h)-radial(y-h))/(2*h)
    np.testing.assert_allclose(derivative+5j*E[1]/s, 0., atol=2.e-7)
    np.testing.assert_allclose(-5j*A[0]/s, B[2], atol=1.e-13)
    assert not B[:2].any() and not A[1:].any() and not E[2].any()
    assert np.all(np.cross(E.T, B.T.conj()).real[:, 0] < 0.)


def test_independent_angular_average_and_polarization(target):
    y, w = packet.grid(.001, 80)
    E, B, _ = packet.fields(y, target)
    entries = []
    for phi in np.arange(32)*np.pi/16:
        e, b = [(field*np.exp(5j*phi)).real for field in [E, B]]
        u = (e*e+b*b).sum(axis=0)/2
        flow = np.cross(e.T, b.T)
        assert np.all(np.linalg.norm(flow, axis=1) <= u+1.e-15)
        entries.append([w@u, w@(flow[:, 1]*np.sqrt(y*(1-y)))])
    np.testing.assert_allclose(np.mean(entries, axis=0)*32*np.pi**2, [12.99947281307, 5.],
                               rtol=1.e-11)
    rejected = packet.parameters(12.99947281307, 1/(32*np.pi**2), .01)
    assert rejected["phase_squared"] < 0
    with pytest.raises(ValueError):
        packet.fields(y, rejected)


def test_orthogonal_modes_and_reflection():
    x, w = roots_legendre(84)
    y = (1+x)/2
    sigma, V = wave.modes(y, 8)
    gram = sum((v.conj().T*w/2)@v for v in V)
    np.testing.assert_allclose(gram, np.eye(len(sigma)), atol=1.e-12)
    parity = np.repeat((-1.)**np.arange(8), 2)
    reflection = V[:, ::-1]*np.array([1., -1., 1.])[:, None, None]
    np.testing.assert_allclose(reflection, parity*V, atol=1.e-12)


def test_curl_eigenvectors_and_odd_probe_maximum():
    y = np.array([.17, .39, .76, .88])
    h = 2.e-6
    s = np.sqrt(y*(1-y))[:, None]
    sigma, V = wave.modes(y, 4)
    def parts(y):
        _, a, b = wave.modes(y, 4)[1]
        return np.array([b, np.sqrt(y*(1-y))[:, None]*a])
    db, da = (parts(y+h)-parts(y-h))/(2*h)
    curl = np.array([5j*V[2]/s, -2*s*db, 2*V[2]+2*da-5j*V[0]/s])
    np.testing.assert_allclose(curl, sigma*V, atol=2.e-7)
    t = np.linspace(0., 1., 6001)
    assert max(np.max(100*t**4*(1-t)), np.max(t**4*(100-96*t))) == pytest.approx(20*(5/6)**4)


def test_crossing_with_extra_modes(target):
    r = wave.resolve(target, 12.99947281307, 1/(32*np.pi**2), 96, 236)
    trace = np.array(r["outside_low_mid_high"])
    assert trace[24, 0] > .97*12.99947281307 and trace[0, 0] == 0
    np.testing.assert_allclose(trace[0], trace[-1], atol=1.e-11)
    assert r["frequency_twelve"]["determinant"] == pytest.approx(.01026516, rel=1.e-6)


def test_forced_launch_against_time_integration():
    sigma = np.array([-10, 12, -12, 14])
    e = np.array([.2, .05j, .1+.14j, -.17j])
    b = np.array([-.05j, .21, .3j, .17])
    T = 3*np.pi
    lam = 1/(32*np.pi**2)
    def rhs(t, state):
        j = source.source(sigma, e, b, t, T, lam)
        return np.r_[sigma*state[4:8]-lam*j, -sigma*state[:4], np.vdot(j, j)/2]
    sol = solve_ivp(rhs, (0., T), np.zeros(9, complex), method="DOP853", rtol=1.e-11, atol=1.e-13)
    cost = (np.vdot(e, e)+np.vdot(b, b))/(lam**2*T)
    np.testing.assert_allclose(sol.y[:, -1], np.r_[e, b, cost], atol=1.e-10, rtol=1.e-9)


def test_symmetric_control(record):
    s = record["results"]["symmetric"]
    plus, minus = s["temporal_energies"]
    assert (plus-minus)*5/12 == pytest.approx(5.)
    assert sum(s["prescribed_amplitudes"]) < .5
    assert s["ledger"]["mean_y"] == pytest.approx(.5)
    assert not s["occupation_evolved"]


def test_record_and_scope(record):
    r = record["results"]
    assert r["source"]["frozen_odd_energy"] == 0 < r["source"]["odd_energy_required"]
    assert r["source"]["distributed_peak_l1_cap"] < 2 < r["source"]["local_terminal_current_floor"]
    assert not r["front"]["continuation_selected"] and not record["transfer_law_selected"]
    assert not record["physical_prediction"] and not record["physical_seed_break_derived"]
    assert not record["FULL_BHSM_COMPLETE"] and not record["formal_promotion"]
    assert driver.encode(driver.audit()) == driver.encode(record)


def test_surface_charge_limit_and_null_stream():
    h = .1
    x, w = roots_legendre(48)
    u = h*(x+1)/2
    center = np.sqrt(previous.area(0., -u))
    on_ray = np.sqrt(previous.area(u/2, -u/2))
    cap = front.charge_cut(h)
    assert (h/2)*(w@center) == pytest.approx(cap["opposing_pre_contact"], abs=1.e-14)
    assert (h/2)*(w@on_ray) == pytest.approx(cap["null_stream_supremum"], abs=1.e-14)
    for t in np.linspace(-h, 0, 51):
        assert np.all(np.sqrt(previous.area(t+u, t)) >= on_ray-1.e-14)
    assert front.charge_cut(.001)["null_stream_supremum"]/.001**3 == pytest.approx(np.pi/4, rel=1.e-6)
