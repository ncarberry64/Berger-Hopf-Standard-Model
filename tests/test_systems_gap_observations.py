"""Common-gap derivative, moving edges and independent measurements."""
import json
from pathlib import Path

import pytest
import sympy as sp

from bhsm.systems import gap_observations as obs


def saved_cell():
    source = Path(__file__).resolve().parents[1]/"artifacts/systems/materials.json"
    return json.loads(source.read_bytes())["results"]["graphene_registry"]["magnetic_cell"]


def test_pressure_identity_with_arbitrary_background_and_moving_edges():
    z, B, mu, slope = sp.symbols("z B mu slope")
    background = sp.Function("f")(B, z)
    omega = background + sp.Function("g")(mu, z) - slope*mu*B
    pressure, magnetization = -omega.diff(z), -omega.diff(B)
    assert magnetization.diff(mu) == slope
    assert pressure.diff(B) == magnetization.diff(z) == -background.diff(z, B)
    assert pressure.diff(B, mu) == 0
    lo, hi = sp.Function("lo")(z), sp.Function("hi")(z)
    jump = magnetization.subs(mu, hi) - magnetization.subs(mu, lo)
    assert sp.simplify(jump.diff(z)-slope*(hi-lo).diff(z)) == 0
    # A changing slope breaks the zero test even though reciprocity still holds.
    changed = omega.subs(slope, z)
    assert -changed.diff(z, B, mu) == 1


def test_common_window_guard_and_signed_changes():
    for chern in (-1, 0, 1):
        case = obs.window_test(chern, (-1, 1), (-1, 2), (-.5, .5))
        # An independently tabulated conductance quantum e^2/h in microSiemens
        # converts a 1 mV carrier energy shift per elementary charge to nA.
        expected = 38.74045865 * chern
        assert float(case["fixed_pair_change_nA_at_either_spacing"]) == pytest.approx(expected)
        jumps = list(map(float, case["edge_to_edge_changes_nA"]))
        assert jumps == pytest.approx([2*expected, 3*expected])
        assert float(case["difference_from_moving_edges_nA"]) == pytest.approx(expected)
        translated = obs.window_test(chern, (-1, 1), (-.75, 1.25), (-.5, .5))
        assert float(translated["difference_from_moving_edges_nA"]) == 0
    with pytest.raises(ValueError, match="strictly inside"):
        obs.window_test(1, (-1, 1), (0, 2), (0, .5))
    with pytest.raises(ValueError, match="integer"):
        obs.sheet_change_nA(.5, 1)
    with pytest.raises(ValueError, match="finite"):
        obs.window_test(1, (-1, 1), (0, float("inf")), (.2, .7))


def test_two_experiments_and_units():
    cell = saved_cell()
    r = obs.audit(cell)
    assert r == json.loads(json.dumps(obs.audit(cell), allow_nan=False))
    magnetic = r["magnetic_gap"]
    assert float(magnetic["equivalent_sheet_change_nA"]) == pytest.approx(96.85115)
    assert float(magnetic["calculated_change_muB_per_cell"]) == pytest.approx(1.35762728)
    proxy = magnetic["indirect_linecut_proxy"]
    assert float(proxy["required_ideal_gap_for_that_scale_meV"]) == pytest.approx(5.524344)
    lo, hi = map(float, magnetic["Hall_activation_endpoint_range_meV"])
    assert lo < magnetic["gap_meV_as_used_by_magnetometry_paper"] < hi
    assert magnetic["figure_2_gate_scan"]["field_mT"] != cell["read_mT"]
    p = r["pressure_scan"]
    assert float(p["normalized_width_secant_per_GPa"]) == pytest.approx(-.17/.67)
    assert not p["one_positive_scale_about_zero_matches_both_trends"]
    assert not r["simultaneous_moment_current_and_pressure_measured"]
    assert not r["physical_prediction"]
    with pytest.raises(ValueError, match="device"):
        obs.audit(dict(cell, area_nm2=100))
