"""Check reconstruction at the saved cuts. No trajectory integration."""
import json
from pathlib import Path

import numpy as np
import pytest

from bhsm.systems import equilibrium_origin as origin

ROOT = Path(__file__).resolve().parents[1]


def read(name):
    return json.loads((ROOT/"artifacts"/"systems"/(name+".json")).read_bytes())


@pytest.fixture(scope="module")
def data():
    return origin.audit(read("electron"), read("motion_history"), ROOT)


def test_join_and_reject_double_count(data):
    assert [data[k] for k in ("first", "first_charge_grid", "first_rate_integral", "last")] == [1, 37, 145, 864]
    assert data["conditional"] and not data["interval_certified"]
    assert not data["encapsulation_proved"] and not data["physical_prediction"]
    record = read("motion_history")
    record["periods"].insert(0, record["periods"][0])
    with pytest.raises(ValueError, match="disjoint trips"):
        origin.audit(read("electron"), record, ROOT)


def test_no_shortcuts(data):
    f = data["failures"]
    assert f["initial_gap"] == 0 and f["first_loss"] > .012
    assert f["first_return"] == 4 and f["negative_transfers"] == 340
    assert f["smallest_loss"]["turn"] == 799 and f["total_loss"] == pytest.approx(4.54305055)
    assert f["last_loss"] > 2*f["smallest_loss"]["value"] > .001
    assert f["nearest_zero_transfer"]["turn"] == 822
    assert f["nearest_zero_transfer"]["loss"] > 200*f["nearest_zero_transfer"]["value"]
    assert f["smallest_pressure_residual"]["turn"] == 295
    assert f["min_shear_two"] > .06 and f["min_shear_four"] > .08
    assert f["min_contact"] > 0 and f["min_shear"] > 0 and f["angular_error"] < 1.e-12


def test_separation_bounds(data):
    s = data["separation"]
    c, q = s["centroid"], s["contrast"]
    for item, nodes, between in ((c, 45, 54), (q, 60, 75)):
        assert item["nodes"]["since"] == nodes and item["between"]["since"] == between
        assert item["between"]["last_margin"] < 0 < item["between"]["margin"]
        bound = item["grid"]
        h = origin.T/192
        assert bound["allowance"] == pytest.approx(h/2*bound["disturbance"]+h**2/8*bound["curvature"])
    assert .019 < c["grid"]["allowance"] < .020 and .083 < q["grid"]["allowance"] < .084
    assert q["nodes"]["margin"] < q["refinement_142_144"] < q["between"]["margin"]
    assert .714 < s["mean_cap"] < .715 and s["mean_screen"]["since"] == 91


def test_angle_bounds(data):
    o = data["occupation"]
    assert o["endpoints"]["first_pass"] == 220 and o["endpoints"]["last_fail"] == 233
    assert o["overlap_threshold"] < o["weight"]
    assert o["length_slack"] > .001
    for method in ("overlap", "length_only", "transverse"):
        assert o[method]["first_pass"] == 261 and o[method]["since"] == 291
    assert o["transverse"]["margin"] > .0017 > o["length_only"]["margin"] > .00048
    assert o["rotation_floor"] > 6.57 and o["speed_floor"] > 1.11
    rows = read("motion_history")["periods"]
    prior = read("level_exchange_history")["periods"][-1]
    for row in rows:
        g0, g1 = [x["occupations"][3] for x in (prior, row)]
        low = (np.arcsin(np.sqrt(g0))+np.arcsin(np.sqrt(g1))-row["rate_integral"])/2
        assert np.sin(low)**2 <= row["ground_band"][0]+1.e-7
        prior = row


def test_projected_mismatch_and_pressure(data):
    cuts = data["cuts"]
    assert [x["turn"] for x in cuts] == [36, 144, 288, 432, 864]
    for c in cuts:
        assert c["join_error"] < 1.e-12
        assert c["duration"] == pytest.approx(c["unavoidable_gap"]/c["drift_cap"])
        assert c["stored_rate"] > .375*c["unavoidable_gap"]**2/origin.T
        assert c["extra_loss_floor"] == pytest.approx(.375*c["unavoidable_gap"]**2*c["duration"]/(3*origin.T))
    assert cuts[-1]["duration"] > .00185 and cuts[-1]["extra_loss_floor"] > 9.e-8
    windows = data["windows"]
    assert windows[-1]["measured_error"] < 6.e-10
    assert np.all(np.diff([w["relative_residual"] for w in windows]) < 0)
    assert min(w["mean_signal"] for w in windows) > 4.2e-5
    assert windows[-1]["relative_residual"] < 2.8e-5
