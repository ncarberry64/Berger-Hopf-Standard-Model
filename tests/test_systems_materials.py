"""The materials screen consumes the held-field checkpoint without changing it."""
import json

import pytest

from scripts import bhsm_materials as study


def test_materials_source_and_scope(tmp_path):
    record = study.audit(study.ROOT)
    assert record == json.loads((study.ROOT/study.OUTPUT).read_bytes())
    assert record["checkpoint"].startswith("f29a0352")
    assert len(record["results"]) == 6
    assert not any(record[k] for k in ("physical_prediction", "physical_spin_derived",
                                      "electron_knot_selected", "material_exchange_derived",
                                      "stable_spacing_derived", "reference_action_fitted"))
    for name in record["inputs_sha256_lf"]:
        item = tmp_path/name
        item.parent.mkdir(parents=True, exist_ok=True)
        item.write_bytes(b"{}")
        with pytest.raises(ValueError, match="changed checkpoint input "+name):
            study.audit(tmp_path)
        item.write_bytes((study.ROOT/name).read_bytes())
    assert study.audit(tmp_path) == record
