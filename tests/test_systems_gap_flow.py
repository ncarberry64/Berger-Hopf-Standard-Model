"""Verify both checkpoint inputs, claim levels and the stored replay."""
import json

import pytest

from scripts import bhsm_gap_flow as study


def test_integrated_gap_audit(tmp_path):
    value = study.audit(study.ROOT)
    assert value == json.loads((study.ROOT/study.OUTPUT).read_bytes())
    assert value["checkpoint"].startswith("e65d04a1")
    assert value["reference_action"] == "BHSM-AE-4.0.0"
    assert len(value["results"]) == 7
    for key in ("physical_prediction", "reference_action_fitted", "electron_knot_selected",
                "carbon_state_derived", "metric_origin_of_observed_moment_established",
                "steady_terminal_current_derived", "full_parent_solution"):
        assert value[key] is False
    for name in study.PINNED:
        item = tmp_path/name
        item.parent.mkdir(parents=True, exist_ok=True)
        item.write_bytes(b"{}")
        with pytest.raises(ValueError, match="changed checkpoint input "+name):
            study.audit(tmp_path)
        item.write_bytes((study.ROOT/name).read_bytes())
    assert study.audit(tmp_path) == value
