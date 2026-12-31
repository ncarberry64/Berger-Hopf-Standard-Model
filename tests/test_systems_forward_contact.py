"""Compare proper time, surface work and flow without fitting a binary decision."""
import json

import numpy as np
import pytest
from scipy.integrate import quad

from scripts import bhsm_forward_contact as driver
from bhsm.systems import forward_contact as contact
from bhsm.systems.capture_collision import profile
from bhsm.systems.release_front import cut, primitive


@pytest.mark.parametrize("h", [.1, .05, .025, .0125])
def test_clock_from_time_component_and_charge_measure(h):
    r = contact.passage(h)
    # Use the physical velocity of the center, independently of the spatial tangent.
    def lapse(t):
        return np.sqrt(max(0., 1-np.sin(profile(t))**2))
    assert quad(lapse, -h, h, points=[0.])[0] == pytest.approx(r["elapsed_skin_time"], abs=2.e-10)
    assert quad(lambda t: lapse(t)**2, -h, h)[0] == pytest.approx(r["area_per_label_per_width"],
                                                                 abs=1.e-14)
    assert 2*primitive(h)[0] == pytest.approx(r["elapsed_skin_time"], abs=1.e-14)
    assert r["area_fraction"] < r["elapsed_fraction"] < 1.


def test_limiting_orders():
    h = .001
    r = contact.passage(h)
    assert r["elapsed_skin_time"]/h**3 == pytest.approx(np.pi, rel=1.e-6)
    assert r["area_per_label_per_width"]/h**5 == pytest.approx(9*np.pi**2/10, rel=2.e-6)


def test_signed_power_from_forward_window_change():
    h = .1
    for t in [-.1, -.05, .05, .1]:
        dt = 1.e-6
        change = (cut(t+dt, h, "through")-cut(t-dt, h, "through"))/dt
        sample = contact.sample(t, h)
        assert sample["net_power_into_window"] == pytest.approx(change, abs=1.e-7)
        assert t*change < 0
    assert abs(contact.sample(0., h)["net_power_into_window"]) < 1.e-14


def test_regular_controls_advance():
    for r in driver.audit()["results"]["regular_controls"]:
        assert r["elapsed_fraction"] >= r["minimum_length"] > 0
        assert r["area_fraction"] >= r["elapsed_fraction"]**2


def test_pinned_record_and_scope():
    record = json.loads((driver.ROOT/driver.OUTPUT).read_bytes())
    assert driver.encode(driver.audit()) == driver.encode(record)
    assert not any(record[name] for name in ["physical_alpha_derived", "physical_outcome_selected",
                                             "physical_prediction", "formal_promotion",
                                             "FULL_BHSM_COMPLETE"])
