"""Independent checks of angular and time budgets on the closed smooth comparison."""
import json
from pathlib import Path

import numpy as np
import pytest

from bhsm.systems import coupled_response as cp, timing_constraints as tc


def saved(name):
    path = Path(__file__).resolve().parents[1]/"artifacts"/"systems"/(name+".json")
    return json.loads(path.read_bytes())


@pytest.fixture(scope="module")
def example():
    row = saved("coupled_response")["results"]["scan"][-1]
    a, state = cp.fp.ec.build(saved("electron"), saved("circulation"))
    r = cp.Response(a, state, row["orders"])
    z, v = cp.restore_leading(r, row)
    w = tc.family(r, row)
    return r, row, v, w, tc.audit(r, row, z, v)


def test_phase_only_is_distinct_from_growing_column(example):
    r, row, _, w, result = example
    np.testing.assert_allclose(w[:, 0], r.initial(row), atol=1.e-12, rtol=0.)
    np.testing.assert_allclose(result["metric_only"], [row["energy"], row["angular"]], atol=1.e-12)
    energy, first, second = result["equal_axes_energy_phi_psi"]
    assert energy < -9.e-5 and first == -second and first > 8.e-8
    assert max(abs(np.array(result["growing_per_norm"]))) < 1.e-8
    assert not result["phase_only_compatible"] and not result["full_constraints_solved"]


def test_examples_balance_in_unreduced_equations(example):
    r, _, v, w, result = example
    d = r.d
    for case in result["examples"]:
        x = w[:, 0]+w[:, [1, 1+2*d.pairs]]@case["data"]
        y = np.r_[x, r.lapse@x, r.beta@x]
        np.testing.assert_array_equal(x[:d.s], w[:d.s, 0])
        assert np.max(abs(d.h[d.r:]@y)) < 1.e-10
        assert abs(y@d.h@y) < 1.e-11 and abs(y@d.g@y) < 1.e-11
        assert abs(abs((v.T@d.g@y)/(v.T@d.g@v))-case["projection"]) < 1.e-7
        assert .97 < case["projection"] < 1.03


def test_real_projection_floor_and_complex_cancellation(example):
    r, _, v, w, result = example
    fixed, free = result["fixed_phase"], result["free_phase"]
    assert 6.5 < fixed["cost_fraction"] < 6.6
    assert .58 < fixed["projection_lower_bound"] < .59
    assert .17 < free["cost_fraction"] < .19
    assert max(free["checks"].values()) < 1.e-9
    # Exercise the real-slice support bound on the entire energy ellipsoid,
    # without also imposing the angular equation.
    h = w.T@r.h@w
    l = np.linalg.cholesky(h[1:, 1:])
    center = np.linalg.solve(h[1:, 1:], -h[1:, 0])
    rng = np.random.default_rng(88)
    y = rng.normal(size=(len(center), 241))
    y /= np.linalg.norm(y, axis=0)
    y = center[:, None]+np.linalg.solve(l.T, y)*np.sqrt(result["squared_energy_radius"])
    x = w[:, [0]]+w[:, 1:]@y
    assert np.max(abs(np.sum(x*(r.h@x), axis=0))) < 1.e-10
    proj = v[:r.d.r].T@r.g
    assert min(abs((proj@x)/(proj@w[:, 0]))) >= fixed["projection_lower_bound"]
