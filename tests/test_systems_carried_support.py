"""Check the seed identity, support continuity and interrupted return separately."""
import itertools
import json

import pytest

from scripts import bhsm_carried_support as driver
from bhsm.systems.carried_support import enclosed_at, observe, overlap_bounds
from bhsm.systems.gap_retention import retention, directed_flow
from bhsm.systems.spike_flow import velocity


def test_normal_pulse_and_no_synthetic_arrival():
    rows = [("A", "abc"), ("", "abc"), ("", "cba")]
    pending = observe("A", rows)
    assert pending["steps"] == 1 and pending["finding"] == "awaiting_evidence"
    assert pending["enclosed_at_return"] is None
    result = observe("A", rows+[("A", "abc")])
    assert result["steps"] == 2 and result["enclosed_at_return"] == 3
    assert result["finding"] == "return_with_enclosed_spacetime"


def test_stripping_is_a_separate_observation():
    rows = [("A", "abc"), ("", "abc"), ("", "")]
    assert observe("A", rows)["finding"] == "awaiting_evidence"
    for other in ["", "B"]:
        result = observe("A", rows+[(other, "")], stripped_at=2)
        assert result["finding"] == "stripped_no_return_observed"
        assert result["steps"] == 1 and not result["return_observed"]
    assert observe("A", rows+[("A", "abc")], stripped_at=2)["finding"] == (
        "return_conflicts_with_stripping")


def test_presence_and_enclosure_at_one_instant():
    assert enclosed_at("abc", "acd") == {"a", "c"}
    assert enclosed_at("abc", "def") == set()
    assert enclosed_at("abc", None) is None and enclosed_at(None, "abc") is None


def test_history_is_independent_of_current_enclosure():
    first = ("A", "abc")
    for local, amount in [("def", 0), ("dbc", 2), ("", 0), (None, None)]:
        result = observe("A", [first, ("", local), first])
        assert result["return_observed"] and result["common_label_count"] == amount
        assert result["enclosed_at_departure"] == (None if local is None else len(local))
        assert result["enclosed_at_return"] == 3 and not result["stripping_witnessed"]
        assert result["finding"] == "return_with_enclosed_spacetime"


def test_no_prior_residence_required_and_no_later_data_change_departure():
    rows = [("A", "abc"), ("", "d")]
    for tail in [[], [("", "ab")], [("A", None)], [("A", "d")]]:
        assert observe("A", rows+tail)["enclosed_at_departure"] == 1


def test_missing_and_empty_enclosures_at_return_differ():
    rows = [("A", "abc"), ("", "abd")]
    assert observe("A", rows+[("A", None)])["finding"] == "return_enclosure_unknown"
    assert observe("A", rows+[("A", "")])["finding"] == "return_with_empty_envelope"


def test_one_departure_and_valid_stripping_evidence_required():
    for rows in [[("A", "a")], [("", ""), ("A", "a")], [("A", "a"), ("A", "a")],
                 [("A", "a"), ("", "a"), ("A", "a"), ("", "a")]]:
        with pytest.raises(ValueError):
            observe("A", rows)
    for links in ["b", None]:
        with pytest.raises(ValueError):
            observe("A", [("A", "a"), ("", links)], stripped_at=1)


def test_sharp_count_bounds_by_exhaustion():
    pool = set(range(6))
    sets = [[set(a) for a in itertools.combinations(pool, k)] for k in range(7)]
    for i, j in itertools.product(range(7), repeat=2):
        sizes = [len(a & b) for a in sets[i] for b in sets[j]]
        assert overlap_bounds(6, [i, j]) == [min(sizes), max(sizes)]
    for triple in [(3, 3, 3), (5, 5, 5), (3, 4, 6)]:
        sizes = [len(set.intersection(*v)) for v in itertools.product(*(sets[i] for i in triple))]
        assert overlap_bounds(6, triple) == [min(sizes), max(sizes)]


def test_pinned_scopes():
    data = json.loads((driver.ROOT/driver.OUTPUT).read_bytes())
    assert driver.encode(driver.audit()) == driver.encode(data)
    assert not any(data[k] for k in ("physical_envelope_derived", "seed_return_derived", "stripping_law_derived",
                                     "physical_alpha_derived", "physical_prediction", "FULL_BHSM_COMPLETE"))



@pytest.mark.parametrize("slip,expected", [(0., 1.), (.25, .75), (1., 0.), (1.5, 0.)])
def test_returning_gap_and_continuous_residence(slip, expected):
    strokes = [(1., 2., 2.-slip), (1., -2., -2.+slip)]
    result = retention(1., strokes)
    assert result["final_relative_displacement"] == pytest.approx(0.)
    assert result["continuously_retained_fraction"] == pytest.approx(expected)
    # Directly follow an initially uniform collection of labels through each stroke.
    positions = [(i+.5)/1000 for i in range(1000)]
    for dt, v, u in strokes:
        positions = [x for x in (p+dt*(u-v) for p in positions) if 0 < x < 1]
    assert len(positions)/1000 == expected


def test_two_ends_and_change_of_frame():
    strokes = [(1., 0., .25), (1., 0., -.75), (1., 0., .5)]
    boosted = [(dt, v+3, u+3) for dt, v, u in strokes]
    assert retention(1., strokes) == retention(1., boosted)
    assert retention(1., strokes)["continuously_retained_fraction"] == .25


def test_gap_flux_from_archived_velocity():
    from math import asin, pi, sin, cos, sqrt
    from scipy.integrate import quad
    old = driver.load(driver.ROOT, driver.SPIKES)["results"]
    row = old["period"]["cases"]["balanced_net_gap"]
    a, b, c = row["a"], row["b"], row["C"]
    t0 = asin(asin(sqrt(c))/(pi*a/2))
    def density(t):
        return 2*a*cos(t)*float(velocity(1j*a*sin(t), a, b, c).real)
    f = directed_flow(row)
    assert quad(density, 0, t0)[0] == pytest.approx(f["forward"], abs=1.e-9)
    assert -quad(density, t0, pi/2)[0] == pytest.approx(f["backward"], abs=1.e-9)
    assert f["forward"] > .06 and f["signed"] == 0.
