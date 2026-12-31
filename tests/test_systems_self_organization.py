"""Independent checks on the geometry response and unsteered moving releases."""
import json

import numpy as np
import pytest

from bhsm.systems import organize_flow as flow, transfer_rays
from bhsm.systems.preparation_design import Layer
from bhsm.systems.preparation_history import history
from bhsm.systems.preparation_skin import basis
from scripts import bhsm_self_organization as driver


@pytest.fixture(scope="module")
def electron():
    return driver.load(driver.ROOT, driver.ELECTRON)


@pytest.fixture(scope="module")
def layer(electron):
    return flow.environment(electron, 5, 5, 7)


@pytest.mark.parametrize("n", [1, 3, 5, 7])
def test_neutral_family(electron, n):
    l = flow.environment(electron, n, 5, 7)
    x, left, right, v = l.initial("neutral")
    assert abs(x@x-1) < 1.e-11
    rho, current, angular = l.sources(x)
    assert np.linalg.norm(rho)+np.linalg.norm(current) < 1.e-11
    assert np.linalg.norm(angular) > 0
    assert abs(l.bare(x)-(2*n+3)) < 1.e-10
    assert abs(l.loop.scale*l.loop.bulk[0]@left+n) < 1.e-10
    assert np.linalg.norm(v)+np.linalg.norm(left+right) == 0
    assert np.linalg.norm(l.history) < 1.e-11


def test_no_stationary_column_or_inherited_sky(monkeypatch, electron):
    def forbidden(*args, **kwargs):
        raise AssertionError("unexpected source preparation")

    monkeypatch.setattr(Layer, "solve", forbidden)
    monkeypatch.setattr(transfer_rays, "stationary", forbidden)
    l = flow.environment(electron, 3, 5, 6)
    assert np.all(flow.Response(l).stress.reference == 0)
    result = history(l, cells=64, free_launch=l.initial("neutral"))
    assert "share" not in result
    assert np.ptp(result["contrast"]) > .1 and max(result["strain"]) > 0


def test_reduced_energy_away_from_release(layer):
    response = flow.Response(layer)
    x = layer.initial("neutral")[0]
    rng = np.random.default_rng(231)
    for _ in range(4):
        s = x+.001*rng.standard_normal(len(x))
        c = s[:2*layer.r.size]
        c /= np.linalg.norm(c)
        response.fixed(s)  # verifies independent reduction for general current and pressure
        b = layer.sources(s)[2]/layer.unit
        w, z = response.shifts(b)
        assert b@(w+z-response.offset) < 0
    assert np.linalg.eigvalsh(layer.susceptibility-layer.l1)[0] > 0


def test_sharp_signal_barrier(layer):
    response = flow.Response(layer)
    m = layer.loop
    x = layer.initial("neutral")[0]
    fixed = response.fixed(x)
    b = layer.sources(x)[2]/layer.unit
    w, z = response.shifts(b)
    multiplier = -(m.read@(w+z))/(m.read@layer.cov@m.read)*m.read
    _, left, _, v = layer.prepared(x, multiplier)
    right = layer.prepared(x, -multiplier)[2]
    a, c = layer.shifted(b*layer.unit, m.bulk@left, m.bulk@right, v)
    assert abs(m.read@(a+c)) < 1.e-11
    cost = layer.budget((x, left, right, v))-layer.budget(layer.prepared(x))
    assert abs(cost-fixed["erase_signal_cost"]) < 1.e-11


def test_opposite_flex_same_cost(layer):
    a, b = [flow.launch(layer, k) for k in (.01, -.01)]
    assert abs(layer.budget(a)-layer.budget(b)) < 1.e-12
    assert np.linalg.norm(a[-1]+b[-1]) == 0 and a[-1][0] == 0
    assert abs(np.linalg.norm(a[-1])-.01) < 1.e-14


def test_contact_coercivity_and_jacobi_norm(layer):
    c = flow.coercivity(layer)
    assert .04 < c["uniform_margin"] < c["matrix_margin"]
    assert c["flight_margin"] > 0
    y, w = np.polynomial.legendre.leggauss(36)
    k = basis((1+y)/2, layer.degree)[1]
    assert np.max(abs(k.T@(((1+y)*w/4)[:, None]*k)-np.eye(layer.degree))) < 1.e-11


def test_projected_flight_identity(layer):
    trial = flow.run(layer, cycles=2, cells=192)
    assert max(trial["checks"].values()) < 1.e-7
    assert trial["max_flight_residual"] < 2.e-6
    assert trial["min_excess"] >= 0


def test_record_and_refinements():
    record = json.loads((driver.ROOT/driver.OUTPUT).read_bytes())
    for name in driver.INPUTS:
        driver.load(driver.ROOT, name)
    assert record["inputs_sha256_lf"] == driver.INPUTS
    assert not record["physical_prediction"] and not record["FULL_BHSM_COMPLETE"]
    result = record["results"]["flow"]
    assert result["raw_tensor_load"] and not result["target_selected"]
    assert result["max_sample_change"]["time"]["signal"] < 1.e-8
    assert result["max_sample_change"]["fine"]["signal"] < 1.e-6
    for key in ("1", "3", "5", "7", "plus", "minus"):
        case = result["runs"][key]
        last = case["periods"][-1]
        assert last["minimum"] < 0 < last["maximum"]
        assert last["swing"] > last["mean_size"] > 0
        assert last["charge_min"] < 0 < last["charge_max"]
        assert all(p["loss"] > 0 for p in case["periods"])
        assert max(case["checks"].values()) < 1.e-7
