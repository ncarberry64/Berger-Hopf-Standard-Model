"""Checks of a closed partly reflecting meridian and a finite angular budget."""
import json
from pathlib import Path

import numpy as np
import pytest

from bhsm.systems import boundary_echo, boundary_stream, recirc_static as closed
from bhsm.systems.transfer_rays import stationary


@pytest.fixture(scope="module")
def sky():
    path = Path(__file__).resolve().parents[1]/"artifacts/systems/electron.json"
    return stationary(json.loads(path.read_bytes()))


def test_held_budget_and_free_shares(sky):
    data = closed.audit(*sky)
    held = data["static"]
    assert held["impulses"][:3] == [-2.5, -1.25, -.625]
    assert sum(held["impulses"])+held["ray_momentum_after_eight"] == -5
    assert held["limiting_direct_drift_change"] == pytest.approx(-.000676466)
    limit = data["free_linear"]
    assert limit["ray_momentum"] == limit["support_momentum"] == -2.5
    assert limit["direct_drift_change"] == pytest.approx(-.0006791642202)
    assert not data["geometry_feedback"] and not data["electron_recovery_derived"]


def test_projected_change_from_independent_moving_face(sky):
    flux, gamma = sky

    class Paired:
        def signed(self, u, v):
            return (flux.signed(u, v)+flux.signed(-u, v))/2

    def column(population, speed):
        torque, source = boundary_stream.source(population, gamma, speed, 3, 22)
        return np.pi*np.r_[-torque, source[:3, 0]]

    rows = closed.moments(flux, gamma, 24)[:-1]
    np.testing.assert_allclose(rows[:, 0], column(flux, 0.), atol=1.e-10)
    h = 1.e-6
    slope = (column(Paired(), h)-column(Paired(), -h))/(2*h)
    np.testing.assert_allclose(rows[:, 1], slope, rtol=0., atol=5.e-7)


@pytest.mark.parametrize("eps", [0., .25, .5, .8, 1.])
def test_work_and_impulse_at_each_phase(eps):
    speed = np.random.default_rng(171).normal(size=(11, 32))
    drag = 3.1
    torque, b = closed.visits(speed, eps, drag)
    np.testing.assert_allclose(torque, -drag*np.diff(b, axis=0)/2, atol=1.e-13)
    stored = drag*np.diff(b*b, axis=0)/4
    mixed = drag*eps*(1-eps)*(speed-b[:-1])**2
    np.testing.assert_allclose(-speed*torque, stored+mixed, atol=1.e-13)
    if eps == 1:
        np.testing.assert_allclose(torque, boundary_echo.response(speed, drag))
    if eps == 0:
        assert not np.any(torque)


@pytest.mark.parametrize("eps", [.25, .85])
def test_optimal_later_speeds_from_work_form(eps):
    count = 9
    forces, _ = closed.visits(np.eye(count+1), eps, 1.)
    quadratic = -(forces+forces.T)/2
    assert np.linalg.eigvalsh(quadratic)[0] > 0
    tail = closed.recovery_tail(eps, count)
    np.testing.assert_allclose(tail, np.linalg.solve(quadratic[1:, 1:], -quadratic[1:, 0]))
    drive = np.r_[1., tail]
    assert 1-drive@quadratic@drive/eps == pytest.approx(eps**2*count/(1-eps+eps*count))


@pytest.mark.parametrize("eps", [.25, .75])
def test_free_first_interval_balance_and_contraction(eps):
    # Constant initial incidence gives an exact exponential before the first return.
    drag, inertia, initial, incident, period = 2., 3., -.2, .1, closed.RETURN
    t, w = np.polynomial.legendre.leggauss(32)
    t, w = (1+t)*period/2, w*period/2
    rate = eps*drag/inertia
    speed = incident+(initial-incident)*np.exp(-rate*t)
    end = incident+(initial-incident)*np.exp(-rate*period)
    _, b = closed.visits(speed[None, :], eps, drag, incident)
    target = closed.free_limit(drag, inertia, initial, incident*drag*period/2)
    assert closed.free_limit(drag, inertia, end, w@b[1]*drag/2) == pytest.approx(target)
    before, after = (inertia*(np.array([initial, end])-target)**2/2
                     +drag*((b-target)**2@w)/4)
    assert before-after == pytest.approx(drag*eps*(1-eps)*(w@(speed-incident)**2))
    assert after <= before*(1-2*eps*(1-eps)/(1+(rate*period)**2))


def test_invalid_support_or_fraction():
    with pytest.raises(ValueError):
        closed.free_limit(1., 0., 0., -5.)
    with pytest.raises(ValueError):
        closed.visits([0.], 1.1, 1.)
