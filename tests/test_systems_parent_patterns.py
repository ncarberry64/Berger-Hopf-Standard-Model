"""Parent-only disturbances, joint window bounds, pressure reconstruction and restart."""
import json
from pathlib import Path

import numpy as np
import pytest

from bhsm.systems import (pattern_bound as bound, pattern_closure as closure,
                          pattern_flow as flow, pattern_history as ph, pattern_inverse as inv,
                          pattern_motion as pm)
from bhsm.systems.equilibrium_memory import parts
from bhsm.systems.preparation_waves import Waves
from bhsm.systems.recirc_loop import T

BASE = Path(__file__).resolve().parents[1]/"artifacts"/"systems"


def load(k):
    return json.loads((BASE/(k+".json")).read_bytes())


@pytest.fixture(scope="module")
def report():
    return load("parent_patterns")["results"]


@pytest.fixture(scope="module")
def saved():
    cut = load("moving_response_history")["trials"]["e"]
    return ph.model(load("electron"), cut["model"]["mu"]), cut


@pytest.mark.parametrize("total", [False, True])
def test_rotation_only_changes_velocity(saved, total):
    r, cut = saved
    state = np.array(cut["state"])
    d, u, sky = parts(r.layer, state)[5:8]
    w = Waves(r.layer)
    force = -w.k.T@sky
    if total:
        load = r.stress.evaluate(state[:r.layer.size], w.scale*d)[0]
        force -= w.freq2*d+w.scale*load
    transverse = force-u*(u@force)/(u@u)
    axis = ph.ray_direction(r, cut, total=total)
    direction = axis@ph.frame(u)
    np.testing.assert_allclose(direction, transverse/np.linalg.norm(transverse), atol=1.e-12)
    new = ph.rotate(r, cut, axis, ph.ANGLE)
    assert cut["trace"] == new["trace"]
    assert cut["state"] == state.tolist()
    v = parts(r.layer, np.array(new["state"]))[6]
    assert np.linalg.norm(v) == pytest.approx(np.linalg.norm(u), abs=1.e-15)
    assert (u@v)/(u@u) == pytest.approx(np.cos(ph.ANGLE), abs=1.e-14)
    u[:] = v
    np.testing.assert_array_equal(state, new["state"])


def test_generator_sum_and_pressure_directional_derivative(saved):
    r, cut = saved
    z = np.array(cut["state"])
    x = z[:r.layer.size]
    a = pm.sample(r, dict(states=np.tile(z, (ph.CELLS+2, 1))))
    row = {k: v[:1] for k, v in a.items()}
    rates = flow.rates(r, x[None], row)
    dc = rates["column"][0].sum(axis=0)
    dp = rates["magnetic"][0].sum(axis=0)/np.sqrt(r.layer.r.omega2)
    dv = rates["momentum"][0].sum(axis=0)
    expected = closure.instantaneous(r, z, x)[1]
    np.testing.assert_allclose(np.r_[dc.real, dc.imag, dp, dv], expected, atol=1.e-12)
    for j in range(5):
        dc = rates["column"][0, j]
        dp = rates["magnetic"][0, j]/np.sqrt(r.layer.r.omega2)
        dx = np.r_[dc.real, dc.imag, dp, rates["momentum"][0, j]]
        value = r.stress.evaluate(x+1.e-20j*dx, row["shape"][0])[0]
        np.testing.assert_allclose(value.imag/1.e-20, rates["pressure"][0, j], atol=1.e-10)
    np.testing.assert_allclose(inv.pressure_parts(r, row).sum(axis=1), row["pressure"], atol=1.e-11)


