"""Synthetic differences only, in a declared fixed ensemble."""
from fractions import Fraction as Q
import json
from pathlib import Path

import pytest

from bhsm.systems.magnetic_binding import (
    _boost_residual, audit, recover_ratios, rescale, residual, reversal, work,
)


def test_saved_scope_and_controls():
    path = Path(__file__).resolve().parents[1] / "artifacts/systems/shared_response.json"
    saved = json.loads(path.read_text(encoding="utf-8"))["results"]
    row = audit(saved)
    assert json.loads(json.dumps(row)) == audit(saved)
    assert row["physical_prediction"] is False
    assert row["work_odd_even"] == ["-1/8", "-1/64"]
    assert row["endpoint_product_even_residual"] == "1/64"
    assert row["doubled_field_residual"] == ["0", "0"]
    assert all(map(Q, row["equal_field_assumption_residual"]))
    assert row["max_boost_residual"] == "0"
    saved["mass_magnetic"]["physical_moment"] = 1
    with pytest.raises(ValueError):
        audit(saved)


def test_reversible_work_matches_two_state_subtraction_with_common_source_energy():
    def gap(b):
        source = 30 + 5*b*b
        return (source + 12 - 3*b + b*b) - (source + 10 + b - 2*b*b)

    b = Q(1, 9)
    readings = [gap(x) for x in (-b, 0, b)]
    assert residual(readings, work(b, 4, -6)) == (0, 0)
    assert residual(readings, work(b, 4, 0)) == (0, 3*b*b)
    # The magnetic endpoint product counts the induced term twice.
    assert residual(readings, (-4*b, 6*b*b)) == (0, -3*b*b)


def test_off_diagonal_stress_fails_despite_correct_energy_and_trace():
    zero = ((0, 0, 0),)*3
    shear = ((0, 3, 0), (3, 0, 0), (0, 0, 0))
    energy = (10, 9, 6)
    assert _boost_residual(energy, [zero]*3, work(1, 2, 2)) == 0
    assert _boost_residual(energy, [zero, zero, shear], work(1, 2, 2)) == Q(3, 2)


def test_inverse_with_offsets_and_state_sign_reversal():
    first = (4, 5, 8)  # (odd, even) = (2, 1)
    second = (12, 12, 24)  # (6, 6)
    assert recover_ratios(first, second) == (Q(3, 2), 2)
    assert recover_ratios(first[::-1], second[::-1]) == (Q(3, 2), 2)
    with pytest.raises(ValueError, match="incompatible"):
        recover_ratios(first, second[::-1])
    for triple in [(1, 0, 1), (-1, 0, 1), (2, 2, 2)]:
        with pytest.raises(ValueError, match="single parity"):
            recover_ratios(triple, triple)
    with pytest.raises(ValueError):
        rescale((1, 2), 0, 1)
    with pytest.raises(TypeError):
        work(0.1, 2, 3)


def test_cubic_contamination_fits_first_pair_and_fails_second_strength():
    def sample(b):
        return [20 + x + x*x + x**3 for x in (-b, 0, b)]

    a, b, c = map(sample, (1, 2, 4))
    ratios = recover_ratios(a, b)
    assert residual(b, rescale(reversal(a), *ratios)) == (0, 0)
    assert residual(c, rescale(reversal(b), *ratios)) == (18, 0)
