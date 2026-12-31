"""Keep the prior records immutable and the separate response tests distinct."""
import json

import pytest

from scripts import bhsm_restoration as study


def test_disturbance_lineage_and_line_endings(tmp_path):
    saved, digests = study.inputs(study.ROOT)
    assert len(saved) == len(digests) == 4
    for rel in digests:
        p = tmp_path/rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes((study.ROOT/rel).read_bytes().replace(b"\r\n", b"\n").replace(b"\n", b"\r\n"))
    assert study.inputs(tmp_path) == (saved, digests)
    for rel in digests:
        p = tmp_path/rel
        raw = p.read_bytes()
        p.write_bytes(raw+b" ")
        with pytest.raises(ValueError, match="changed input"):
            study.inputs(tmp_path)
        p.write_bytes(raw)


def test_record_scope_and_compatible_launch():
    report = study.audit(study.ROOT)
    assert report == json.loads((study.ROOT/study.OUTPUT).read_bytes())
    assert report["checkpoint"].startswith("603272ef")
    r = report["results"]
    assert r["odd_contact"]["continuum_release_fraction_below"] == "0.06"
    assert not r["phase"]["phase_return_established"]
    assert r["weights"]["short_interval"]["duration"] == "1/2000"
    assert r["shape_response"]["initial_relative_weight_feedback_is_restoring"]
    assert r["moving_nodes"]["initially_linked_preparations_with_early_rank_loss_exist_on_round_control"]
    assert not any(x["physical_prediction"] for x in r.values())
    for key in ("full_knot_stability_proved", "physical_electron_derived", "parent_solved",
                "physical_prediction", "formal_promotion", "normal_result_transferred_to_opposite_side_launch"):
        assert not report[key]
