"""The only change to the preceding results is the cap normalization."""
import json
from math import pi

import pytest

from scripts import bhsm_flow_support as study


def test_inputs_and_correction(tmp_path):
    for key in study.PINNED:
        path = tmp_path/(study.BASE+key+".json")
        path.parent.mkdir(exist_ok=True, parents=True)
        path.write_bytes(b"{}")
        with pytest.raises(ValueError, match="changed checkpoint input "+key):
            study.inputs(tmp_path)
        raw = (study.ROOT/path.relative_to(tmp_path)).read_bytes()
        path.write_bytes(raw.replace(b"\r\n", b"\n").replace(b"\n", b"\r\n"))
    formation = study.inputs(tmp_path)["knot_response"]["results"]["formation"]
    for key in ("formation", "reverse"):
        assert float(formation[key]["northern_charge_over_q"]) == pytest.approx(-16/(27*pi))


def test_replay_with_no_transfer_between_reductions():
    report = study.audit(study.ROOT)
    assert report == json.loads((study.ROOT/study.OUTPUT).read_bytes())
    assert report["checkpoint"].startswith("77bd7987") and report["electric_contact_retained"]
    assert not any(report[key] for key in ("stable_electron_knot_derived", "pressure_closed",
               "physical_prediction", "formal_promotion", "reference_action_fitted",
               "same_state_across_reductions"))
    data = report["results"]
    assert all(not r["physical_prediction"] for r in data.values())
    assert data["winding"]["relative_winding_sequence"] == [-1, 0, 1, -1]
    assert not data["winding"]["raw_local_continuity_exact"]
    assert not data["local_scale"]["fixed_angular_parent_footprint"]["energy_transferred_to_cap_problem"]
    assert not data["held_magnetic_torque"]["support_response_selected"]
    assert not data["pole_pressure"]["full_pressure_closure"]
    assert not data["normal_spread"]["normal_equation_closed"]
