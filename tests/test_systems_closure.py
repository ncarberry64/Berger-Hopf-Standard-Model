"""Reproducible links from the last checkpoint to the combined response limits."""
import json
from pathlib import Path
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/"scripts"))
import bhsm_closure as study


def test_input_pin_and_replay(tmp_path):
    inputs, hashes = study.inputs(ROOT)
    assert len(inputs) == len(hashes) == 7
    assert inputs[0]["checkpoint"].startswith("7b63deca")
    (tmp_path/study.BASE).mkdir(parents=True)
    for path in hashes:
        raw = (ROOT/path).read_bytes().replace(b"\r\n", b"\n")
        (tmp_path/path).write_bytes(raw.replace(b"\n", b"\r\n"))
    payload = study.encode(tmp_path)
    assert payload == (ROOT/study.OUTPUT).read_bytes().replace(b"\r\n", b"\n")
    record = json.loads(payload)
    assert record["checkpoint"].startswith("83ff6173")
    assert record["reference_action"] == inputs[0]["reference_action"]
    assert not any(record[k] for k in ("parent_solved", "physical_electron_derived",
                                      "formal_promotion", "physical_prediction",
                                      "full_recovery_with_preserved_winding"))
    with (tmp_path/study.BASE/"redistribution.json").open("ab") as f:
        f.write(b" ")
    with pytest.raises(ValueError, match="changed input redistribution"):
        study.inputs(tmp_path)


def test_compare_rejects_mismatched_domains():
    results = json.loads((ROOT/study.OUTPUT).read_bytes())["results"]
    response, reset, motion = [results[k] for k in ("response", "reset", "motion")]
    assert study.compare(response, reset, motion) == results["joint"]
    assert not results["joint"]["sufficient_history_is_required_for_winding"]
    assert not results["source"]["additional_free_material_current_in_tested_sector"]
    assert not results["pressure"]["launch"]["electrostatic_tip_force_balanced_by_smooth_join"]
    for key, value in [("time_closed", ["0", "2"]), ("reciprocal_integral_at_most", "1/7999"),
                       ("integrated_non_photon_free_leg_rms_forcing_below", "0.001")]:
        with pytest.raises(ValueError, match="inverse hypotheses"):
            study.compare({**response, key: value}, reset, motion)
