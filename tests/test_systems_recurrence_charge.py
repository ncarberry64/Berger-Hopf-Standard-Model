"""Checks of static columns, exact charge ambiguity and the saved one-flight bounds."""
from fractions import Fraction
import json
from pathlib import Path

import numpy as np
import pytest

from bhsm.systems.organize_flow import environment
from bhsm.systems.recurrence_charge import _read, audit, bounds


def _load(name):
    path = Path(__file__).resolve().parents[1] / "artifacts" / "systems" / (name + ".json")
    return json.loads(path.read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def report():
    return audit(_load("electron"), _load("cycle_test"))


def test_static_columns_and_force_threshold():
    layer = environment(_load("electron"), 3, 5, 8)
    rng = np.random.default_rng(732)
    for _ in range(4):
        state = rng.normal(size=layer.size)
        state[:2*layer.r.size] /= np.linalg.norm(state[:2*layer.r.size])
        state[2*layer.r.size:] *= 1.e-4
        row = _read(layer, state)
        for key, (lo, hi) in row["ranges"].items():
            assert lo <= row[key] <= hi
    assert bounds(5, 1, 7, 0)["contrast"][0] > 0
    assert bounds(5, 1, -21, 0)["contrast"][1] < 0


def test_same_moments_can_hide_a_reversal(report):
    pair = report["reversal"]
    assert Fraction(pair["weight"]) == Fraction(3320625, 7367473)
    assert float(Fraction(pair["contrast_amplitude_squared"])) == pytest.approx(.107141079**2)
    assert len(pair["current"]) == 7 and pair["current"][0] < -9
    assert not pair["dynamical_solution_claimed"]
    saved = report["saved"]
    assert report["turn"] == 36
    assert saved["current"] < 0 < saved["centroid"] < saved["contrast"]
    assert saved["contrast"] == pytest.approx(.240199863)
    assert saved["ranges"]["contrast"] == [-1, 1]


def test_saved_simpson_gain_and_lower_limits(report):
    for name, turns in (("matched", 36), ("refined", 4)):
        run = report[name]
        n = run["cells"]
        w = np.tile([2., 4.], n//2)/(3*n)
        phase = 4*np.pi*np.arange(n)/n
        for shift in np.linspace(0, np.pi, 77):
            extremal = w@abs(np.cos(phase-shift))
            assert extremal < run["real_gain_bound"]
        assert len(run["periods"]) == turns
        for row in run["periods"]:
            assert row["range_lower"] > .501
            assert row["centroid_lower"] > .159
            assert row["zero_source_upper"] < .054
    assert report["matched"]["periods"][-1]["centroid_lower"] == pytest.approx(.160246642)