@pytest.mark.parametrize("stage", ["early", "late"])
def test_joint_witness_for_all_directions(report, stage):
    run = report[stage]
    pair = run["joint"]
    combined = np.zeros((3, 3))
    v = np.array(pair["witness"])
    for k, r in run["outputs"].items():
        grams = np.array(r["grams"])
        if stage == "late":
            full = np.array(r["all_grams"])
            np.testing.assert_allclose(grams, [full[:4].mean(0), full[-4:].mean(0)], rtol=1.e-10)
            np.testing.assert_allclose(full[:4], report["early"]["outputs"][k]["grams"], rtol=1.e-10)
        a, b = grams[0], grams[-1]
        assert np.linalg.eigvalsh(a).min() > 0
        assert v@(b-pair["upper"]**2*a)@v < 0
        if k in pair["active"]:
            weight = pair["weights"][pair["active"].index(k)]
            assert weight > 0
            combined += weight*(b-pair["lower"]**2*a)/np.trace(a)
    assert np.linalg.eigvalsh(combined).min() > 1.e-8
    assert bound.bracket(run["outputs"], late=stage == "late")["lower"] == pair["lower"]


def test_reconstruction_on_a_manufactured_motion(saved):
    r, _ = saved
    w = Waves(r.layer)
    t = (np.arange(ph.CELLS+1)*T/ph.CELLS)[:, None]
    v = np.sin(np.arange(27)+1.)[None, :]+t*0.
    design = np.einsum("ijk,tk->tji", r.stress.w, v)
    factor = np.array([.5, -.2, .3, -.1])
    p = t*v+np.sin(3*t)/3*(design@factor)
    sky = np.cos(5*t)*np.ones(w.n)
    d, local, parent = inv.recover(w, p, v, sky, design, 8)
    np.testing.assert_allclose(d, np.cos(3*t[8:-8])*factor, atol=1.e-12)
    exact = ((9-w.freq2)*np.cos(3*t)*factor-w.scale*sky@w.k)/w.scale**2
    np.testing.assert_allclose(local+parent, exact[24:-24], atol=1.e-5)


def test_time_weight_returns_last_four_minus_first_four():
    t = np.arange(ph.CELLS*ph.LONG+1)/ph.CELLS
    # D = 1+t. Its first and last four means are 3 and 15.
    diff = flow.change(1+t, np.tile([3., -2.], (len(t), 1))/T, 11)
    np.testing.assert_allclose(diff["by_generator"], [12., -8.], atol=1.e-11)
    assert diff["discrepancy"] < 1.e-11


def test_distinguish_joint_recovery_from_a_pressure_rebound(report):
    for name, case in report["finite"]["cases"].items():
        total = name.startswith("total")
        observed = {k: v["last_four_over_first_four"] for k, v in case["rms"].items()}
        assert all(x < 1 for k, x in observed.items() if k != "pressure")
        assert (observed["pressure"] < 1) == total
        assert case["memory"]["max_error"] < 1.e-14
        assert min(case["memory"]["peak_departure"]) > 0
        p = case["pressure"]
        for key in ("by_row", "by_channel"):
            assert sum(p[key]) == pytest.approx(observed["pressure"]**2-1, abs=1.e-8)
        assert [x < 0 for x in p["by_row"]] == [total, True, total, True]
        for k, row in case["rates"]["readings"].items():
            assert abs(sum(row["by_generator"])-row["measured"]) < .0003
            assert abs(row["measured"]+1-observed[k]**2) < 1.e-5
        for check in case["weak"]:
            if check["max_mode"] == 8:
                assert check["relative_pressure"] < .0011
                assert check["relative_if_sky_omitted"] > 1.
    assert report["finite"]["inverse"]["stencils"]["12"]["relative_pressure"] < 2.e-6


def test_independent_continuations(report):
    start = load("moving_response_history")
    saved = load("parent_patterns_history")
    assert not saved["physical_prediction"] and not saved["encapsulation_proved"]
    assert saved["initial_turn"] == start["turns"] == 1158
    assert saved["turns"] == 1174
    assert max(report["checks"].values()) < 1.e-8
    for case in ("trials", "empty", "comparisons"):
        for k, end in saved[case].items():
            source = start["trials"]["e"] if case == "comparisons" else start[case][k]
            assert end["model"] == source["model"]
            assert len(end["trace"]) == ph.CELLS+1 and end["turns"] == 1174
            if case != "trials":
                assert end["trace"] != saved["trials"]["e"]["trace"]
    for record in report["ledger"].values():
        assert record["contrast_minimum"] > .65
        assert record["occupied_loss"] > record["empty_loss"] > 0
        assert record["balance"] < 1.e-8
