"""DTN inverse checks against the scalar critical field and full elastic tensor."""
import numpy as np
import pytest

from bhsm.systems import dtn_response as dtn


def test_path_and_ambiguity():
    data = dtn.audit()
    slope = data["D_plus_4Jc_K_per_angstrom"]
    assert slope == pytest.approx(-31.16045)
    assert data["endpoint_sensitivity_K_per_angstrom"] == pytest.approx([-35.13255, -27.76963])
    for j in (0, -2.5, -6.5):
        assert dtn.forward(slope-4*j, j) == pytest.approx(.78)
    assert data["prior_as_quoted_in_SI"]["field_slope_T_per_kbar"] == pytest.approx(.250317)
    assert data["pressure_model"]["field_slope_T_per_kbar"] == pytest.approx(.753455)
    assert not data["individual_slopes_identified_by_Hc2"]
    assert not data["independent_validation_of_pressure_fit"]


def test_uniaxial_and_hydrostatic_columns():
    row = dtn.elastic()
    c = np.array([[26.1, 15.3, 12.4], [15.3, 26.1, 12.4], [12.4, 12.4, 14.2]])
    axial = np.linalg.solve(c, [0, 0, 1])[2]
    pressure = np.linalg.solve(c, [1, 1, 1])[2]
    assert row["room_temperature_Ezz_GPa"] == pytest.approx(1/axial)
    assert row["factor_from_listed_values"] == pytest.approx(axial/pressure)
    assert abs(row["printed_factor"]-axial/pressure) > 2
    assert row["conditional_Ezz_GPa_fixed_factor"] == pytest.approx(
        np.array([23.1, 1.7])*pressure/axial)
    assert not dtn.audit()["elastic_factor_used_for_field_constraint"]


def test_noninvertible():
    with pytest.raises(ValueError):
        dtn.required(1, 0)
