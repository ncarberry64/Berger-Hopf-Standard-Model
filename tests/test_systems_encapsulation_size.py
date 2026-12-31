"""Checks independent of the closed age integrals for the central size response."""
import json
from math import pi
from pathlib import Path

import numpy as np
import pytest
from scipy.special import roots_legendre

from bhsm.systems import encapsulation_size as size


@pytest.fixture(scope="module")
def result():
    path = Path(__file__).resolve().parents[1]/"artifacts"/"systems"/"forward_pressure.json"
    return size.audit(json.loads(path.read_bytes()))


def test_size_threshold_and_return_gap(result):
    assert result["critical_intensity_per_tension"] == pytest.approx(1.52809871)
    low, mid, high = result["cases"]
    assert not low["bounded"] and low["growth_rate"] == pytest.approx(.95881085)
    assert mid["angular_frequency"] == pytest.approx(1.39954295)
    assert high["angular_frequency"] == pytest.approx(1.85102048)
    assert not result["physical_prediction"] and not result["encapsulation_proved"]
    grid = size.flights(32)
    for row in (mid, high):
        load = row["intensity_per_tension"]
        values = [size.dispersion(grid, load, w, oscillatory=True) for w in np.linspace(0, 2, 41)]
        assert values[0] > 0 and values[-1] == pytest.approx(-8)
        assert max(np.diff(values)) < 0
        assert 1 < row["mean_size"]+row["persistent_cosine"] < row["mean_size"] < row["unprepared_upper_bound"]
        assert row["max_refinement"] < 1.e-7


def test_flight_jump_means_and_primitives():
    nodes, weights = roots_legendre(48)
    for mu, side, delay in ((.7, 1, 2.3), (.4, -1, .8), (.03, 1, .09)):
        w = 1.67
        age = delay*(1+nodes)/2
        mean, ramp, second, centered = size.age_functions(mu, side, delay, age, w)
        for values in (ramp, second, centered):
            assert abs(weights@values) < 1.e-12
        _, r, p, u = size.age_functions(mu, side, delay, np.array([0., delay]), w)
        assert r[0]-r[1] == pytest.approx(8*side*mu)
        assert p[0] == pytest.approx(p[1])
        assert u[0]-u[1] == pytest.approx(8j*side*mu*w)
        np.testing.assert_allclose((u[0]+mean)*np.exp(-1j*w*age), centered+mean)
        # The critical quadratic drift uses the same return jump at every flight age.
        h = 1.e-20
        _, r, p, _ = size.age_functions(mu, side, delay, age+1j*h, w)
        np.testing.assert_allclose(r.imag/h, -mean)
        np.testing.assert_allclose(p.imag/h, -ramp)


def test_critical_drift_does_not_relax(result):
    inertia = 0.
    load = result["critical_intensity_per_tension"]
    acc = result["critical_unit_acceleration"]
    for weights, delay in size.flights(32):
        # Unit acceleration gives identical second-primitive values on both faces.
        inertia += np.sum((4/3)*weights*delay)
    assert inertia == pytest.approx(pi/6)
    for t in (0., 1., 3.):
        q = 1+.5*acc*t*t
        d = result["static_coefficient"]*(q-1)+inertia*acc
        assert 4*q-load*d == pytest.approx(acc)


@pytest.mark.parametrize("index", [1, 2])
def test_prepared_size_has_zero_mean_and_both_projections(result, index):
    """Directly integrate the proposed initial data over flight age and direction."""
    row = result["cases"][index]
    load, w = row["intensity_per_tension"], row["angular_frequency"]
    nodes, weights = roots_legendre(28)
    mu, u, v, dnu = size.sky(28)
    _, inside, outside = size.flight(.5, mu, u, v)
    mean, even, odd, norm = 0., 0., 0., 0.
    for e, (delay, _, _) in ((1, outside), (-1, inside)):
        h, _, _, z = size.age_functions(mu[..., None], e, delay[..., None],
                                        delay[..., None]*(nodes+1)/2, w)
        f = h+row["incoming_even_coefficient"]*z.real
        mass = (mu*dnu*delay)[..., None]*weights/8
        mean += np.sum(mass*h*(f-h))
        even += np.sum(mass*z.real*(f-h))
        odd += np.sum(mass*z.imag*(f-h))
        norm += np.sum(mass*f*f)
    assert abs(mean)+abs(odd) < 1.e-11
    assert abs(row["stiffness"]+load*even) < 1.e-6
    assert norm == pytest.approx(row["min_incoming_norm_squared"], rel=1.e-7)
