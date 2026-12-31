"""Independent doublet and charged-current exchange checks."""
from fractions import Fraction as Q
import json

import numpy as np
import pytest
from sympy import Matrix, Rational, eye, zeros

from bhsm.interface.bhsm_standard_model_gauge_vertices import su2_fundamental_generators
from bhsm.systems import weak_matching as weak


def test_complete_retained_weak_basis():
    result = weak.retained()
    rows = result["one_family"]
    assert rows["Q_L"]["per_family_upper_lower_indices"] == [[0, 1], [2, 3], [4, 5]]
    assert rows["Q_L"]["charges"] == ["2/3", "-1/3"]*3
    assert rows["L_L"] == {"charges": ["0", "-1"], "per_family_upper_lower_indices": [[0, 1]]}
    for name in ("u_c", "d_c", "e_c", "nu_c"):
        assert rows[name]["per_family_upper_lower_indices"] == []
    assert result["charged_current_count"] == 12
    assert result["trace_T3_squared"] == "6"


def test_charge_step_is_checked_on_each_copy(monkeypatch):
    original = weak.multiplet_generators

    def flipped(name, group):
        a, b, c = original(name, group)
        return (a, -b, -c) if name == "Q_L" else (a, b, c)

    monkeypatch.setattr(weak, "multiplet_generators", flipped)
    with pytest.raises(ValueError, match="Q_L"):
        weak.retained()


def test_direct_scalar_gradient_and_neutral_kernel():
    fields = [*su2_fundamental_generators(), np.eye(2)/2]
    direction = np.array([1.7, -2.1, .4, -.8])
    v = 3.4
    shift = sum(t*w for t, w in zip(fields, direction)) @ np.array([0, v/np.sqrt(2)])
    h = weak.doublet_hessian()
    assert h.nullspace() == [Matrix([0, 0, 1, 1])]
    assert np.vdot(shift, shift).real == pytest.approx(
        v**2 * direction @ np.array(h, dtype=float) @ direction/2)


def test_real_current_elimination_matches_ordered_pair_and_fermi_convention():
    # A complex current and its adjoint probe both real components.
    current = 3 - 2j
    drive = np.array([current.real, current.imag])
    h = np.array(weak.doublet_hessian()[:2, :2], dtype=float)
    data = weak.audit()
    tree = data["single"]
    assert -drive @ np.linalg.solve(h, drive)/2 == pytest.approx(
        -float(tree["PL_pair_times_v2"])*abs(current)**2)
    assert tree["ordered_pairs"] == 144
    assert tree["one_minus_gamma5_pair_times_v2"] == "1/2"
    assert tree["sqrt2_c_F_times_v2"] == "1"
    assert tree["c_F_squared_times_v4"] == "1/2"
    assert json.loads(json.dumps(data)) == data
    for key in ("physical_prediction", "empirical_input_used", "AE2_background_matched",
                "physical_c_F_frozen", "scale_calibrated"):
        assert data[key] is False


def test_schur_projection_matches_direct_inverse_and_survives_hidden_basis_change():
    h = Matrix([[Rational(1, 4), Rational(1, 8), 0],
                [Rational(1, 8), 2, 1], [0, 1, 3]])
    e = Matrix([[1, 0, 1], [1, 2, 1], [1, 1, -1]])
    direct = e*h.inv()*e.T/2
    for basis in (eye(3), Matrix([[1, 0, 0], [0, 1, 2], [0, -1, 3]])):
        answer = weak.projected_exchange((basis.T*h*basis).tolist(), (e*basis).tolist())
        assert Matrix(answer["PL_pair_times_v2"]) == direct
        assert answer["universal"] is False
    assert (direct - 2*Matrix.ones(3)).is_positive_semidefinite


def test_equal_diagonals_and_universality_are_each_insufficient():
    cases = weak.audit()["controls"]
    assert cases["aligned"]["same_as_single"] is True
    assert cases["universal_shift"]["same_as_single"] is False
    assert cases["universal_shift"]["universal"] is True
    assert cases["universal_shift"]["PL_pair_times_v2"] == [["32/15"]*2]*2
    pair = cases["equal_diagonals"]
    assert pair["universal"] is False
    assert pair["PL_pair_times_v2"] == [["32/15", "28/15"], ["28/15", "32/15"]]


@pytest.mark.parametrize("h,e", [
    ([], []), ([[1]], [[1]]), ([["1/4"]], [[2]]), ([["1/4"]], [[1, 1]]),
    ([["1/4", 1], [1, 4]], [[1, 0]]), ([["1/4", 1], [1, 3]], [[1, 0]]),
    ([["1/4", 1], [0, 5]], [[1, 0]]),
])
def test_invalid_or_nonpositive_reduction_rejected(h, e):
    with pytest.raises(ValueError):
        weak.projected_exchange(h, e)


def test_no_rounding_into_exact_universality():
    with pytest.raises(TypeError):
        weak.projected_exchange([[.25]], [[1]])
    mismatch = weak.projected_exchange([[Q(1, 4), 0], [0, 1]], [[1, 0], [1, Q(1, 10**25)]])
    assert mismatch["universal"] is False
    assert Matrix(mismatch["source_residual"]) != zeros(2, 1)
