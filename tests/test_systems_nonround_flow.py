"""Independent action, amplitude, clock and omitted spatial row checks."""
import json
from pathlib import Path

import numpy as np
import pytest

from bhsm.systems import nonround_action as action, nonround_history as history
from bhsm.systems.nonround_analysis import lift
from bhsm.systems.nonround_source import Source
from bhsm.systems.nonround_flow import Coupled

BASE = Path(__file__).resolve().parents[1]/"artifacts"
Y = np.array(json.loads((BASE/"n12_direct_checkpoint/BHSM_N12_POSITIVE_DURATION_PERSISTENCE_WITNESS.json"
                         ).read_bytes())["fine_evolution"]["final_state"])
WEAK, PASSAGE = [json.loads((BASE/"systems"/(k+".json")).read_bytes()) for k in ("weak", "passage")]


def source(y=Y, proper=True, leg=True):
    return Source(y, WEAK, PASSAGE, "tau", "delayed", order=12, proper=proper, legendre=leg)


@pytest.mark.parametrize("order", [12, 13])
def test_fast_action_against_archived_independent_jet(order):
    from bhsm.interface.aether_n3_exact_full_local_action_jet_v17_60 import exact_full_action_jet_at_state
    q = 3*order+1
    y = Y if order == 12 else lift(Y, order)
    v, g, h = action.gravity(y)
    prior = exact_full_action_jet_at_state(order, y[:q], y[q:2*q], y[2*q:], points=96)
    assert v == pytest.approx(prior.value, abs=1.e-12)
    assert max(abs(g-prior.gradient)) < 1.e-10
    assert np.max(abs(h-prior.hessian)) < 2.e-9


@pytest.mark.parametrize("proper", [False, True])
def test_full_gravity_hessian_and_local_constraint(proper):
    v, g, h = action.gravity(Y, proper=proper)
    record = history.local(Y, proper_profile=proper)
    assert abs(record["canonical_energy"]-(Y[37:74]@g[37:74]-v)) < 1.e-12
    np.testing.assert_allclose(g[74:], record["lapse"]+record["shift"], atol=2.e-12)
    direction = np.random.default_rng(125).normal(size=98)
    vc, gc, _ = action.gravity(Y+1.e-20j*direction, proper=proper)
    assert abs(vc.imag/1.e-20-g@direction) < 1.e-10
    assert max(abs(gc.imag/1.e-20-h@direction)) < 1.e-8
    lifted = lift(Y, 13)
    _, g13, _ = action.gravity(lifted, proper=proper)
    assert abs(g13[-14]-record["omitted_lapse_13"]) < 1.e-11
    assert abs(g13[-1]-record["omitted_shift_12"]) < 1.e-11


@pytest.mark.parametrize("proper,leg", [(False, False), (True, False), (True, True)])
def test_loaded_energy_force_and_both_charge_signs(proper, leg):
    rng = np.random.default_rng(29)
    src = source(proper=proper, leg=leg)
    z = src.start.copy()
    z += 1.e-5*rng.normal(size=z.shape)
    z[0] = 2.e-10
    _, g, rhs, h = src.evaluate(Y, z)
    for _ in range(3):
        dy = rng.normal(size=98)
        value = src.evaluate(Y+1.e-20j*dy, z, False)[0]
        assert abs(value.imag/1.e-20-dy@g) < 1.e-9
        dy[:74] = 0.
        new_grad = src.evaluate(Y+1.e-20j*dy, z, False)[1]
        assert max(abs(new_grad[74:].imag/1.e-20-h@dy[74:])) < 1.e-10
    dz = z+1.e-20j*rhs
    assert abs(src.evaluate(Y, dz, False)[0].imag/1.e-20) < 1.e-9
    assert abs(src.diagnostics(dz)["charge"].imag/1.e-20) < 1.e-10
    d = src.diagnostics(z)
    assert d["field_charge"] == pytest.approx(d["positive_reference"]-d["negative_reference"])


def test_refit_and_differentiated_constraints():
    m = Coupled(source())
    x, defects = m.launch(Y)
    assert defects[0] > .01 and defects[-1] < 2.e-11
    np.testing.assert_array_equal(x[:37], Y[:37])
    velocity = m.rhs(x)
    # Compute the constraints directly without differentiating the augmented solver.
    def constraints(state):
        lag, g, _ = action.gravity(state[:98], proper=True)
        e, force, _ = m.source.evaluate(state[:98], state[98:], False)
        return np.r_[state[37:74]@g[37:74]-lag+m.eps*e, g[74:]-m.eps*force[74:]]
    rates = constraints(x+1.e-20j*velocity).imag/1.e-20
    assert np.max(abs(rates)) < 1.e-6
    tangent, readings, _ = m.tangent(x, pivot=-18)
    assert readings[0] > 0
    np.testing.assert_allclose(tangent/readings[0], velocity, rtol=1.e-5, atol=2.e-3)


def test_projection_keeps_two_sided_normalization():
    model = Coupled(source())
    assert model.eps == pytest.approx(1/(2*np.pi**2)**2)
    z = model.source.start
    f = model.source.evaluate(Y, z, profile=True)
    j = model.source.evaluate(Y, z, False)[1]
    assert max(abs(model.source.shift_map.T@f["bulk_shift"]-j[86:])) < 1.e-12
    assert np.linalg.norm(j[86:]) > .1
    assert abs(history.P@j[74:77]-history.P@(
        model.source.lapse_map[:-1].T@f["bulk_lapse"])[:3]) < 1.e-11
