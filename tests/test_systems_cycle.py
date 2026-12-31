"""Continuity with the saved recovery record and conditional radius projection."""
import json
from pathlib import Path
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/"scripts"))
import bhsm_cycle as study


def test_record_and_limits():
    prior, hashes = study.inputs(ROOT)
    saved = json.loads((ROOT/study.OUTPUT).read_bytes())
    assert hashes == saved["inputs_sha256_lf"] and len(hashes) == 5
    assert saved["checkpoint"].startswith("664eeb27")
    assert saved["reference_action"] == prior[0]["reference_action"]
    assert not any(saved[key] for key in ("physical_prediction", "parent_solved", "formal_promotion",
                                         "physical_electron_derived", "full_recovery_with_preserved_winding"))
    result = saved["results"]
    r, w = result["rank"], result["fixed_material"]
    assert study.bridge(w, r, prior[2]["mu0"], prior[0]) == result["homogeneous_projection"]
    assert not result["homogeneous_projection"]["later_bounds_derived_from_initial_data"]
    assert not result["moving_material"]["pointwise_return_solved"]
    assert not w["round_pressure"]["periodic_momentum_from_these_terms_alone"]
    with pytest.raises(ValueError):
        study.bridge(w, r, ".002", prior[0])
    with pytest.raises(ValueError):
        study.bridge(w, {**r, "Dirac_budget": "1/30000"}, prior[2]["mu0"], prior[0])


def test_line_endings_and_changed_input(tmp_path):
    _, digests = study.inputs(ROOT)
    (tmp_path/study.BASE).mkdir(parents=True)
    for rel in digests:
        raw = (ROOT/rel).read_bytes().replace(b"\r\n", b"\n")
        (tmp_path/rel).write_bytes(raw.replace(b"\n", b"\r\n"))
    assert study.inputs(tmp_path)[1] == digests
    with (tmp_path/study.BASE/"induction.json").open("ab") as f:
        f.write(b" ")
    with pytest.raises(ValueError, match="changed input induction"):
        study.inputs(tmp_path)
