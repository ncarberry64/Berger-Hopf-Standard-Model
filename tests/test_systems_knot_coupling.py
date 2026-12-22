"""Offline reproduction of the saved inputs and the detached-surface comparison."""
import json

import pytest

from scripts import bhsm_knot_coupling as study


def test_coupling_scope_and_pins(tmp_path):
    result = study.audit(study.ROOT)
    assert result == json.loads((study.ROOT/study.OUTPUT).read_bytes())
    assert result["checkpoint"].startswith("ecc4b27f")
    assert result["reference_action"] == "BHSM-AE-4.0.0"
    for key in ("physical_prediction", "reference_action_fitted", "charge_from_linking_derived",
                "detachment_dynamics_derived", "stable_detached_state_derived",
                "material_exchange_derived", "full_parent_solution"):
        assert result[key] is False
    for name in study.PINNED:
        path = tmp_path/name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(b"{}")
        with pytest.raises(ValueError, match="changed checkpoint input "+name):
            study.audit(tmp_path)
        path.write_bytes((study.ROOT/name).read_bytes())
    assert study.audit(tmp_path) == result


def test_saved_controls_against_mode_formula():
    results = study.audit(study.ROOT)["results"]
    for rows in results["interface"]["frozen_to_responding_comparison"].values():
        for row in rows:
            assert float(row["archived_voltage_model_inverse_nm"]) == pytest.approx(
                float(row["voltage_model_formula_inverse_nm"]), rel=1.e-8)
            assert float(row["ratio_to_frozen_mode"]) > 3
    assert results["inverse"]["titanium"]["short_absolute_MHz_below"] == 95
