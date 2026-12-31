"""Checks on saved samples only, including arbitrary subgrid start times."""
import json
from pathlib import Path

import numpy as np
import pytest

from bhsm.systems.cycle_record import STEP, _bounds, _scan, audit


@pytest.fixture(scope="module")
def runs():
    path = Path(__file__).resolve().parents[1] / "artifacts" / "systems" / "self_organization.json"
    report = audit(json.loads(path.read_text(encoding="utf-8")))
    assert not report["asymptotic_locking_decided"]
    assert not report["integration_error_certified"]
    return report["runs"]


def test_repeating_observables_can_spend_energy():
    t = np.arange(129) * STEP
    wave = np.sin(t)
    rows = np.column_stack([wave, 2*wave + 7, np.ones_like(wave)])
    result = _scan(rows, .01*t, .02*t)
    assert result["pairs"] == 1
    assert max(result["common"]["errors"].values()) < 1.e-14
    assert result["common"]["first_power"] == pytest.approx(.01)
    assert result["common"]["minimum_energy_change"] == pytest.approx(-.03*2*np.pi)


def test_intervals_need_only_interior_samples():
    # All loss between adjacent stored points occurs near one edge or the other.
    # Delayed entry followed by early exit can omit both partial cells.
    points = np.arange(129)
    loss = points * .001
    bounds = _bounds(loss)
    assert bounds["flight_loss"] == pytest.approx(.063 - 1.e-9, abs=2.e-12)
    assert bounds["power_from_one_flight"] == pytest.approx((.063 - 1.e-9) / (65*STEP))
    assert bounds["power_from_two_steps"] == pytest.approx((.001 - 1.e-9) / (3*STEP))
    loss[27] = loss[26]
    assert _bounds(loss)["power_from_two_steps"] == 0
    loss[27] -= .0001
    with pytest.raises(ValueError, match="mixing loss"):
        _bounds(loss)


def test_source_and_probe_prefer_different_grid_lags(runs):
    for name in ("1", "3", "5", "7", "plus", "minus"):
        run = runs[name]
        assert run["pairs"] == 16641
        assert run["source"]["lag"] == 64
        assert run["probe"]["lag"] == 90
        assert max(run["common"]["errors"].values()) > .653
        assert run["bounds"]["power_from_two_steps"] > 0
    main = runs["5"]
    assert main["bounds"]["power_from_one_flight"] == pytest.approx(.002042072339)
    assert main["source"]["start"] == 155
    assert main["source"]["errors"]["signal"] == pytest.approx(.7969975)
    assert main["source"]["first_loss"] == pytest.approx(.0329261673)


def test_compare_refinements_only_where_both_records_exist(runs):
    baseline = runs["5"]["first"]["errors"]
    for key in ("time", "fine"):
        row = runs[key]
        assert row["pairs"] == 1
        assert row["bounds"]["cell_loss"] > 0
        for name, value in baseline.items():
            assert abs(row["first"]["errors"][name] - value) < .000024
