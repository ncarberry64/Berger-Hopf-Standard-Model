"""Exact forward weights independent of the held-out table."""
import json
from fractions import Fraction as F
from math import gcd
from pathlib import Path

import pytest

from bhsm.systems import sm_surface_labels as model


def test_color_selection_requires_three_distinct_filters():
    assert not model.options(1)["color_exchange"]
    assert model.options(2)["pair_fits"] and not model.options(2)["complement_switches_block"]
    assert model.options(5)["complement_switches_block"] and model.options(5)["pair_dimension"] == 10
    assert not any(model.options(n)["pair_fits"] for n in range(4, 100))
    assert model.select() == 3


def test_primitive_relation_and_all_complements():
    for n in (2, 3, 5, 6):
        y0, y, t, q = model.diagonal(n)
        assert gcd(*y0) == 1 and sum(y0) == 0
        assert q[0] == F(-1, n) and q[-1] == 0 and q[-2] == 1
        for m in range(1 << (n+2)):
            for v in (y, t, q):
                assert sum(x for i, x in enumerate(v) if m >> i & 1) == -sum(
                    x for i, x in enumerate(v) if not m >> i & 1)


def test_affine_counterexample():
    for m in range(32):
        def alternate(k):
            return F((k >> 3) & 1)-F(1, 2)
        assert alternate(m) == -alternate(31-m)
        assert alternate(m & ~16) == alternate(m | 16)
    assert alternate(8)-alternate(16) == 1 and alternate(0) != 0


def test_exchange_response_and_five_color_control():
    out = model.forward()
    assert out["total_square_change"] == "0"
    assert out["primitive_relative"] == [-2, -2, -2, 3, 3]
    assert [p["square_change"] for p in out["weak_raising"]] == ["1/3"]*3+["-1"]
    for p in out["weak_raising"]:
        a, b = (out["rows"][str(p[k])] for k in ("lower", "upper"))
        assert F(b["Q"])-F(a["Q"]) == 1
        assert F(b["square"])-F(a["square"]) == F(p["square_change"])
    extra = model.doublets(5)
    assert extra[1]["multiplicity"] == 10
    assert sum(r["multiplicity"]*F(r["change"]) for r in extra) == 0


def test_held_out_target_does_not_select_the_weights():
    path = Path(__file__).resolve().parents[1]/"artifacts/systems/seed_patterns.json"
    reference = json.loads(path.read_bytes())
    first = model.forward()
    out = model.audit(reference)
    assert out["comparison"]["states"] == 16 and not out["physical_prediction"]
    assert out == model.audit(reference)
    reference["results"]["internal"]["left_basis"]["3"]["Q"] = "1"
    with pytest.raises(ValueError, match="held-out weight"):
        model.audit(reference)
    assert model.forward() == first
