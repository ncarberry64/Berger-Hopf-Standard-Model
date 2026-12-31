"""Common charge, pressure, history and recovery checks without rerunning the buildup."""
import json

import numpy as np
import pytest

from bhsm.systems import equilibrium_balance as balance
from bhsm.systems import equilibrium_probe as probe
from bhsm.systems.equilibrium_memory import History, parts
from bhsm.systems.exchange_levels import Levels
from bhsm.systems.organize_flow import environment
from scripts import bhsm_equilibrium as driver


@pytest.fixture(scope="module")
def saved():
    return driver.saved.load(driver.ROOT, driver.saved.ORIGIN)["restart"]


@pytest.fixture(scope="module")
def layer():
    return environment(driver.saved.load(driver.ROOT, driver.saved.ELECTRON), 5, 7, 10)


@pytest.fixture(scope="module")
def runs():
    return driver.load_history()


@pytest.fixture(scope="module")
def results():
    return json.loads((driver.ROOT/driver.OUTPUT).read_bytes())


def test_recorded_ray_energy(layer, saved, results):
    l, b, _, _, _, _, _, t, _, work = parts(layer, np.array(saved["state"]))
    m = History(layer)
    def projection(G, x):
        c = np.linalg.lstsq(G, x, rcond=1.e-12)[0]
        assert np.linalg.norm(G@c-x) < 1.e-10
        return c@G@c/2
    bound = projection(layer.loop.bulk, l)+projection(layer.loop.bulk, b)+projection(m.w.bulk, t)
    assert .000678 < bound-work[2] < .000679
    cuts = results["results"]["balance"]["snapshots"]
    assert [k for k, v in cuts.items() if v["minimum"] > v["recorded"]] == ["432", "864"]


def test_trace_integrals_and_matching(layer, saved):
    m = History(layer)
    start, a = m.recover(saved, match=True)
    high, _ = History(layer, order=8).recover(saved, match=True)
    again, b = m.recover(start)
    assert a["surplus"] > 0 and .9989 < a["factor"] < .999
    assert abs(a["energy_change"]) < 1.e-12 and max(b["defects"]) < 2.e-10
    for k in ("state", "trace"):
        for trial in (high, again):
            np.testing.assert_allclose(start[k], trial[k], rtol=0, atol=1.e-12)
    assert saved["state"][:layer.size] == start["state"][:layer.size]


def test_matching_preserves_inventories_and_shifts(layer, saved):
    m = History(layer)
    raw, a = m.recover(saved)
    fixed, _ = m.recover(saved, match=True)
    assert .000755 < a["energy_change"] < .000756
    assert raw["trace"] == fixed["trace"]
    def read(x):
        l, b, _, _, v, _, _, _, _, w = parts(layer, np.array(x["state"]))
        return l[0]+layer.mass*v[0], b[0], layer.loop.k.T@b, w[2]
    i, j, k, cost = read(raw)
    h, g, f, after = read(fixed)
    assert abs(i-h)+abs(j-g)+np.linalg.norm(k-f) < 1.e-12
    assert abs(cost-after-a["energy_change"]) < 1.e-11


def test_control_preparation(layer, saved, runs):
    m = History(layer)
    levels = Levels(layer)
    base, _ = m.recover(saved, match=True)
    for name in probe.PROBES:
        trial, info = probe.disturb(levels, m, base, name)
        assert info == runs["probes"][name]["disturbance"]
        assert info["before"]["positive"] == info["after"]["positive"]
        assert (info["before"] == info["after"]) == name.startswith("layer")
        assert abs(info["error"]) < 1.e-11
        assert abs(m.recover(trial)[1]["energy_change"]) < 1.e-11


def test_restart_sensitivity(runs, results):
    data = results["results"]["balance"]
    assert data["paths"]["reference"]["incompatible_before_repair"] == 288
    for k in ("fine", "matched", "trace"):
        assert data["paths"][k]["incompatible_before_repair"] == 0
        assert runs["cases"][k]["restart"]["turns"] == 1152
        assert runs["cases"][k]["end_check"]["surplus"] > 0.
    c = data["comparisons"]
    assert c["fine"]["ground"]["peak"] < 1.e-7 < c["reference"]["ground"]["peak"]
    assert c["fine"]["live"]["peak"] < 1.e-6 < c["trace"]["live"]["peak"]
    assert data["paths"]["fine"]["absolute_repairs"] < 1.e-9


def test_forward_guard(layer, runs):
    fine = runs["cases"]["fine"]
    test = balance.forward(layer, fine)
    assert .818 < test["interior"] < min(x["ground_band"][0] for x in fine["periods"])
    assert test["trips"] > .101 and test["duration"] < .65
    assert test["contact"]["join_error"] < 1.e-8
    assert test["contact"]["duration"] > .00136
    assert test["contact"]["extra_loss_floor"] > 3.6e-8


