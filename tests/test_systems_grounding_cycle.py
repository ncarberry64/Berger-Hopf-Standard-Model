"""Independent identities and comparisons for the one new return after trip 1431."""
import json
from pathlib import Path

import numpy as np
import pytest
from scipy.special import roots_legendre

from bhsm.systems import grounding_cycle as gc


def read(name):
    return json.loads((Path(__file__).resolve().parents[1]/"artifacts"/"systems"/(name+".json")).read_bytes())


@pytest.fixture(scope="module")
def cycle():
    return read("grounding")["results"]["cycle"]


def test_signed_curl_and_helicity():
    # Differentiate in coordinates independently of the signed curl spectrum.
    t, w = roots_legendre(72)
    y, z = (1+t)/2, (1-t)/2
    a, da = gc.basis(y, 1, 0, 27)
    b, db = gc.basis(z, 1, 0, 27)
    c = gc.curl(27)
    np.testing.assert_allclose(2*(b+z[:, None]*db), a*c, atol=1.e-10)
    p = np.cos(np.arange(27))/(1+np.arange(27))**2
    dp = p[::-1].copy()
    g = gc.geometry(dict(p=p[None], v=dp[None], dp=dp[None]), .4)
    field1 = 2*((b+z[:, None]*db)@p)
    field2 = 2*((a+y[:, None]*da)@p)
    assert g["magnetic"][0] == pytest.approx(w@(y*field1**2+z*field2**2)/1.6)
    assert g["helicity"][0] == pytest.approx(w@(y*(a@p)*field1+z*(b@p)*field2)/2)
    assert g["helicity_rate"][0] == pytest.approx(w@(y*(a@dp)*field1+z*(b@dp)*field2))


def test_strength_alone_can_change_flux_and_helicity():
    p = np.array([[.3, -.2, .01]])
    g = gc.geometry(dict(p=p, v=p, dp=3*p), .2)
    assert g["shape_speed"][0] < 1.e-12
    assert abs(g["fraction_rate"][0])+abs(g["angle_rate"][0]) < 1.e-12
    assert abs(g["voltage"][0]) > 1
    np.testing.assert_allclose(g["helicity_rate"], 6*g["helicity"])
    pressure = np.array([4., -2., 1., 3.])
    strength, pattern = gc.split_magnetic(4., 1., 4*pressure, pressure)
    np.testing.assert_allclose(strength, 3*pressure)
    np.testing.assert_allclose(pattern, 0.)
    a, b = gc.split_magnetic(1., 1., pressure, -pressure)
    np.testing.assert_allclose(a, 0.)
    np.testing.assert_allclose(b, 2*pressure)


def test_primitive_in_physical_time():
    t = np.linspace(0, gc.T, 50)
    y = np.stack([t**j for j in range(6)], axis=1)
    np.testing.assert_allclose(gc.integrate(y), t[:, None]*y/np.arange(1, 7), atol=1.e-11)


def test_restarts_and_two_independent_start_checks(cycle):
    out = read("grounding_history")
    assert out["turns"] == 1432 and out["initial_turn"] == 1431
    assert not (out["physical_prediction"] or out["stability_proved"] or out["grounding_verified"])
    ends = {"e": out["trials"]["e"], **out["comparisons"]}
    assert set(ends) == set(cycle["cases"])
    parent = gc.sh.model(read("electron"), ends["e"]["model"]["mu"])
    for k, row in ends.items():
        assert len(row["trace"]) == row["model"]["cells"]+1 == 385
        assert row["turns"] == 1432
        case = cycle["cases"][k]
        assert case["start_error"] < 1.e-11
        f = gc.rates(parent, np.array([row["state"]]))
        g = gc.geometry(f, cycle["coupling"])
        for name in ("voltage", "central", "helicity"):
            assert g[name][0] == pytest.approx(case["ranges"][name][1], abs=1.e-13)


@pytest.mark.parametrize("run", ["cases", "refined"])
def test_reversals_and_reciprocal_exchange(cycle, run):
    for k, r in cycle[run].items():
        event = r["events"]["central"]
        assert event["count"] == 4 and r["events"]["axis"]["count"] == 12
        for (a, b), t in zip(event["brackets"], event["fraction"], strict=True):
            assert a < t < b
        np.testing.assert_array_equal(np.sign(event["gradient_rate"]), [-1, 1, -1, 1])
        np.testing.assert_array_equal(np.sign(event["gross_power_to_parent"]), [1, -1, 1, -1])
        np.testing.assert_array_equal(np.sign(event["magnetic_stress_to_parent"]), [-1, 1, -1, 1])
        z = r["net"]
        assert z["gross_range"][0] < 0 < z["retained"] < z["gross"]
        assert z["gross"] == pytest.approx(z["retained"]+z["contact_loss"]+z["shear_loss"])
        assert z["gross"] == pytest.approx(sum(r["parent_by_drive"].values()), abs=3.e-9)
        assert r["electric_to_magnetic"] > r["magnetic_change"] > 0
        assert max(r["ledger_errors"].values()) < 2.e-8
        for cut in r["cuts"]:
            assert cut["max_speed"] < 1 and cut["net_out"] < 0 < cut["radial_out"]
            assert min(cut["angular_out"]) > 0 and cut["net_charge"][2] > 0
        np.testing.assert_allclose(sum(map(np.array, r["strain_impulses"].values())),
                                   r["strain_momentum_change"], atol=2.e-8)
        if k == "e":
            continue
        s, d = r["strain_difference"], r["difference"]
        assert s["ratio"] < 1 and s["relative_balance_error"] < 1.e-7
        assert s["work"]["magnetic_stress"] == pytest.approx(
            s["magnetic_intensity"]+s["magnetic_pattern"], abs=1.e-22)
        assert (s["magnetic_pattern"] > 0) == k.startswith("total")
        assert d["relative_balance_error"] < 1.e-6
        assert (d["components"]["all_fields"]["ratio"] < 1) == k.startswith("total")
        extra = r["extra_transfer"]
        assert extra["charged"]["initial"]*extra["charged"]["change"] > 0
        assert abs(extra["total"]["change"]) < 1.e-10


def test_resolution(cycle):
    for row in cycle["resolution"].values():
        assert row["event_phase"] < 1.e-8 and row["event_power"] < 1.e-8
        assert row["end_state"] < 1.e-9 and row["max_net_out"] < 1.e-7
        assert max(row.get("ratio_change", {"original": 0}).values()) < 1.e-6
