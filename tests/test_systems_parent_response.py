"""Check replay, lineage, controls and limits of the parent studies."""
import json

import pytest

from scripts import bhsm_parent_response as study


def test_checkpoint_inputs_and_line_endings(tmp_path):
    for key in study.PINNED:
        p = tmp_path/(study.BASE+key+".json")
        p.parent.mkdir(exist_ok=True, parents=True)
        p.write_bytes(b"{}")
        with pytest.raises(ValueError, match="changed checkpoint input "+key):
            study.inputs(tmp_path)
        original = (study.ROOT/p.relative_to(tmp_path)).read_bytes()
        p.write_bytes(original.replace(b"\r\n", b"\n").replace(b"\n", b"\r\n"))
    assert study.inputs(tmp_path) == study.inputs(study.ROOT)


def test_same_preparation_across_bounds_and_open_requirements():
    report = study.audit(study.ROOT)
    assert report == json.loads((study.ROOT/study.OUTPUT).read_bytes())
    assert report["checkpoint"].startswith("2f7c7200")
    assert not any(report[k] for k in ("formal_promotion", "parent_solved",
                                        "localized_electron_derived", "physical_prediction"))
    r = report["results"]
    assert all(not part["physical_prediction"] for part in r.values())
    assert r["review"]["slip_cycles"] == 12
    assert r["recoil"]["slip"]["cycles"] == r["location"]["cycles"] == 8
    assert r["two_levels"]["displaced_cycles"] == r["two_level_slip"]["cycles"] == 4
    assert not r["material"]["material_channel_sufficient"]
    assert not r["gravity"]["homogeneous_reaction_sufficient"]
    assert r["two_levels"]["initial_positive_particle_energy"]
    assert not r["inventory"]["single_energy_sign_has_nonzero_relative_degree"]
