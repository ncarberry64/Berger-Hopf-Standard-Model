"""Static checks of the connected energy bound and the sign-weight comparison."""
import json
from pathlib import Path

import numpy as np
import pytest

from bhsm.systems.cycle_beat import beat
from bhsm.systems.exchange_budget import LOWER, RADIUS, UPPER, audit
from bhsm.systems.organize_cost import Reduced
from bhsm.systems.organize_flow import Response, environment
from bhsm.systems.recurrence_live import coordinates


def read(name):
    path = Path(__file__).resolve().parents[1] / "artifacts" / "systems" / (name + ".json")
    return json.loads(path.read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def report():
    return audit(read("electron"), read("recurrence_history"))


def test_saved_energy_and_shell(report):
    assert report["radius"] == pytest.approx(.04912548)
    assert report["positive"] == pytest.approx(.849135794)
    assert report["minimum_at_saved"] + report["environmental_excess"] == pytest.approx(report["live"])
    assert report["envelope"]["shell_floor"] > 20 > report["live"]
    assert report["negative_required"] > .046
    assert report["negative_if_seven_only"] > .084
    assert not report["reachable_endpoint_derived"]


def test_envelope_on_both_blocks():
    layer = environment(read("electron"), 5, 7, 10)
    r, response, reduced = layer.r, Response(layer), Reduced(layer)
    free = beat(layer)[0]
    rng = np.random.default_rng(19)
    for radius in (0., .049, .5, 2., RADIUS):
        c = rng.normal(size=r.size) + 1j*rng.normal(size=r.size)
        c /= np.linalg.norm(c)
        bare = 2*np.vdot(c, free@c).real
        v = rng.normal(size=2*r.a.field_order)
        v *= radius*np.sqrt(r.a.lam)/np.linalg.norm(v)
        v[:r.a.field_order] /= np.sqrt(r.omega2)
        trial = np.r_[c.real, c.imag, v]
        direct = reduced.cost(trial)
        compact = response.minimum(trial, layer.sources(trial)[2]/layer.unit)
        assert abs(direct-compact) < 1.e-9
        assert direct > bare-LOWER
        if radius == 0:
            assert direct < bare+UPPER
        if radius == RADIUS:
            assert direct > 20


def test_all_pair_phases_and_leakage(report):
    layer = environment(read("electron"), 5, 7, 10)
    r, reduced = layer.r, Reduced(layer)
    _, v, band = coordinates(layer)
    p, pairs = report["positive"], report["pairs"]
    assert len(pairs) == 12
    for item, (i, j) in zip(pairs, ((i, j) for i in band[:3] for j in band[3:])):
        lowest = item["levels"][1] == 6.5
        assert item["witness_at_saved_weight"] == lowest
        assert item["excluded_at_saved_weight"] != lowest
        assert item["witness_weight_below"] < item["excluded_weight_above"]
        if lowest:
            assert item["witness_tail_below"] > .022 and item["contrast_floor"] > .81
        else:
            assert item["necessary_tail"] > .0334
        lo, hi = item["static_interval"]
        for theta in (.41, 1.8, 2.9):
            c = np.sqrt(p)*v[:, j] + np.sqrt(1-p)*np.exp(1j*theta)*v[:, i]
            c = np.r_[c, np.zeros(r.a.m)]
            cost = reduced.cost(np.r_[c.real, c.imag, np.zeros(2*r.a.field_order)])
            assert lo-1.e-7 <= cost <= hi+1.e-7
            assert 1-2*np.vdot(c, r.mass@c).real >= item["contrast_floor"] - 1.e-8
