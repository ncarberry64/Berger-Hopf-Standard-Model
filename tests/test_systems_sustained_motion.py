"""Checks on saved continuations, timing, force visibility and the coupled energy audit."""
import json
from pathlib import Path

import numpy as np
import pytest

from bhsm.systems import (sustain_feedback as sf, sustain_history as sh,
                          sustain_motion as sm, sustain_score as sc)
from bhsm.systems.equilibrium_memory import parts


def result(name):
    return json.loads((Path(__file__).resolve().parents[1]/sh.FOLDER/(name+".json")).read_bytes())


@pytest.fixture(scope="module")
def report():
    return result("sustained_motion")


@pytest.fixture(scope="module")
def histories():
    return sh.load("parent_patterns_history"), result("sustained_motion_history")


def test_circular_phase_relaxation():
    rng = np.random.default_rng(172)
    a = rng.normal(size=(sm.LONG, sm.CELLS, 4))
    b = np.roll(a, 13, axis=1)
    def flat(z):
        return np.vstack([z.reshape(-1, 4), z[0, 0]])
    raw, left = sm.phase_floor(flat(a), flat(b)).T
    assert max(left) < 1.e-26
    np.testing.assert_allclose(raw, ((a-b)**2).sum(axis=2).mean(axis=1), atol=1.e-12)
    # A timing shift cannot move a signal into an orthogonal spatial row.
    a[:, :, 1:] = 0
    raw, left = sm.phase_floor(flat(a), flat(np.roll(a, 1, axis=2))).T
    np.testing.assert_allclose(left, raw)


def test_ray_split_and_overall_phase():
    a = np.array([[1., 1j], [1., 0.]])/np.sqrt([[2.], [1.]])
    b = np.array([[1., -1j], [0., 1.]])/np.sqrt([[2.], [1.]])
    np.testing.assert_allclose(sm.level_split(a, b), [[0., 1.], [1., 0.]], atol=1.e-12)
    np.testing.assert_allclose(sm.level_split(a, np.exp(.4j)*a), 0., atol=1.e-12)


def test_area_rate_and_projection():
    rng = np.random.default_rng(71)
    u, v, f, g = rng.normal(size=(4, 15, 4))
    w = sm.wedge
    np.testing.assert_allclose(sm.squared(w(u, v)), sm.squared(u)*sm.squared(v)-(u*v).sum(axis=1)**2)
    difference = (w(u+f, v+g)-w(u-f, v-g))/2
    np.testing.assert_allclose(difference, w(f, v-u)+w(u, g-f), atol=1.e-13)
    with pytest.raises(ValueError):
        sf.rank(np.zeros((3, 7, 2)))


def test_feedback_duality_arbitrary_motion(histories):
    old, _ = histories
    r = sh.model(sh.load("electron"), old["trials"]["e"]["model"]["mu"])
    l = r.layer
    rng = np.random.default_rng(976)
    for _ in range(4):
        z = rng.normal(size=len(old["trials"]["e"]["state"]))
        f = parts(l, z)
        f[1][l.mean] = 0
        f[7][[0, 2]] = 0
        checks = sf.feedback(l, dict(state=z))
        assert all(v["dual_error"] < 1.e-12 and v["least_observation"] > 1.e-4 for v in checks.values())


def test_cuts_and_energy(histories, report):
    start, end = histories
    assert not end["stability_proved"] and not report["physical_prediction"]
    assert report["turns"] == end["turns"] == 1430
    assert end["initial_turn"] == start["turns"] == 1174
    assert set(end["trials"]) == {"e"} and set(end["comparisons"]) == set(sh.ARMS)
    assert end["inputs_sha256_lf"] == sh.INPUTS
    blocks = report["blocks"]
    assert len(blocks) == 16
    for k, cut in sh.initial(start).items():
        final = end["trials"][k] if k == "e" else end["comparisons"][k]
        assert final["turns"] == 1430 and cut["model"] == final["model"]
        assert len(final["trace"]) == len(cut["trace"]) == 385
        assert final["trace"] != cut["trace"]
        rows = [b["ledger"][k] for b in blocks]
        for i, row in enumerate(rows):
            assert blocks[i]["first"] == 1175+i*16 and blocks[i]["last"] == 1190+i*16
            if i:
                assert rows[i-1]["live"][-1] == row["live"][0]
            for loss in ("cut", "shear"):
                assert min(row[loss]) >= 0
            delta = np.diff(row["live"])+row["cut"]+row["shear"]
            assert max(abs(delta)) < 1.e-9
        work = np.subtract(final["state"][-5:], cut["state"][-5:])
        for i, name in [(0, "cut"), (1, "shear"), (3, "pressure_work"), (4, "angular_work")]:
            assert abs(sum(sum(v[name]) for v in rows)-work[i]) < 1.e-10


def test_frozen_window_and_energy_transfer(report):
    old = sh.load("parent_patterns")["results"]["finite"]["cases"]
    sectors = report["results"]["segments"]
    for k, full in sectors["whole"].items():
        rows = [v["cases"][k] for v in report["blocks"]]
        for name, values in full["gains"].items():
            original = np.linalg.norm(old[k]["rms"][name]["rms"][:4])
            x = np.array([r["rms"][name] for r in rows]).reshape(-1, 4)
            np.testing.assert_allclose(np.linalg.norm(x, axis=1)/original, values, rtol=1.e-10)
            assert full["last"][name] == values[-1]
        e = np.array(full["energy"])
        budget = full["budget"]
        delivered = np.sum(np.reshape(budget["pressure_work"], (2, 2)), axis=0)
        delivered[1] -= budget["mixing"]
        np.testing.assert_allclose(e[-1]-e[0], delivered, atol=3.e-15)
        assert np.all(np.diff(e[:, 0])*(1 if k.startswith("total") else -1) > 0)
        assert full["improved_windows"] == (41 if k.startswith("total") else 42)
        for name, m in full["modal"].items():
            assert m["ratio"]**2 == pytest.approx(1-2*m["parallel_reduction"]+m["relative_impulse"]**2)
            assert 0 <= m["coherent_share"] <= 1
            a, b = [sectors[j][k]["modal"][name]["ratio"] for j in ("first", "second")]
            assert a*b == pytest.approx(m["ratio"])
        assert full["modal"]["angular"]["ratio"] > 2
        assert full["modal"]["diagonal"]["ratio"]**2 == pytest.approx(e[-1, 0]/e[0, 0], abs=1.e-6)


def test_audit_stops_on_inconsistent_history(report):
    assert report["results"]["checks"]["balance"] < 1.e-7
    report_copy = json.loads(json.dumps(report["blocks"]))
    report_copy[-1]["cases"]["ray_plus"]["energy"]["max_trace_error"] = 1.
    with pytest.raises(ValueError, match="conservation"):
        sc.quality(report_copy)
