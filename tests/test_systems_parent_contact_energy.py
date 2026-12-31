"""Check angular matching, ray work and the family coefficient at the stored meridian."""
from copy import deepcopy
import json
from pathlib import Path

import numpy as np
import pytest

from bhsm.systems import parent_contact_energy as cut


def data(key):
    return json.loads((Path(__file__).resolve().parents[1]/"artifacts"/"systems"/(key+".json")).read_bytes())


@pytest.fixture(scope="module")
def saved():
    electron, history, muon = map(data, ("electron", "equilibrium_history",
                                         "operation_muon_family_pauli_20261215"))
    return electron, history, muon, cut.environment(electron, 5, 7, 10)


def values(layer, s, in_face, dl=0.):
    return cut.account(layer, cut.Stresses(layer, subtract_reference=False), cut.Waves(layer),
                       s, in_face, .25, dl)


@pytest.mark.parametrize("match", ["relative", "coordinate"])
def test_transfer_preserves_angular_and_velocity_conditions(saved, match):
    _, h, _, layer = saved
    restart = h["cases"]["fine"]["restart"]
    state, trace = np.array(restart["state"]), np.array(restart["trace"][0])
    empty, dl = cut.without(layer, state, match)
    np.testing.assert_array_equal(state, restart["state"])
    inv = np.linalg.pinv(layer.loop.bulk, rcond=1.e-12)
    # Changing a fully retained rigid mode leaves the unmeasured energy unchanged.
    def measure(s):
        l, r, _, _, v, *_, work = cut.parts(layer, s)
        col = s[:2*layer.r.size]
        momentum = layer.loop.scale*np.array([l[0]+layer.mass*v[0], r[0]])
        momentum += (col@col)*np.array([5., -5.])
        return [*momentum, work[2]-.5*(l@inv@l+r@inv@r)]
    np.testing.assert_allclose(measure(empty), measure(state), atol=1.e-11, rtol=0.)
    full, speed = values(layer, state, trace)
    free, other = values(layer, empty, trace, dl)
    if match == "coordinate":
        np.testing.assert_allclose(speed, other, rtol=0., atol=1.e-13)
        assert full["relative_speed"] != free["relative_speed"]
    else:
        np.testing.assert_array_equal(cut.parts(layer, empty)[4], cut.parts(layer, state)[4])
        assert np.linalg.norm(speed-other) > .001
    assert full["gauss"] > 0 == free["gauss"]
    assert free["bare"] > 0 and full["live_rate"] > free["live_rate"]


def test_independent_muon_energy_and_face_work(saved):
    e, h, mu, layer = saved
    restart = h["cases"]["fine"]["restart"]
    state, trace = np.array(restart["state"]), np.array(restart["trace"][0])
    x = cut.scales(e, mu)
    alt = deepcopy(e)
    alt["results"]["hopf"]["local_static"]["mR"] = x["mu"]
    other = cut.environment(alt, 5, 7, 10)
    reference = cut.endpoint(layer, restart, x["mu"]-x["e"])
    electron, _ = values(layer, state, trace)
    heavier, _ = values(other, state, trace)
    assert heavier["live"]-electron["live"] == pytest.approx(
        reference["fixed_column_mu_minus_e"], abs=1.e-12)
    for name in ("pressure_contact", "angular", "sky", "impulse_power", "live_rate"):
        assert heavier[name] == pytest.approx(electron[name], abs=1.e-12)
    # Reconstruct impulse work directly from incoming and outgoing traces.
    _, _, memory, _, v, *_ = cut.parts(layer, state)
    incoming = trace[:layer.n]-memory
    outgoing = incoming-.5*(incoming-layer.skin.u@v)
    # Incoming rays left one return ago. The shift is read at the current endpoint.
    first = np.asarray(restart["trace"][-1])[-4-layer.degree:-4]
    turn = layer.skin.u@(v+layer.skin.c@first)
    assert (incoming-outgoing)@layer.loop.q@turn/cut.T == pytest.approx(
        electron["impulse_power"], abs=1.e-12)


def test_comparison_scope_and_unassigned_history(saved):
    e, h, mu, _ = saved
    row = cut.audit(e, h, mu)
    case = row["fine"]
    assert row["physical_prediction"] is row["physical_mass_derived"] is False
    assert 7.8496 < case["coordinate"]["paired_excess"] < 7.8498
    assert case["coordinate"]["excess_rate"] > .0024
    assert case["coordinate"]["counterfactual_mu_over_e"] < 1.000002
    assert case["remove_transverse"]["empty"]["bare"] == 0.
    assert case["earlier_mixing_excluded"] > 4.
    with pytest.raises(ValueError, match="charged restart"):
        cut.endpoint(saved[-1], dict(h["cases"]["fine"]["restart"], turns=864), .1)
