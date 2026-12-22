"""Independent tensor and rank checks for a matched static stress variation."""
from fractions import Fraction as F
import json
from pathlib import Path

import pytest
import sympy as sp

from bhsm.systems import stress_gravity as sg
from bhsm.systems.matter import transverse_stress


X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1)
PLUS = (F(3, 5), F(4, 5), 0)
MINUS = (F(3, 5), -F(4, 5), 0)
SEED = ((2, -3, 7), (-3, -5, 4), (7, 4, 6))


def test_saved_shear_control_and_support():
    path = Path(__file__).resolve().parents[1] / "artifacts/systems/shared_response.json"
    saved = json.loads(path.read_bytes())["results"]
    result = sg.audit(saved)
    assert json.loads(json.dumps(result, allow_nan=False)) == sg.audit(saved)
    assert not result["physical_prediction"]
    balance = result["support_balance"]
    assert balance["unsupported_partial_contractions_only"] == {
        "boost_x": "8", "clock": "12", "null_x": "8"}
    assert balance["matched_total"] == {"boost_x": "6", "clock": "6", "null_x": "6"}
    assert result["finite_mode"]["null_differences_x_y_plus_minus"] == [
        "0", "0", "48/25", "-48/25"]
    saved["matter_cycle"]["same_trace_with_shear"]["individual"][0]["unit_change"][3] = "1"
    with pytest.raises(ValueError):
        sg.audit(saved)


def test_trace_reversal_and_infinitesimal_boost_directly():
    # Four-dimensional trace reversal for a nontrivial static coefficient.
    eta = sp.diag(-1, 1, 1, 1)
    source = sp.Matrix([[13, 0, 0, 0], [0, 3, 2, 0], [0, 2, -1, 0], [0, 0, 0, 0]])
    rev = source - eta*sp.trace(eta*source)/2
    stress = [[int(x) for x in row] for row in source[1:, 1:].tolist()]
    b, clock, null = sg.source_rows(Z, 13, stress, [X, Y, PLUS])
    assert clock == 2*rev[0, 0]
    for n, expected in zip([X, Y, PLUS], null):
        ell = sp.Matrix([1, *n])
        assert (ell.T*rev*ell)[0] == expected
    for j in range(3):
        boost = sp.zeros(4)
        boost[0, j+1] = boost[j+1, 0] = 1
        derivative = boost*source + source*boost.T
        assert tuple(derivative[0, 1:]) == b[j]


@pytest.mark.parametrize("k", [(1, 2, 3), (0, 0, 0), (-1, F(1, 3), 2)])
def test_compact_symbol_against_normalized_projector(k):
    sigma = sp.Matrix(sg.balanced_shear(k, SEED, "7/5"))
    v = sp.Matrix(k)
    assert sigma*v == sp.zeros(3, 1)
    assert sigma.trace() == 0
    assert sigma == sigma.T
    if any(k):
        proj = sp.eye(3) - v*v.T/v.dot(v)
        raw = proj*sp.Matrix(SEED)*proj
        assert sigma == sp.Rational(7, 5)*v.dot(v)**2*(raw-raw.trace()*proj/2)
    else:
        assert sigma == sp.zeros(3)


def test_scalar_pressure_and_independent_shear_recovery():
    _, clock, light = sg.source_rows(Z, 0, transverse_stress(Z, 1), [X, Y, PLUS])
    assert (clock, light) == (2, (1, 1, 1))
    # Separate density, pressure and off-diagonal shear, then check an unused ray.
    readings = [(X, 16), (Y, 12), (PLUS, F(384, 25))]
    partial = sg.reconstruct_z(15, readings[:2])
    assert [v["value"] for v in partial["individual"]] == ["13", "3", "-1", None]
    complete = sg.reconstruct_z(15, readings)
    assert [v["value"] for v in complete["individual"]] == ["13", "3", "-1", "2"]
    dual = complete["determined_basis"][-1]
    assert dual["equation_weights"] == ["0", "-3/8", "-2/3", "25/24"]
    assert dual["residual_gain_l1"] == "25/12"
    assert sg.reconstruct_z(15, readings + [(MINUS, F(288, 25))])["rank"] == 4
    with pytest.raises(ValueError, match="incompatible"):
        sg.reconstruct_z(15, readings + [(MINUS, 12)])


def test_projected_metric_symbol_is_a_local_derivative():
    # For this compact control, inversion of the static Laplacian leaves a
    # polynomial transverse symbol. Use a non-axial mode and nonzero trace seed.
    k = (4, -3, 2)
    sigma = sg.balanced_shear(k, SEED)
    _, clock, null = sg.source_rows(k, 0, sigma, [PLUS])
    v, n, q = sp.Matrix(k), sp.Matrix(PLUS), sp.Matrix(SEED)
    expected = v.dot(v)*(n.dot(q*n) - q.trace()/2) + v.dot(q*v)/2
    assert clock == 0
    assert null[0] / int(v.dot(v)) == expected


def test_reject_unsupported_or_oblique_to_wavevector():
    for k in (Z, (0, 0, 0)):
        with pytest.raises(ValueError):
            sg.source_rows(k, 1, SEED, [X])
    with pytest.raises(ValueError):
        sg.source_rows(Z, 3, transverse_stress(Z, 1), [Z])
    with pytest.raises(ValueError):
        sg.reconstruct_z(1, [((1, 1, 0), 2)])
