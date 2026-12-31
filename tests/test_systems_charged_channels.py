"""Checks for finite response tomography and self-consistent scalar return."""
import json

import numpy as np
import pytest
from scipy.linalg import expm

from scripts import bhsm_charged_channels as run

moments, source, reaction = run.channel_moments, run.channel_source, run.channel_reaction


def block(rng, n=4):
    a = rng.normal(size=(n, n))+1j*rng.normal(size=(n, n))
    return (a+a.conj().T)/2


def example():
    rng = np.random.default_rng(350)
    common = np.kron(np.eye(2), block(rng))+np.kron(moments.Z, block(rng))
    change = np.kron(np.eye(2), block(rng))+np.kron(moments.Z, block(rng))
    probe = np.kron(moments.X, np.eye(4))
    t = np.array([.04, .31, 1.])
    return rng, common, change, probe, t


def test_recover_three_rotations_at_arbitrary_delay():
    rng, h, _, m, t = example()
    x = .83
    z = np.array([block(rng, 8) for _ in t])
    seed = moments.seeds(t, x, h, m, *moments.moment_contrast(t, x, h, m, z))
    for ti, c, k in zip(t, z, seed):
        np.testing.assert_allclose(k, -1j*(m@c-c@m), atol=1.e-12)
        u = expm(-.8j*(h+x*ti*m))
        # Response to the rotation itself, without using derivative formulas.
        def measured(a):
            f = u@expm(-1j*a*m)
            return np.trace(m@f@c@f.conj().T)
        assert np.trace(m@u@k@u.conj().T) == pytest.approx(
            (measured(.00001)-measured(-.00001))/.00002, abs=2.e-9)
    with pytest.raises(ValueError, match="distinct"):
        moments.seeds([1., 1., 1.], x, h, m, *moments.moment_contrast(t, x, h, m, z))


def test_low_scalar_derivatives_with_noncommuting_fields():
    rng, h, hdot, m, t = example()
    r = np.cross(t, np.ones(3))
    change = r[:, None, None]*block(rng, 8)
    x = 1.21
    jets, coefficients = moments.scalar_jets(t, x, h, m, change, hdot)
    np.testing.assert_allclose(jets[:2], 0., atol=1.e-12)
    low, cross = jets[2, 1]/x, jets[3, 0]/(2*x)
    high = jets[3, 1]/(4*x)+sum(t)*cross/2
    np.testing.assert_allclose(coefficients[0], [[0, 0], [0, low]], atol=1.e-11)
    np.testing.assert_allclose(coefficients[1], [[0, cross], [cross, high]], atol=1.e-11)
    assert min(abs(low), abs(cross), abs(high)) > .001


@pytest.fixture(scope="module")
def solver():
    return source.Source(run.load("electron"))


def test_zero_limit_and_stored_force(solver):
    old = run.load("parent_energy")["results"]["stationary"]
    result = source.derivative_bounds(old)
    assert result["curvature_lower"] > 0 and result["divided_source_lipschitz"] < 1
    assert solver.solve(0.) == pytest.approx(solver.solve(1.e-6), abs=1.e-11)
    for row in old["cases"].values():
        x = row["x"]
        assert x*solver.solve(x) == pytest.approx(row["mass_slope"], abs=1.e-10)
    for x in (.001, .04, .37, 1., 1.499):
        h = .0001
        a, b = solver.solve(x-h), solver.solve(x+h)
        assert abs(b-a) < 2*h*result["divided_source_lipschitz"]
        assert (x+h)*b-(x-h)*a > 2*h*result["curvature_lower"]


def test_both_fields_solve_stationarity_for_a_non_diagonal_form(solver):
    # Positive control matrix, independent of observed masses and of the historical rule.
    g = np.array([[.5, -.125], [-.125, .25]])
    vertex = np.array([1., .75])
    result = reaction.solve(solver, .7, vertex, g)
    h = np.asarray(result["response"])
    y = result["adjusted"]
    np.testing.assert_allclose(np.linalg.solve(g, h)+vertex*y*solver.solve(y), 0., atol=1.e-12)
    assert 0 < y < .7 and y == pytest.approx(.7+vertex@h)
    assert result["stored"] == pytest.approx(h@np.linalg.solve(g, h)/2)
    assert reaction.solve(solver, .7, vertex, np.zeros((2, 2)))["adjusted"] == .7
    with pytest.raises(ValueError, match="positive"):
        reaction.solve(solver, .7, vertex, -g)


def test_geometry_bounds_with_independent_ratios():
    # Synthetic data, including the subinterval near the positivity threshold.
    e, m = .0003, .06
    a, b = 1.034, 1.01
    limits = dict(full_bounds=[.2996, .3085], light_bounds=[.3078, .30815])
    lo, hi = reaction.center_bounds(e, m, a, b, limits)
    rng = np.random.default_rng(123)
    for _ in range(30):
        k = np.r_[rng.uniform(.3078, .30815, 2), rng.uniform(.2996, .3085)]
        q = (np.array([a, b, 1.])-rng.uniform())/k
        c2, c1, _ = np.polyfit([e, m, 1.], q, 2)
        assert c2 > 0 and lo <= -c1/(2*c2) <= hi


def test_feedback_difference_has_right_rotation_normalization():
    pulse = run.channel_impulse
    delta = .015
    raw = np.sin(np.linspace(0, 7, 2*pulse.CELLS+1))
    steps = [2*pulse.STEP, pulse.STEP]
    row = run.channel_transport.feedback(raw, [
        (raw+delta+5*h*h)*np.sin(2*h)/(2*h) for h in steps])
    np.testing.assert_allclose(row["trace"], delta, atol=1.e-14)
    assert row["integral"] == pytest.approx(2*pulse.T*delta)


def test_record_is_an_unforced_continuation():
    report = json.loads((run.ROOT/run.OUTPUT).read_bytes())
    history = json.loads((run.ROOT/run.HISTORY).read_bytes())
    assert not report["physical_masses_derived"] and not report["physical_occupation_selected"]
    assert history["original_case"] == "e" and history["turns"] == 1156
    rows = report["results"]
    assert rows["reaction"]["tree_scale"]["excluded_from"] < .923
    assert not any(rows["reaction"]["centers_compatible"].values())
    assert rows["reaction"]["historical"]["margin_with_errors"] > 0
    old = run.load("encapsulation_history")
    for key, trial in history["trials"].items():
        assert trial["model"] == old["trials"][key]["model"]
        assert trial["turns"] == 1156 and len(trial["trace"]) == 385
        r = rows["transport"]["responses"][key]
        assert r["mixing"] > 0 and r["contact"]["scalar_empty"] == 0
        assert r["reconstruction_error"] < 1.e-8
        assert abs(r["reaction"]["second_return"]) < .02
