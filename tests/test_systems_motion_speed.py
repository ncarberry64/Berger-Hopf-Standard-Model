"""Moving-state bounds without time integration."""
import json
from pathlib import Path

import numpy as np
import pytest

from bhsm.systems import motion_speed as ms
from bhsm.systems.exchange_levels import Levels
from bhsm.systems.organize_flow import Response, environment
from bhsm.systems.recurrence_live import loaded


def saved(name):
    path = Path(__file__).resolve().parents[1]/"artifacts"/"systems"/(name+".json")
    return json.loads(path.read_bytes())


@pytest.fixture(scope="module")
def setup():
    e, rec = saved("electron"), saved("level_exchange_history")
    return Levels(environment(e, 5, 7, 10)), rec, ms.audit(e, rec)


def test_geometric_witness(setup):
    levels, _, data = setup
    limits = data["limits"]
    assert limits["threshold"] < .543 and limits["asymptotic_floor_at_mean_625"] > 4.65e-6
    assert limits["boundary"] < .762
    k, line, z = ms.witness(levels)
    assert np.max(abs(k+k.T)) == 0
    assert np.linalg.norm(k, 2) < 46.3 and np.all(line[2:] == 0)
    assert np.allclose(line@(levels.layer.l1-levels.layer.susceptibility), z)
    assert not data["sustained_occupation_proved"] and not data["physical_prediction"]


def test_basis_signs(setup):
    levels, _, _ = setup
    alt = Levels(levels.layer)
    signs = np.where(np.arange(42) % 3, 1., -1.)
    alt.p *= signs
    assert np.allclose(ms.witness(alt)[0], ms.witness(levels)[0]*np.outer(signs, signs))


def test_restart_speed(setup):
    levels, rec, data = setup
    c = levels.amplitudes(loaded(levels.layer, rec["restart"]))
    c /= np.linalg.norm(c)
    neg = levels.e < 0
    x = c[levels.first]*c[neg].conj()
    freq = levels.e[levels.first]-levels.e[neg]
    gap = np.average(freq, weights=abs(x)**2)
    assert abs(gap-data["endpoint"]["mean_free_gap"]) < 1.e-6
    assert data["endpoint"]["rotation_floor"] > 14.35
    assert data["endpoint"]["speed_floor"] > 4.74
    assert data["ratio_cap"] < 6.4 and data["variance_fraction_floor"] > .25
    assert data["uniform_speed_floor"] > 1.21


def test_energy_and_derivative_against_evolution_equations(setup):
    levels, rec, data = setup
    layer = levels.layer
    r = layer.r
    response = Response(layer)
    k, _, probe = ms.witness(levels)
    rng = np.random.default_rng(434)
    for radius in (0., .1, 2., 6., 8.99):
        c = rng.normal(size=r.size)+1j*rng.normal(size=r.size)
        c /= np.linalg.norm(c)
        column = levels.p@c
        scaled = rng.normal(size=2*len(r.omega2))
        p, v = np.split(scaled*radius*np.sqrt(r.a.lam)/np.linalg.norm(scaled), 2)
        p /= np.sqrt(r.omega2)
        state = np.r_[column.real, column.imag, p, v]
        source = layer.sources(state)
        a, b = rng.normal(size=(2, layer.degree))*np.sqrt(layer.loop.a)
        d = rng.normal(size=4)*np.sqrt(np.diag(response.shape))
        pressure, dx = response.stress.evaluate(state, d)
        rate = layer.rate(state, source, (a-b)/layer.unit)+dx
        dc = levels.amplitudes(rate)
        moving = .5*((a*a+b*b)@(1/layer.loop.a)+d@np.linalg.solve(response.shape, d))
        energy = layer.bare(state)+moving+pressure@d
        free = 2*levels.e@abs(c)**2
        assert np.linalg.norm(1j*dc-levels.e*c) < .0051+.66*np.sqrt(energy-free+.42)
        derivative = 2*np.vdot(dc, 1j*ms.TILT*k@c).real
        total = probe@source[2]+derivative-abs(c[levels.first])**2+ms.TILT*(energy+.53)
        assert total >= data["limits"]["eigenvalue"]
        # Reconstruct the sign in the commutator using the independent Hamiltonian.
        op = levels.channels(source, p, a, b, d).sum(axis=0)+np.diag(levels.e)
        assert abs(derivative-ms.TILT*np.vdot(c, (k@op-op@k)@c).real) < 1.e-11
