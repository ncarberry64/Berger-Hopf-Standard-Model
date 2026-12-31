"""Local readout identities, independent mixed probes and saved transport."""
import json

import numpy as np
import pytest
from scipy.linalg import expm

from scripts import bhsm_moving_response as run
from bhsm.systems import response_flight as f, response_inverse as inv, response_recovery as rec


@pytest.fixture(scope="module")
def prepared():
    electron = run.load("electron")
    start = run.load("charged_channels_history")["trials"]["mu"]
    response = f.model(electron, start["model"]["mu"])
    return electron, start, response, f.modes(response.layer)


@pytest.fixture(scope="module")
def record():
    return json.loads((run.ROOT/run.OUTPUT).read_bytes())


def test_correct_moving_empty_history(prepared):
    _, start, response, _ = prepared
    l = response.layer
    free, difference = f.empty(response, start)
    z = np.array(start["state"])
    x = np.array(free["state"])
    assert f._initial_energy(response, z)-f._initial_energy(response, x) == pytest.approx(difference)
    assert np.all(x[:2*l.r.size] == 0)
    np.testing.assert_array_equal(x[2*l.r.size:l.size], z[2*l.r.size:l.size])
    delta = np.array(free["trace"])-np.array(start["trace"])
    np.testing.assert_allclose(delta[:, 0], delta[0, 0], rtol=0., atol=1.e-14)
    assert np.all(delta[:, 1:] == 0) and abs(delta[0, 0]) > .1
    left, right, _, _, v, *_ = f.parts(l, x)
    assert max(abs(left[0]+l.mass*v[0]), abs(right[0])) < 1.e-8


def test_mixed_rotation_work_with_recomputed_fields(prepared):
    _, start, response, ops = prepared
    l = response.layer
    z = np.array(start["state"])
    c, dc = f.column(response, z)
    op = .3*ops[0]-.7*ops[1]-.13*ops[2]
    h = 1.e-5
    kicks = [f.kick(start, op, sign*h)["state"] for sign in (1., -1.)]
    u, v = f.column(response, kicks[0])[0], f.column(response, kicks[1])[0]
    np.testing.assert_allclose(u, expm(-1j*h*op)@c, atol=1.e-13)
    assert np.linalg.norm(v) == pytest.approx(np.linalg.norm(c))
    p, m = (f._initial_energy(response, k) for k in kicks)
    assert (p-m)/(2*h) == pytest.approx(-4*np.vdot(c, op@dc).real, abs=1.e-8)
    # Uniform identities need not hold for an arbitrary projected impulse.
    torque = [l.sources(k[:l.size])[2] for k in kicks]
    assert np.linalg.norm(torque[0]-torque[1])/(2*h) > 1.e-5


def test_recover_synthetic_two_channel_profile_independently(prepared):
    _, start, response, ops = prepared
    rng = np.random.default_rng(25355)
    c, _ = f.column(response, np.array(start["state"]))
    exchange, current = ops[:2], ops[2]
    coeff = np.array([.013, -.001, .14, .03])
    matrices, outputs = [], []
    for weight in (.02, .31, 1.):
        state = c+.02*(rng.normal(size=len(c))+1j*rng.normal(size=len(c)))
        state /= np.linalg.norm(state)
        dx = np.einsum("j,jkl->kl", coeff[:2]+weight*coeff[2:], exchange)
        design = inv.sensitivity(state, exchange, current)
        matrices.append(np.hstack((design, weight*design)))
        for op in exchange:
            def observed(h):
                a = expm(-1j*h*op)@state
                return 4*np.vdot(a, current@(-1j*dx@a)).real
            outputs.append((observed(1.e-5)-observed(-1.e-5))/2.e-5)
    answer = inv.reconstruct(np.vstack(matrices), outputs)
    np.testing.assert_allclose(answer["coefficients"], coeff, atol=1.e-9)
    with pytest.raises(ValueError):
        inv.reconstruct(np.ones((6, 4)), np.ones(6))
    with pytest.raises(ValueError):
        inv.sensitivity(c, ops, current)


def test_contact_and_angular_bias(prepared, record):
    electron, start, response, ops = prepared
    z = np.array(start["state"])
    c, _ = f.column(response, z)
    calculated = inv.slope(response, z, ops[0], ops[2])
    base = inv.slope(f.model(electron, 0.), z, ops[0], ops[2])
    current = 2*np.vdot(c, ops[2]@c).real
    row = record["results"]["flights"]["mu"]
    assert (calculated-base)/(-4*current) == pytest.approx(start["model"]["mu"], abs=1.e-12)
    assert base/(-4*current) == pytest.approx(row["background"]["rotation_bias"][0], abs=1.e-12)
    assert row["launches"][0]["uniform"]["initial_slope"][2] == pytest.approx(calculated, abs=1.e-9)
    assert record["results"]["inverse"]["all_modes"]["max_input_error"] < 1.e-8


