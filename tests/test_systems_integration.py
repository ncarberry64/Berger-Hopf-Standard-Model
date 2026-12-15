"""The physical map, its limits, negative controls and generated outputs move together."""
from fractions import Fraction as F
import json
import os
from pathlib import Path
import subprocess
import sys

import pytest

from bhsm.systems import cycle, integration, phase_bounds as bounds
from bhsm.systems.model import MATRIX, NOTES, SNAPSHOT, TOPICS, detail, document, load, route, snapshot, validate

ROOT = Path(__file__).resolve().parents[1]


def test_map_and_replay_are_in_sync():
    book, index, obligations, complete = load(ROOT)
    require_topics = {"core", "surface", "cycle", "charged", "event", "atoms", "measurement"}
    assert require_topics <= index.keys()
    assert len(obligations) == 18
    assert (ROOT / NOTES).read_text(encoding="utf-8") == document(book, index, obligations)
    out = snapshot(book, index, obligations, complete, integration.replay(ROOT))
    assert json.loads(json.dumps(out, allow_nan=False)) == json.loads((ROOT / SNAPSHOT).read_bytes())
    result = out["results"]
    assert result["event"]["physical_event_blocks"] is None
    assert len(result["event"]["sector_order"]) == 6
    assert len(result["event"]["fixed_load_reference_second_derivatives"]) == 4
    assert result["family"]["kernel"]["physical_poles"] is None
    assert result["capture"]["capture_rate"] is None
    assert result["matter"]["material"]["capture_residual"] == "0"
    assert result["cycle"]["global_release_epoch"] is None
    assert result["gravity"]["physical_prediction"] is False


def test_export_for_research_tools_is_utf8_from_outside_checkout(tmp_path):
    output = subprocess.check_output(
        [sys.executable, str(ROOT / "scripts" / "bhsm_system.py"), "--json"],
        cwd=tmp_path,
        env=dict(os.environ, PYTHONIOENCODING="cp1252"),
    )
    book, index, *_ = load(ROOT)
    expected = dict(book, topics=[detail(book, index, key) for key in index])
    assert json.loads(output.decode("utf-8")) == expected


def test_feedback_and_link_navigation():
    book, index, *_ = load(ROOT)
    assert route(index, "fields", "molecules") == ["fields", "atoms", "molecules"]
    assert route(index, "cycle", "core") == ["cycle", "core"]
    assert "stress" in detail(book, index, "surface")["receives"]
    assert detail(book, index, "neutral")["receives"]["capture"] == "prepared flavor"
    with pytest.raises(KeyError):
        route(index, "unknown", "core")


@pytest.mark.parametrize("problem", ["duplicate", "link", "matrix", "test", "status"])
def test_incomplete_milestone_rejected(problem):
    book = json.loads((ROOT / TOPICS).read_bytes())
    item = book["topics"][0]
    if problem == "duplicate":
        book["topics"].append(item)
    elif problem == "link":
        item["outputs"]["unavailable"] = "missing"
    elif problem == "matrix":
        book["requirements"].popitem()
    elif problem == "test":
        item["test"] = ""
    else:
        item["status"] = "confirmed"
    with pytest.raises(ValueError):
        validate(book, json.loads((ROOT / MATRIX).read_bytes()))


def test_charge_sign_failure_cannot_cross_interface(monkeypatch):
    Y = integration.derive_hypercharges()
    Y["e_c"] *= -1
    monkeypatch.setattr(integration, "derive_hypercharges", lambda: Y)
    with pytest.raises(ValueError):
        integration.matter_chain()


def test_no_reference_input_during_family_projection(monkeypatch):
    def forbidden(*args):
        pytest.fail("comparison ledger read before projection")

    monkeypatch.setattr(integration, "_read", forbidden)
    family, k = integration.family_chain()
    assert family["kernel"]["outputs"]["relative_rank"] == 2
    assert 0 < k.lo < k.hi < F(1, 2)


def test_on_shell_affine_exclusion_and_threshold_witness():
    _, k = integration.family_chain()
    report = integration.comparison_only(ROOT, k)
    cases = report["violated_triangles"]
    assert len(cases) == 6 and all(F(v[0]) > 0 for v in cases.values())
    t = report["metrics"]
    assert F(t["required_phase_cosine"][1]) < -1
    x, y = map(F, report["reference_mu_tau_e_tau"])
    q = (k.lo - x - (1 - k.lo)*y)/(1 + k.lo)
    lo, hi = map(F, t["off_diagonal_only_distance"])
    assert lo**2 <= q*(1-x-q) <= hi**2
    assert (1-q)*(x+q)-q*(1-x-q) == x
    assert k.lo*(1-q)-(1-k.lo)*y == x+q
    assert bounds.tradeoff(k, x, y, kinetic="1.002") == bounds.box(0)
    assert bounds.tradeoff(k, x, y, diagonal="0.00001").lo > 0
    with pytest.raises(ValueError):
        bounds.tradeoff(k, "0.999", "0.001")


def test_mean_source_and_static_contrast():
    result = cycle.controls()
    assert result["contrast"]["nonconstant_response"] == [(1, "16/15"), (2, "3/10")]
    assert result["contrast"]["static_equation_compatible"]
    assert not result["uniform_offset"]["static_equation_compatible"]
    assert result["uniform_offset"]["constant_response"] is None
    cell = result["expanding_cell"]
    assert cell["net_release_required"] == cell["candidate_store_release"] == "3"
    assert cell["candidate_density_release"] == cell["total_balance_residual"] == "0"


@pytest.mark.parametrize("modes", [[], [(1, 0)], [(0, 0), (0, 1)], [(0, 0), (-1, 1)]])
def test_constant_mode_must_be_explicit(modes):
    with pytest.raises(ValueError):
        cycle.surface_response(modes, radius=2, screening_squared=1, coupling=1)
