"""Integration, immutable inputs and limits on the three controlled reductions."""
import json
import pytest

from scripts import bhsm_knot_response as study


def test_records_replay_and_separation():
    data = study.audit(study.ROOT)
    assert data == json.loads((study.ROOT/study.OUTPUT).read_bytes())
    assert data["checkpoint"].startswith("1bc00188") and data["fixed_cap_linear_response"]
    for key in ("stable_detached_knot_derived", "pressure_closed", "charged_poles_derived",
                "intrinsic_transverse_vertex_derived", "physical_prediction",
                "reference_action_fitted", "formal_promotion"):
        assert not data[key]
    results = data["results"]
    assert results["joint_caps"]["negative_energy_modes"] == 3
    assert not results["separate_caps"]["simultaneous_occupations_included"]
    assert all(not v["physical_prediction"] for v in results.values())
    old = study.inputs(study.ROOT)
    assert results["magnetic"]["C2"][1:] == [
        old[study.OP]["coefficients"][k] for k in ("C2_mu", "C2_e")]
    assert results["separate_caps"]["separate_families"]["e"]["propagating_gauge"] == (
        old["bubble"]["results"]["internal"]["propagating_gauge"])


def test_mutation_detected_in_each_checkpoint_input(tmp_path):
    for key in study.PINNED:
        path = tmp_path/(study.BASE+key+".json")
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(b"{}")
        with pytest.raises(ValueError, match="changed checkpoint input "+key):
            study.inputs(tmp_path)
        original = (study.ROOT/path.relative_to(tmp_path)).read_bytes()
        path.write_bytes(original.replace(b"\r\n", b"\n").replace(b"\n", b"\r\n"))
    assert study.inputs(tmp_path) == study.inputs(study.ROOT)
