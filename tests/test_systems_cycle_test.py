"""Transport, power, charged transitions and continuation across flight boundaries."""
import json

import numpy as np
import pytest
from scipy.integrate import solve_ivp

from bhsm.systems import cycle_beat as beat, cycle_drag as drag
from bhsm.systems.organize_flow import environment
from bhsm.systems.preparation_history import history
from bhsm.systems.recirc_loop import T
from scripts import bhsm_cycle_test as driver


@pytest.fixture(scope="module")
def electron():
    return driver.load(driver.ROOT, driver.ELECTRON)


@pytest.fixture(scope="module")
def layer(electron):
    return environment(electron, 5, 5, 7)


@pytest.mark.parametrize("eps", [.1, .25, .6, .9])
def test_solve_driven_age_problem(layer, eps):
    """Integrate the age ODE directly in place of the Fourier primitive."""
    tr = drag.transfer(layer, eps)
    m = layer.loop
    w = np.exp(.41j*np.arange(len(m.a)))
    velocity, gap = tr["velocity"]@w, tr["gap"]@w
    incoming = layer.skin.u@velocity+gap
    outgoing = incoming-2*eps*gap

    def rhs(a, y):
        k = m.rotation(a)@m.k
        h = y[:len(incoming)]
        return np.r_[-2j*h-m.rot@k@w, k.T@m.q@h/T]

    sol = solve_ivp(rhs, (0., T), np.r_[outgoing, 0*w], method="DOP853",
                    rtol=1.e-11, atol=1.e-13)
    assert sol.success
    end = sol.y[:, -1]
    assert np.max(abs(end[:len(incoming)]-incoming)) < 2.e-9
    assert np.max(abs(end[len(incoming):]-tr["moment"]@w)) < 2.e-9
    B = tr["mapping"]@w
    assert abs(2*T*np.real(2j*np.vdot(w, B))-4*eps*(1-eps)*np.vdot(gap, m.q@gap)) < 1.e-9


def test_minimum_loss_all_other_components_free(layer):
    tr = drag.transfer(layer)
    C = tr["cost"]
    price, profile = drag.sharp(C)
    assert abs(profile[0]-1) < 1.e-12 and price > 0
    assert max(abs(C@profile-price*np.eye(len(C))[0])) < 1.e-12
    trial = 1j*np.arange(len(C))
    assert np.vdot(profile+trial, C@(profile+trial)).real > price


@pytest.mark.parametrize("n", [1, 3, 5, 7])
def test_resonant_pairs_by_direct_evolution(electron, n):
    l = environment(electron, n, 5, 7)
    base, resonant, spread = beat.beat(l)
    x = l.initial("neutral")[0][:l.r.size]
    eig, basis = np.linalg.eigh(base)
    t = np.linspace(0., T, 257)
    c = basis@((basis.T@x)[:, None]*np.exp(-1j*np.outer(eig, t)))
    measured = 2*(c.conj()*(l.spin[0]@c)).sum(axis=0).real
    assert abs(drag.harmonic(measured)-2*x@resonant@x) < 1.e-10
    assert abs(2*x@resonant@x) > 1 and spread > 0


def test_initial_contact_and_inventory(layer):
    x, left, right, v = beat.matched(layer)
    assert max(abs(left-layer.skin.u@v)) < 1.e-11
    assert abs(layer.loop.bulk[0]@left+layer.mass*v[0]-layer.inventory) < 1.e-12
    assert abs(layer.loop.bulk[0]@right+layer.inventory) < 1.e-12
    assert layer.budget((x, left, right, v)) < layer.budget(layer.initial("neutral"))


def test_restart_preserves_absolute_time_memory_and_work(layer):
    args = dict(cells=64, free_launch=beat.matched(layer))
    end, again = {}, {}
    whole = history(layer, cycles=2, save=end, **args)
    part = {}
    history(layer, cycles=1, save=part, **args)
    data = json.loads(json.dumps(part))
    last = history(layer, cycles=1, resume=data, save=again, **args)
    for key, trace in last.items():
        assert np.max(abs(trace[1:]-whole[key][65:])) < 1.e-11
    assert np.allclose(end["trace"], again["trace"], rtol=0, atol=1.e-11)
    assert np.allclose(end["state"], again["state"], rtol=0, atol=1.e-11)
    assert again["turns"] == 2
    with pytest.raises(ValueError, match="incompatible"):
        history(layer, resume=data, eps=.2, **args)
    data["trace"].pop()
    with pytest.raises(ValueError, match="array sizes"):
        history(layer, resume=data, **args)


def test_record_has_consistent_restart_and_energy():
    study = json.loads((driver.ROOT/driver.OUTPUT).read_bytes())
    for name in driver.INPUTS:
        driver.load(driver.ROOT, name)
    assert study["inputs_sha256_lf"] == driver.INPUTS
    assert not study["all_recurrent_states_excluded"] and not study["physical_prediction"]
    result = study["results"]["beat"]
    record, resume = result["matched"], result["restart"]
    assert resume["turns"] == len(record["periods"]) == 36
    assert len(resume["trace"]) == 1+resume["model"]["cells"]
    assert max(record["checks"].values()) < 1.e-7
    assert result["changes"]["source"] < .0002
    last = record["periods"][-1]
    assert abs(sum(resume["state"][-5:-3])-last["cumulative_loss"]) < 1.e-8
    for row in record["periods"]:
        assert row["source"] > row["beat_lower_estimate"] > 0
        assert row["cost_if_repeated"] >= row["minimum_if_repeated"] > 0
        assert abs(row["net_to_parent"]-row["net_storage"]-
                   row["contact_loss"]-row["shear_loss"]) < 1.e-8
