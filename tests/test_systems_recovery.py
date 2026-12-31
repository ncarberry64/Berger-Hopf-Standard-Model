"""Verification of saved data and scope of the common recovery interval."""
import json

import pytest

from scripts import bhsm_recovery as study


def test_five_inputs_and_replay(tmp_path):
    inputs, hashes = study.inputs(study.ROOT)
    assert len(hashes) == len(inputs) == 5
    for name in hashes:
        p = tmp_path/name
        p.parent.mkdir(exist_ok=True, parents=True)
        p.write_bytes((study.ROOT/name).read_bytes().replace(b"\r\n", b"\n").replace(b"\n", b"\r\n"))
    assert study.inputs(tmp_path) == (inputs, hashes)
    for name in hashes:
        p = tmp_path/name
        raw = p.read_bytes()
        p.write_bytes(raw+b" ")
        with pytest.raises(ValueError, match="changed input"):
            study.inputs(tmp_path)
        p.write_bytes(raw)
    assert study.encode(tmp_path) == (study.ROOT/study.OUTPUT).read_bytes().replace(b"\r\n", b"\n")


def test_same_launch_and_different_intervals():
    result = json.loads(study.encode(study.ROOT))
    common = result["joint_conclusion"]
    assert result["checkpoint"].startswith("7fc5330e") and common["preserves_degree"] == -1
    assert common["assumes_common_smooth_development"] and not common["full_return_established"]
    r = result["results"]
    assert all(not row["physical_prediction"] for row in r.values())
    assert r["combined_launch"]["explicit_duration_for_entire_open_weight_window"] is None
    assert r["finite_time"]["duration_factor_vs_saved_interval"] == 50
    assert not r["finite_time"]["launch"]["future_bounds_on_responding_solution_verified"]
    assert r["material"]["incompatible_for_nonzero_trace"]
    assert r["relative_weights"]["initial_relative_restoring_sign"]
    assert not any(result[k] for k in ("physical_prediction", "parent_solved", "formal_promotion",
                                       "physical_electron_derived"))
