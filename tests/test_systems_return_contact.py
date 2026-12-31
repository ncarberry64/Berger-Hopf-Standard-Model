"""Independent checks of projected dynamics, impulse and pressure accounting."""
import json

import numpy as np
import pytest
from scipy.integrate import solve_ivp
from scipy.linalg import expm

from bhsm.systems import return_contact as rc
from scripts import bhsm_parent_return as study


def model(n):
    mixed, path, coupled = (study.load(study.ROOT, k) for k in study.INPUTS)
    c = rc.coefficients(float(mixed["results"]["induction"]["mR"]),
                        np.exp(float(path["log_radius"][1])),
                        float(coupled["results"]["local"]["v0"]), n)
    orbit, omega = rc.steady(c)
    return c, orbit, omega


def test_clock_and_neutral_gauss_reduction():
    c, base, omega = model(16)
    q, y, v, z, w, scalar, rate = rc.unpack(base)
    sz = rc.mi.expect(q, rc.mi.T)/2
    # T3=(T-I)/4, Y=-(3I+T)/4, angular momentum of the scalar is -sz.
    assert abs(np.trace(q)) < 2.e-14
    assert abs(rc.mi.expect(q, (rc.mi.T-np.eye(4))/4)-sz/2) < 2.e-14
    assert abs(rc.mi.expect(q, -(3*np.eye(4)+rc.mi.T)/4)+sz/2) < 2.e-14
    assert abs(omega-2.10330449389) < 3.e-10
    assert abs((c.h@z)[2]) > 2.e-6
    assert np.linalg.norm(rc.derivative(c, base, omega)) < 1.e-9
    # Polynomial scalar force retains a sub-ulp displacement of the equilibrium.
    assert scalar < 0 and rate == 0
    assert abs(rc.acceleration(c, q, sz, 0., c.h@z)) > 2.e-13
    assert abs(rc.acceleration(c, q, sz, scalar/rc.SCALE, c.h@z)) < 1.e-24
    assert rc.nonvanishing(c, base, omega)["potential_coefficient_above"] > .6


@pytest.mark.parametrize("sign", [1, -1])
def test_packet_and_collar_endpoints(sign):
    c, base, omega = model(32)
    energy = .00040389329
    initial = rc.packet(c, base, energy, sign)
    diff = initial-base
    e0, l0 = rc.budget(c, base)
    e1, l1 = rc.budget(c, initial)
    np.testing.assert_allclose(l1, l0, atol=1.e-14)
    assert abs(sum(e1)-sum(e0)-energy) < 1.e-13
    _, y, v, z, w, _, _ = rc.unpack(diff)
    fields = ((y, v), (z, w))
    for cut, expected in [(np.pi/8, .9991776), (np.pi/2, 1.)]:
        mass, pressure, flux = rc.inside(rc.collar(c, cut), fields)
        assert abs(mass/energy-expected) < 1.e-7
        assert pressure == mass and flux == 0
    bound = rc.continuous(c, base, initial, omega)
    assert bound["mean_axial_excess_above"] > 1.8


def test_pressure_virial_off_the_orbit_and_hamiltonian_gradient():
    c, base, _ = model(16)
    rng = np.random.default_rng(37)
    q, y, v, z, w, _, _ = rc.unpack(base)
    unit = expm(.2j*rc.mi.Q[1])
    for x in (y, v, z, w):
        x += rng.normal(size=x.shape)*.00015
    state = rc.pack(unit@q@unit.conj().T, y, v, z, w, 1.e8, 2.e7)
    deriv = rc.derivative(c, state, 0.)
    _, _, dv, _, dw, _, _ = rc.unpack(deriv)
    gap, magnetic, _ = rc.pressure(c, state)
    rhs = rc.angular_gap(v.T@v+w.T@w+y.T@dv+z.T@dw)
    assert abs(gap-magnetic+rhs) < 2.e-12
    direction = rng.normal(size=y.shape)
    d = np.zeros_like(state)
    rc.unpack(d)[3][:] = direction
    h = 1.e-7
    slope = (sum(rc.budget(c, state+h*d)[0])-sum(rc.budget(c, state-h*d)[0]))/(2*h)
    assert abs(slope+np.sum(direction*dw)) < 2.e-8


