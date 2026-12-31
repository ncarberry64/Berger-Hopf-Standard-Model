"""Independent return, energy, sweep and delay tests of the projected cycle."""
from dataclasses import replace
import json
from pathlib import Path

import numpy as np
import pytest
from scipy.linalg import expm

from bhsm.systems import passage_analysis as analysis, passage_cycle as cycle

WEAK = json.loads((Path(__file__).resolve().parents[1]/"artifacts/systems/weak.json").read_bytes())


@pytest.fixture(scope="module")
def example():
    path = cycle.Path.saved(WEAK, "tau", 1)
    plan = cycle.schedule(path, WEAK)
    record, _, final = cycle.propagate(path, plan, 90)
    return path, plan, record, final


def test_full_reversal_recovers_input(example):
    # Under time reversal conjugate the state and reverse *every* dwell.
    path, plan, _, final = example
    reverse = replace(plan, stations=tuple((k, a, d if k == "field" else 0.)
                                         for k, a, d in plan.stations))
    # With field holds only, the trajectory and dwell pattern are palindromic.
    _, _, target = cycle.propagate(path, reverse, 90)
    _, _, recovered = cycle.propagate(path, reverse, 90, start=target.conj())
    assert np.linalg.norm(recovered-np.eye(len(final))[0]) < 2.e-10
    assert abs(target[0]) < .999


def test_hold_from_independent_exponential_and_energy(example):
    path, plan, record, _ = example
    for label, a, duration in plan.stations:
        block = path.state(a)
        before, after = record["before_"+label], record["after_"+label]
        state = expm(-1j*duration*(block.h-block.h[0, 0]*np.eye(len(block.h))))@before["amplitudes"]
        assert np.max(abs(state-after["amplitudes"])) < 2.e-8
        np.testing.assert_array_equal(after["geometry_to_system"], before["geometry_to_system"])
        assert abs((after["energy"]-before["energy"]).sum()) < 2.e-12
        assert np.max(abs(block.parts().sum(axis=0)*block.radius-block.h)) < 2.e-15


def test_work_and_return_phase(example):
    path, plan, record, _ = example
    law = analysis.delay_law(record["turn"])
    for label in ("constructive", "destructive"):
        delay = law[label+"_wait"]/plan.delay
        current, _, result = cycle.propagate(path, plan, 90, delay=delay)
        assert abs(abs(result[0])**2-law["return_at_"+label+"_wait"]) < 2.e-10
        assert (analysis.summary(current)["field_return_at_inward_hold"] > 0) == (label == "constructive")
        for s in current.values():
            assert abs(s["exchange"].sum()) < 2.e-11
            np.testing.assert_allclose(s["energy"]-current["launch"]["energy"],
                                       s["geometry_to_system"]+s["exchange"], atol=1.e-11, rtol=0)


def test_forward_reverse_order_and_uninterrupted_sweep(example):
    path, plan, record, _ = example
    assert list(record) == ["launch", "before_field", "after_field", "before_e", "after_e",
                            "before_mu", "after_mu", "turn", "inward_mu", "inward_e",
                            "inward_field", "release", "finish"]
    motion = replace(plan, stations=tuple((k, a, 0.) for k, a, _ in plan.stations))
    sweep, _, result = cycle.propagate(path, motion, 150)
    assert abs(result[0])**2 > .9998
    ceiling = analysis.moving_bound(path, motion)
    assert sum(sweep["turn"]["probabilities"][3:]) < ceiling["outward"] < .04
    assert max(sum(s["probabilities"][3:]) for s in sweep.values()) < ceiling["round_trip"]


def test_small_off_diagonal_is_retained():
    path = cycle.Path.saved(WEAK, "mu", 1)
    plan = cycle.schedule(path, WEAK)
    pair = analysis.crossings(path, plan)["e"]
    assert 0 < pair["exchange_magnitude"] < 1.e-13
    assert pair["old_center_detuning_over_twice_exchange"] > 1.e4


def test_retention_through_arbitrary_waits(example):
    path, plan, record, _ = example
    bounds = analysis.retention(path, plan, record)
    assert bounds["population_floor_until_inward_hold"] > .40
    assert bounds["proper_energy_floor_until_inward_hold"] > .12
    # Check the worst initial state at five times, including inside long holds.
    for label, a, dwell in (*plan.stations[1:], ("turn", plan.turn, plan.delay)):
        block = path.state(a)
        p = np.diag([0.]*block.n+[1.]*path.keep)
        energy = block.parts()[2]/path.state(path.initial).diag[0]
        for frac in (1.e-6, .0117, .177, .525, 1.):
            u = expm(-1j*block.h*dwell*frac)
            for name, op in (("population", p), ("proper_energy", energy)):
                drift = np.linalg.norm(u.conj().T@op@u-op, 2)
                assert drift <= bounds["absolute_change_per_arbitrary_hold"][label][name]+2.e-8
    empty = {"after_field": record["launch"]}
    with pytest.raises(ValueError, match="field preparation"):
        analysis.retention(path, plan, empty)


def test_invalid_initial_state_or_timing(example):
    path, plan, _, _ = example
    with pytest.raises(ValueError, match="normalization"):
        cycle.propagate(path, plan, start=np.zeros(6))
    with pytest.raises(ValueError, match="settings"):
        cycle.propagate(path, plan, delay=-1.)
