"""Angular source checks for interacting temporal modes of one spatial wave."""
from itertools import combinations_with_replacement
from types import SimpleNamespace as NS

import numpy as np

from scripts import bhsm_replacement_work as driver
from bhsm.systems import association_mode as mode, timing_kinetic as kin, triad_optical as optical
from bhsm.systems import deformation_return as ret, deformation_optical as previous


def test_single_return_restores_quadratic_geometry_once():
    orders = (16, 20, 34, 44)
    run = mode.build(driver.inputs(), 1, 16, orders)
    grid = run.grid
    flow = optical.Flow(grid, [run.w], [run.z])
    for pair, key in (((-1, 1), kin.O), ((1, 1), (2, 0))):
        expected = previous._sources(grid, run.flow, run.cache, key, run.z)
        current = flow.second(pair)
        for a, b in zip(expected[:3], current[:3], strict=True):
            np.testing.assert_allclose(a, b, rtol=1.e-10, atol=1.e-8)
        assert current[-1] < 1.e-8
    sol, direct = mode.quadratic(run, orders)
    mixed = [ret.mixed_path(run, sol[kin.O], kin.A),
             ret.mixed_path(run, sol[2, 0], kin.neg(kin.A))]
    full = {(-1, 1): sol[kin.O], (1, 1): sol[2, 0]}
    for part in full.values():
        part.motion = ret.new_motion(grid, part)
    current = flow.cubic((-1, 1, 1), full)
    for name in ("brightness", "lapse", "stress"):
        expected = getattr(direct, name)+sum(getattr(x, name) for x in mixed)
        actual = getattr(current, name)
        if name == "stress":
            expected = expected+expected.swapaxes(-2, -1)
            actual = actual+actual.swapaxes(-2, -1)
        np.testing.assert_allclose(expected, actual, rtol=1.e-10, atol=1.e-8)
    forces = kin.project(grid, [direct, *mixed, current])
    np.testing.assert_allclose(forces[-1][:, 1], sum(v[:, 1] for v in forces[:3]),
                               atol=1.e-9, rtol=1.e-10)


def _zero_solutions(flow):
    out = {}
    for pair in combinations_with_replacement(flow.first, 2):
        i, j = (flow.first[k] for k in pair)
        key = kin.add(i.key, j.key)
        zero = np.zeros_like(i.h)
        out[tuple(sorted(pair))] = NS(key=key, z=i.z+j.z, motion=(zero, np.zeros_like(i.q), zero))
    return out


def test_three_columns_at_common_frequency_recombine_exactly():
    # Synthetic test of all products. Equal frequencies permit comparison to a
    # direct run using a single, complex-weighted sum of independent fields.
    resp, v, _ = mode.pole(driver.inputs(), 1, 16)
    grid = kin.Orbits(resp, 12, 18)
    d = resp.d
    base = v/v[np.argmax(abs(v[:d.n]))]
    x, y = base.copy(), base.copy()
    x[d.q] = 0
    y[d.r:] = 0
    ws = [base, x, y]
    z = .96+.02j
    weights = np.array([.7-.3j, -.24+.6j, .2+.7j])
    flow = optical.Flow(grid, ws, [z]*3)
    sol = _zero_solutions(flow)
    all_fields = kin.first_order(grid, weights@np.array(ws))
    reference = kin.transport(grid, all_fields, z, both=False)
    summed = [0., 0., 0.]
    for i, j in combinations_with_replacement(range(1, 4), 2):
        for k in range(1, 4):
            response = flow.cubic((-k, i, j), sol)
            factor = weights[i-1]*weights[j-1]*weights[k-1].conj()
            for m, name in enumerate(("brightness", "lapse", "stress")):
                summed[m] += factor*getattr(response, name)
    for total, name in zip(summed, ("brightness", "lapse", "stress"), strict=True):
        np.testing.assert_allclose(total, getattr(reference, name), atol=1.e-10, rtol=1.e-10)


def test_frequency_selection_and_last_inverse():
    resp, v, _ = mode.pole(driver.inputs(), 1, 16)
    grid = kin.Orbits(resp, 16, 72)
    w = v/v[np.argmax(abs(v[:resp.d.n]))]
    z = [1.018+.0004j, -2.984+.0005j, -1.001+.0007j]
    flow = optical.Flow(grid, [w, w, w], z)
    sol = _zero_solutions(flow)
    for pair, mirror in (((-2, 1), (-1, 2)), ((1, 3), (-3, -1))):
        for a, b in zip(flow.second(pair)[:3], flow.second(mirror)[:3], strict=True):
            np.testing.assert_allclose(a, b.conj(), atol=1.e-9, rtol=1.e-10)
    triple = (-3, 1, 2)
    response = flow.cubic(triple, sol)
    assert abs(response.frequency-(z[0]+z[1]-z[2].conjugate())) < 1.e-12
    projected = flow.retarget(response, z[2])
    other = flow.cubic(triple, sol, target=z[2])
    for key in ("brightness", "lapse", "stress"):
        np.testing.assert_allclose(getattr(projected, key), getattr(other, key),
                                   atol=1.e-10, rtol=1.e-10)
    assert np.max(abs(response.brightness-projected.brightness)) > 1.e-7
