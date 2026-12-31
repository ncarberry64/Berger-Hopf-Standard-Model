"""Checks for the proposed minimum support ratio and two topology changes."""
import json

import pytest

from scripts import bhsm_support_pulse as driver
from bhsm.systems.support_pulse import count_steps, cycle


def test_step_parity_and_repeated_samples():
    assert count_steps([1, 1, 0, 0, 1]) == dict(departures=1, returns=1, steps=2, net_presence=0)
    assert count_steps([1, 0, 1, 0, 1])["steps"] == 4
    assert count_steps([1, 0])["net_presence"] == -1
    assert count_steps([0, 1])["net_presence"] == 1
    assert count_steps([1, 1, 1])["steps"] == 0


def test_cycle_measure_and_clock_relabeling():
    a = cycle([(1, 1, 5), (0, 1, 1)], 2)
    b = cycle([(1, .5, 5), (1, .5, 5), (0, 1, 1)], 2)
    c = cycle([(1, 2, 2.5), (0, 1, 1)], 2)
    assert a == b
    assert a["minimum_share"] == c["minimum_share"] == 1/3
    assert a["direct_share"] == c["direct_share"] == 5/6
    assert a["time_share"] != c["time_share"]


def test_supply_phase_is_separate_from_minimum():
    a = cycle([(1, 1, 5), (0, 1, 1)], 2)
    b = cycle([(1, 1, 1), (0, 1, 5)], 2)
    assert a["minimum_share"] == b["minimum_share"] != a["time_share"]
    assert a["passes_direct_budget_only"] and not b["passes_direct_budget_only"]
    assert a["minimum_share"] == cycle([(1, 1, 15), (0, 1, 3)], 6)["minimum_share"]


def test_invalid_cycles():
    for row in [[], [(1, 1, 2)], [(1, 1, 1), (0, 0, 1)], [(1, 1, 0), (0, 1, 0)],
                [(1, 1, 1), (.5, 1, 1), (0, 1, 1)], [(1, 1, 1), (0, 1, 1)]*2]:
        with pytest.raises(ValueError):
            cycle(row, 1)


def test_moment_witness_and_small_window_limit():
    old = driver.load(driver.ROOT, driver.CONTACT)["results"]
    out = driver.audit()["results"]["clock_comparisons"]
    for r, row in zip(out, old["limiting_windows"]+old["regular_controls"]):
        p, a = r["positive_fraction_lower"], r["extremal_height"]
        assert 0 < p <= 1 and 0 < a < 1
        assert p*a == pytest.approx(row["elapsed_fraction"])
        assert p*a*a == pytest.approx(row["area_fraction"])
        assert r["binary_identity_defect"] > 0
    assert abs(out[3]["positive_fraction_lower"]-5/9) < 2.e-5


def test_record_scope():
    data = json.loads((driver.ROOT/driver.OUTPUT).read_bytes())
    assert driver.encode(driver.audit()) == driver.encode(data)
    assert not data["results"]["isolated_pinch_is_return_cycle"]
    assert not any(data[k] for k in ("physical_alpha_derived", "physical_cycle_derived",
                                     "support_measure_selected", "minimum_support_derived",
                                     "physical_prediction", "FULL_BHSM_COMPLETE"))
