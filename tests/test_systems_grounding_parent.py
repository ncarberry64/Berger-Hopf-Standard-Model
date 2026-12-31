"""Independent angular projections, magnetic derivatives and two contact balances."""
import json
from pathlib import Path

import numpy as np
import pytest

from bhsm.systems.equilibrium_memory import parts
from bhsm.systems.grounding_parent import audit, model, read, Waves
from bhsm.systems.opposing_origin import components
from bhsm.systems.pattern_closure import instantaneous

ROOT = Path(__file__).resolve().parents[1]/"artifacts"/"systems"


@pytest.fixture(scope="module")
def saved():
    electron, history, prior = (json.loads((ROOT/(name+".json")).read_bytes())
                                for name in ("electron", "particle_identity_history", "forward_pressure"))
    result = audit(electron, history, prior)
    row = history["trials"]["e"]
    return result, model(electron, row["model"]["mu"]), row


def test_both_angular_inventories_and_total_energy(saved):
    result, _, _ = saved
    assert len(result["cases"]) == 5 and not result["grounding_verified"]
    for case in result["cases"].values():
        assert case["rate_error"] < 1.e-11 and case["rigid_error"] < 2.e-8
        rates, parent = case["charged_rates"], case["parent_rates"]
        assert rates["transverse"] > rates["magnetic"] > 0 > rates["longitudinal"]
        assert -.00145 < sum(rates.values()) < -.00142
        assert .00131 < case["live_parent_net"] < .00134
        assert parent["contact_loss"] > parent["shear_loss"] > 0
        assert abs(sum(parent.values())+sum(rates.values())) < 1.e-11
        powers = case["powers"]
        assert powers["angular_to_charged"] < powers["strain_to_charged"] < 0
        assert powers["current_to_transverse"] > rates["transverse"]
        assert 0 < powers["strain_to_magnetic"] < 1.1e-8
        torque = case["torque"]
        assert 0 < torque["field"] < torque["material"]
        assert abs(torque["field"]+torque["matter"]) < 1.e-11
        assert abs(torque["first_rays"]+torque["material"]) < 1.e-11
        assert torque["second_rays"] == 0.


def test_full_magnetic_and_rigid_derivatives(saved):
    result, parent, row = saved
    case, l = result["cases"]["e"], parent.layer
    r, w = l.r, Waves(l)
    state = np.asarray(row["state"])
    x = state[:l.size]
    dx = instantaneous(parent, state, x)[1]
    shape, speed = parts(l, state)[5:7]

    def values(t):
        u, y, p, _ = r.unpack(x+t*dx)
        stress = parent.stress
        d = w.scale*(shape+t*speed)
        magnetic = (p@(r.omega2*p)+d@((stress.b@p)@p))/r.a.lam
        angular = components(r.a, u+1j*y, 0, r.a.p@p)
        return np.array([magnetic, angular["maxwell"][0], angular["matter"][0]])

    dt = 2.e-6
    difference = (values(dt)-values(-dt))/(2*dt)
    np.testing.assert_allclose(difference, [case["charged_rates"]["magnetic"],
                                           case["torque"]["field"], case["torque"]["matter"]],
                               atol=2.e-9, rtol=1.e-8)


def test_right_limit_recoil_uses_the_trace(saved):
    result, parent, row = saved
    case = result["cases"]["e"]
    trace = np.array(row["trace"])
    trace[0, 0] += .001
    changed = read(parent, Waves(parent.layer), dict(row, trace=trace))
    assert changed["charged_rates"] == case["charged_rates"]
    assert abs(changed["torque"]["material"]-case["torque"]["material"]) > 1.e-5
    assert changed["rate_error"] < 1.e-11