def test_protection_budget(runs, results):
    case = results["results"]["balance"]["paths"]["fine"]
    rows = runs["cases"]["fine"]["periods"]
    end = np.array([x["endpoint"] for x in rows])
    assert np.all(end[:, 4] >= end[:, 5]) and np.all(end[:, 5] >= end[:, 6])
    assert np.max(abs(4*end[:, 6]-30*end[:, 0]+13+.111+end[:, 8]+end[:, 2]+2*end[:, 3])) < 1.e-7
    m = case["margin"]
    assert .055 < m["minimum"] < m["initial"] < m["final"]
    assert abs(m["initial"]+case["loss"]-case["repairs"]-m["adverse"]-m["final"]) < 1.e-7
    assert m["drawdown_interval"] == [1107, 1152]


def test_return_and_loss(runs, results):
    case = results["results"]["balance"]["paths"]["fine"]
    rows = runs["cases"]["fine"]["periods"]
    assert all(r["contact"] > 0 and r["shear"] > 0 for r in rows)
    assert sum(r["net_to_parent"] < 0 for r in rows) == 135
    assert case["limit"]["positive"] == 287
    assert abs(sum(r["net_to_parent"]-r["net_stored"] for r in rows)-case["loss"]) < 1.e-7
    assert len(case["windows"][-1]["mixing"]) == 1 and abs(case["balance"]) < 1.e-7
    left, right = case["windows"][-2]["mixing"]
    assert 0 < left < right


def test_common_observables_and_inventories(results):
    for case in results["results"]["balance"]["paths"].values():
        x = case["protected"]
        assert x["angular_error"] < 1.e-12 and case["ledger"]["relative_mean_residual"] < .001
        assert x["speed_min"] > 6. and x["ground_min"] > .81
        assert x["charge_sampled_min"] > .62 and case["charge"]["contrast"]["minimum_estimate"] > .56
        assert .00012 < x["field"] < .00014


def test_recovery_of_selected_observables(results):
    tests = results["results"]["balance"]["disturbances"]
    for k, v in tests.items():
        assert v["protected"]["charge_sampled_min"] > .65
        a = v["differences"]
        if k.startswith("column"):
            assert a["ground"]["by36"][-1] < .2*a["ground"]["by36"][0]
            assert a["live"]["by36"][-1] > .006
        else:
            assert a["geometric_mean"]["by36"][-1] < .08*a["geometric_mean"]["by36"][0]


def test_scope(results):
    assert not results["physical_prediction"] and not results["formal_promotion"]
    assert not results["FULL_BHSM_COMPLETE"] and not results["correction_selected"]
    assert not results["results"]["balance"]["onset_identified"]
    assert not results["results"]["limit"]["permanent_separation_proved"]


def test_temporal_resolution(runs, results):
    rows = runs["cases"]["fine"]["periods"]
    data = results["results"]["surface"]["windows"]["fine"]
    field = np.array([r["geometric_mean"] for r in rows])
    scale = np.linalg.norm(np.mean(field, axis=0))
    for result in data:
        width = result["width"]
        assert result["samples"] == len(rows)+1-width
        if width == 288:
            assert result["adjacent"] is None
            continue
        means = np.array([np.mean(field[i:i+width], axis=0) for i in range(len(rows)+1-width)])
        worst = np.max(np.linalg.norm(means[width:]-means[:-width], axis=1))
        assert abs(result["adjacent"]["field"]-worst/scale) < 1.e-8
    assert data[0]["adjacent"]["field"] > .99
    assert data[-2]["adjacent"]["field"] < .0042
    assert data[-1]["degree_two_strain_fraction"][0] > .05


def test_hypersphere_radius_and_shape():
    from bhsm.systems.equilibrium_surface import sphere

    for radius in (.1, 1., 5.):
        for angle in (.1, .8, 1.3):
            r = radius*angle
            s = radius*np.sin(angle)
            def area(a):
                return 4*np.pi*(radius*np.sin(a/radius))**2

            def volume(a):
                return 2*np.pi*radius**3*(a/radius-np.sin(2*a/radius)/2)

            delta = r*1.e-4
            pressure = 2*np.cos(angle)/s
            volume_change = volume(r+delta)-volume(r-delta)
            assert abs((area(r+delta)-area(r-delta))/volume_change/pressure-1) < 1.e-7
            def energy(z):
                return area(z)-pressure*volume(z)
            dd = (energy(r+delta)+energy(r-delta)-2*energy(r))/delta**2
            assert abs(dd/(4*np.pi)-sphere(0)) < 2.e-5
    assert sphere(0, 2.01) > 0 > sphere(0, 1.99)
    assert sphere(1) == 0
    assert [sphere(i) for i in (2, 4, 8)] == [4, 18, 70]


def test_uniform_pressure_blind_spot(results):
    surface = results["results"]["surface"]
    assert surface["largest_trace"] < 1.e-13
    assert not any(surface[k] for k in ("direct_uniform_load_visible", "sphere_assumed_in_release",
                                        "scalar_radius_observed", "pressure_from_time_derived"))
