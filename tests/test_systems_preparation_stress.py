"""Independent checks of the optical material preparation diagnostic."""
import json
from math import factorial
from pathlib import Path

import numpy as np
import pytest

from bhsm.systems import preparation_stress as ps


@pytest.fixture(scope="module")
def electron():
    root = Path(__file__).resolve().parents[1]
    return json.loads((root/"artifacts/systems/electron.json").read_bytes())


@pytest.fixture(scope="module")
def pair(electron):
    return ps.Pair(electron, ps.model(*ps.stationary(electron), degree=5), order=8)


def series(c, target, h, s, d, v, acc):
    """Independent Taylor recursion through t^4 with a common changing background."""
    rng = np.random.default_rng(351)
    base = rng.normal(size=(3, len(c), len(c)))
    ht = (base+base.transpose(0, 2, 1))/100
    ht[0] += np.einsum("i,ijk->jk", v, s)
    ht[1] += np.einsum("i,ijk->jk", acc, s)/2
    parts = [h+np.einsum("i,ijk->jk", d, s), *ht]
    terms = [c]
    for k in range(4):
        terms.append(-1j*sum(parts[j]@terms[k-j] for j in range(k+1))/(k+1))
    amp = np.array(terms)@target
    w = np.convolve(amp, amp.conj()).real[:5]
    return w*np.array([factorial(i) for i in range(5)])


def test_shape_derivative_orders(pair):
    c, target, h, s, omega, _ = ps.data(pair)
    base, (g2, g3, g4), q = ps.derivatives(c, target, h, s)
    zero = np.zeros(len(omega))
    fixed = series(c, target, h, s, zero, zero, zero)
    assert abs(fixed[1]) < 1.e-13
    assert fixed[2] == pytest.approx(base, abs=1.e-12)
    for row in np.eye(len(omega)):
        for j, args in enumerate([(row, zero, zero), (zero, row, zero), (zero, zero, row)]):
            trial = series(c, target, h, s, *args)
            assert np.max(abs((trial-fixed)[:j+2])) < 1.e-10
            assert trial[j+2]-fixed[j+2] == pytest.approx(
                [g2@row+row@q@row, g3@row, g4@row][j], abs=1.e-9)


def test_displacement_certificate(pair):
    result = ps.controls(pair)
    c, target, h, s, omega, pressure = ps.data(pair)
    _, gradients, q = ps.derivatives(c, target, h, s)
    gamma = pair.r.a.lam/3
    best = result["best_displacement"]
    assert abs(pressure@best+.5/gamma*np.linalg.norm(omega*best)**2) < 1.e-11
    force = pressure+omega**2*best/gamma
    slope = gradients[0]+2*q@best
    multiplier = slope@force/(force@force)
    assert multiplier > 0 and np.max(abs(slope-multiplier*force)) < 1.e-10
    assert min(np.linalg.eigvalsh(multiplier*np.diag(omega**2)/gamma-2*q)) > 0
    trial = series(c, target, h, s, best, 0*best, 0*best)
    assert trial[2] == pytest.approx(result["best_curvature"], abs=1.e-11)


def test_velocity_and_pressure(pair):
    result = ps.controls(pair)
    c, target, h, s, omega, pressure = ps.data(pair)
    gamma = pair.r.a.lam/3
    optimum = result["best_velocity"]
    assert optimum@optimum/(2*gamma) == pytest.approx(result["relaxation_margin"])
    zero = np.zeros_like(omega)
    fixed = series(c, target, h, s, zero, zero, zero)
    for sign in [-1, 1]:
        trial = series(c, target, h, s, zero, sign*optimum, zero)
        assert trial[3]-fixed[3] == pytest.approx(sign*result["maximum_third_change"])
    release = series(c, target, h, s, zero, zero, -gamma*pressure)
    assert release[4]-fixed[4] == pytest.approx(result["pressure_fourth"], abs=1.e-9)
    assert ps.controls(pair, shear=False)["pressure_fourth"] > 0 > result["pressure_fourth"]


def test_reference_geometry(electron):
    record = ps.audit(electron)
    assert not record["capture_derived"] and not record["physical_prediction"]
    both = record["joint_0_2"]
    assert both["curvature"] == pytest.approx(-.0112140237, abs=2.e-9)
    assert both["best_curvature"] == pytest.approx(.0013041332, abs=2.e-9)
    assert record["joint_0_2_4"]["best_curvature"] >= both["best_curvature"]