def test_inertial_spinors_against_rotating_projector():
    c, base, omega = model(16)
    initial = rc.packet(c, base, .00039589208, 1)
    q = rc.unpack(initial)[0]
    _, vec = np.linalg.eigh(q)
    times = [0., .19, .6]

    def independent(_, a):
        plus, minus = a[:4], a[4:8]
        delta = np.outer(plus, plus.conj())-np.outer(minus, minus.conj())
        _, y, _, z, _, scalar, _ = rc.unpack(a.real.copy())
        h = rc.hamiltonian(c, rc.mi.expect(delta, rc.mi.T)/2, scalar/rc.SCALE, c.g@y, c.h@z)
        state = a.real.copy()
        state[:32] = np.ascontiguousarray(delta).view(float).ravel()
        out = rc.derivative(c, state, 0.).astype(complex)
        out[:8] = -1j*np.r_[h@plus, h@minus]
        out[8:32] = 0
        return out

    start = initial.astype(complex)
    start[:8] = np.r_[vec[:, -1], vec[:, 0]]
    lab = solve_ivp(independent, (0, times[-1]), start, t_eval=times, method="DOP853",
                    rtol=1.e-10, atol=2.e-13)
    ref = solve_ivp(lambda _, x: rc.derivative(c, x, omega), (0, times[-1]), initial,
                    t_eval=times, method="DOP853", rtol=1.e-10, atol=2.e-13)
    assert lab.success and ref.success
    for t, actual, target in zip(times, lab.y.T, ref.y.T):
        spin = np.diag(np.exp(-.5j*t*omega*np.diag(rc.mi.S[2])))
        v, w = actual[:4], actual[4:8]
        dq = np.outer(v, v.conj())-np.outer(w, w.conj())
        a = rc.unpack(actual.real.copy())
        b = rc.unpack(target)
        np.testing.assert_allclose(dq, spin@b[0]@spin.conj().T, atol=1.e-10)
        for i in range(1, 5):
            np.testing.assert_allclose(a[i], b[i]@expm(-omega*t*rc.mi.TURN), atol=1.e-10)


def test_depth_and_time_refinement_against_record():
    saved = json.loads((study.ROOT/study.OUTPUT).read_text(encoding="utf8"))
    c, base, omega = model(16)
    ref = saved["results"]["contact"]["pulses"]["out"]
    alt = rc.comparison(c, base, omega, ref["impulse_energy"], steps=2048, tol=4.e-11)
    for key in ("pressure", "export", "error"):
        np.testing.assert_allclose(alt["profile"][key], ref["profile"][key], atol=5.e-7)
    assert ref["single_sign_export_at_outward_sample"][0] < 0
    assert ref["single_sign_export_at_outward_sample"][1] > 1
    cap = saved["results"]["contact"]["field_only_periodic_balance"]
    first = rc.unpack(base)[1]
    other = rc.unpack(base)[3]
    weights = 2/(rc.ZETA*np.cos(c.x))
    squared = sum(np.sum(c.weight[:, None]*(weights[:, None]*(c.basis.T@pos))**2, axis=0)
                  for pos in (first, other))
    extra = ((squared[0]+squared[1])/2-squared[2])/2
    assert abs(extra-cap["axial_energy_increment"]) < 1.e-8
    assert cap["ratio_to_larger_impulse"] > 1200
    assert not saved["physical_prediction"] and not saved["formal_promotion"]
    assert not saved["results"]["joint"]["sustained_recovery_established"]
    assert not saved["FULL_BHSM_COMPLETE"]

def test_rotation_independent_gap_at_all_saved_times():
    c, base, omega = model(16)
    start = rc.packet(c, base, .00040389329, -1)
    t = np.linspace(0., 2*np.pi*rc.ZETA, 1025)
    sol = solve_ivp(lambda _, x: rc.derivative(c, x, omega), (0., t[-1]), start,
                    t_eval=t, method="DOP853", rtol=2.e-10, atol=1.e-12)
    assert sol.success
    _, _, kick, *_ = rc.unpack(start-base)
    norm = np.linalg.norm(c.g@kick)
    for time, state in zip(t, sol.y.T):
        _, y, v, *_ = rc.unpack(state)
        pair = np.column_stack([omega*(c.g@y), c.g@v])
        a, b = np.linalg.svd(pair, compute_uv=False)
        lower = (a-b)/np.sqrt(2)-1.e-10
        assert lower/norm > (.40 if time <= np.pi*rc.ZETA else .04)
