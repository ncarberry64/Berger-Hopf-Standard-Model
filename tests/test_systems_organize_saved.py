"""Read-only checks against the two archived optical runs."""
import json
from pathlib import Path

import numpy as np
import pytest

from bhsm.systems.organize_saved import _measure, audit


def _load():
    folder = Path(__file__).resolve().parents[1] / "artifacts" / "systems"
    return [json.loads((folder / (name + ".json")).read_text(encoding="utf-8"))
            for name in ("opposing_current", "flow_preparation")]


def test_periodic_and_drifting_signals():
    wave = np.cos(2 * np.pi * np.arange(129) / 64 + .1)
    stats = _measure(wave, 2)
    assert stats["mean"] == [0., 0.]
    assert stats["strict_reversals"] == [2, 2]
    assert stats["centered_rms"] == pytest.approx([2**-.5] * 2)
    assert stats["change_rms"] == [0.]
    drift = _measure(np.arange(129) / 64, 2)
    assert drift["mean"] == [.5, 1.5]
    assert drift["change_rms"] == [1.]


def test_saved_observables_need_no_overlap_or_budget_reference():
    fixed, moving = _load()
    report = audit(fixed, moving)
    free = report["opposing"]["neutral"]
    assert free["current"]["strict_reversals"] == [4] * 4
    assert free["contrast"]["strict_reversals"][-1] == 8
    assert free["signal"]["mean"][-1] == pytest.approx(.0000418722)
    assert free["signal"]["change_rms"][-1] > .0005
    assert report["opposing"]["bare"]["signal"]["strict_reversals"][-1] == 4
    assert report["preparation"]["joint"]["signal"]["mean"][-1] < 0
    assert report["preparation"]["neutral"]["signal"]["mean"][-1] > 0
    assert report["preparation"]["push"]["current"]["strict_reversals"] == [0] * 8
    assert report["physical_prediction"] is False
    for data, key in ((fixed, "response"), (moving, "coupled")):
        for run in data["results"][key]["runs"].values():
            if "trace" in run:
                run["trace"].pop("share")
                for name in set(run) - {"trace", "cycles"}:
                    del run[name]
    assert audit(fixed, moving) == report


def test_refuse_incomplete_or_nonfinite_returns():
    fixed, moving = _load()
    trace = moving["results"]["coupled"]["runs"]["neutral"]["trace"]
    trace["signal"][1] = float("nan")
    with pytest.raises(ValueError, match="saved signal"):
        audit(fixed, moving)
    trace["turns"].pop()
    with pytest.raises(ValueError, match="saved return grid"):
        audit(fixed, moving)