def test_unforced_restarts_and_no_empirical_selection(record):
    saved = json.loads((run.ROOT/run.HISTORY).read_bytes())
    before = run.load("charged_channels_history")
    assert not record["physical_masses_derived"] and not record["encapsulation_proved"]
    assert record["physical_anomalies"] is None and not record["physical_occupation_selected"]
    assert saved["turns"] == 1158 and saved["original_case"] == "e"
    for k in run.FAMILIES:
        r = record["results"]["flights"][k]
        for name, branch in (("occupied", "trials"), ("empty", "empty")):
            z = saved[branch][k]
            assert z["model"] == before["trials"][k]["model"] and len(z["trace"]) == 385
            assert z["turns"] == 1158
            state = np.array(z["state"])
            response = f.model(run.load("electron"), z["model"]["mu"])
            l = response.layer
            c, _ = f.column(response, state)
            endpoint = r["background"][name]["at_returns"][-1]
            np.testing.assert_allclose(2*(c.conj()@f.modes(l)@c).real, endpoint[:3], atol=1.e-10)
            assert np.linalg.norm(c) == pytest.approx(float(branch == "trials"), abs=1.e-8)
            assert endpoint[-2] > 0
        assert r["background"]["excess_balance"] < 1.e-8
        assert max(r["max_errors"].values()) < 1.e-8
    screen = record["results"]["screen"]
    assert screen["live_ratios"]["mu_e"]["maximum"] < 1.002


def test_dual_recovery_identity_and_direct_double_pulse(record):
    for row in record["results"]["flights"].values():
        a, b = row["launches"]
        y = np.array(a["magnetic"]["at_returns"][-1])
        matrix = np.array([b[k]["at_returns"][-1] for k in f.INPUTS]).T
        result = rec.recovery([a, b])
        for n, name in [(2, "scalar_only"), (3, "with_magnetic")]:
            case = result[name]
            q = np.r_[-np.array(case["dual"]), 1.]
            np.testing.assert_allclose(q@matrix[:n+1, :n], np.zeros(n), atol=1.e-12)
            assert q@y[:n+1] == pytest.approx(case["downstream"][n])
            assert abs(q@y[:n+1]) > 100*case["residual_step_allowance"]
        obs = row["recovery"]["direct"]
        assert max(abs(np.array(obs["measured"][:3]))) < 1.e-8
        assert obs["measured"][3] > 2.e-7 and max(obs["error"]) < 1.e-7


def test_shared_two_channel_interpolation_and_mass_intervals(record):
    results = record["results"]
    rows = results["flights"]
    shared = rec.common(run.load(run.OP)["family"], rows)
    w = shared["interpolation_weight"]
    required = np.array([rows[k]["recovery"]["scalar_only"]["correction"] for k in run.FAMILIES])
    # The two endpoints predict the held-out muon in the common-area test.
    predicted = np.array(shared["muon_effective_from_endpoints"])
    np.testing.assert_allclose(predicted, (1-w)*required[0]+w*required[2])
    assert predicted[1] < 0 < required[1, 1]
    delta = np.array(shared["muon_difference"])/2
    trial = required+np.array([1, -1, 1])[:, None]*delta
    np.testing.assert_allclose(trial[1], (1-w)*trial[0]+w*trial[2])
    assert max(abs(delta)) == pytest.approx(results["common"]["minimum_max_area_error"])
    for k in run.FAMILIES:
        r = rows[k]["background"]
        lo, hi = results["screen"]["live_bounds"][k]
        for full, empty, difference in zip(*(r[name]["trace"] for name in ("occupied", "empty", "excess")),
                                           strict=True):
            assert lo <= difference[-1] <= hi
            assert difference[-1] == pytest.approx(full[-1]-empty[-1], abs=1.e-9)
            assert difference[-1]+difference[-2] == pytest.approx(r["excess"]["trace"][0][-1], abs=1.e-8)
        assert r["current_minimum"] > 1.26
    test = results["screen"]["apparent_ratios"]
    assert test["mu_e"]["maximum"] < 202.122 < test["mu_e"]["reference"]
    assert min(test[k]["relative_error_floor"] for k in ("e", "mu")) > .01
