"""Independent controls for the first-plane source sign."""
from fractions import Fraction
import json
from pathlib import Path

import numpy as np
import pytest
from scipy.linalg import expm

from bhsm.systems import opposing_sign as sign
from bhsm.systems.loop_launch import Overlap


@pytest.fixture(scope="module")
def pair():
    name = Path(__file__).resolve().parents[1]/"artifacts/systems/electron.json"
    return Overlap(json.loads(name.read_text(encoding="utf8")), 6)


def test_record(pair):
    data = sign.audit(pair.a.electron)
    assert data["release"]["period_mean"] == "-8735887/19819800"
    assert data["release"]["half_period"] == "-1537366/495495"
    assert not data["includes_other_plane"]
    assert not data["physical_prediction"]


def test_locally_balanced_phases(pair):
    for angle in [0, .485, 1.55, np.pi, 5.27]:
        state = pair.initial(np.exp(1j*angle))
        # Even arbitrary transverse data cannot give a residual shift at zero charge.
        pair.unpack(state)[2][:] = np.linspace(-.03, .05, pair.a.field_order)
        row = sign.projected(pair, state)
        assert abs(row["weighted_contrast"]) < 1.e-12
        assert abs(row["field"]) < 1.e-12
        assert abs(row["projection"]-(119-47*np.cos(angle))/65) < 1.e-11
        assert row["projection"] > 7/8


def test_free_circulation(pair):
    c = pair.a.seed
    state = np.r_[c, 0*c, np.zeros(2*pair.a.field_order)]
    row = sign.projected(pair, state)
    assert abs(row["weighted_contrast"]-25/28) < 1.e-12
    assert abs(row["upper"]+83/56) < 1.e-11
    assert abs(row["projection"]+17/6) < 1.e-11


def test_field_and_spin_bounds(pair):
    rng = np.random.default_rng(382)
    for _ in range(7):
        state = rng.normal(size=pair.initial(-1.).shape)
        state[:2*pair.size] /= np.linalg.norm(state[:2*pair.size])
        state[2*pair.size:] *= .015
        row = sign.projected(pair, state)
        assert abs(row["projection"]-sign.by_vertices(pair, state)) < 1.e-11
        assert 0 < abs(row["field"]) <= row["field_bound"]
        assert row["lower"] < row["projection"] < row["upper"]
    with pytest.raises(ValueError):
        sign.projected(pair, 2*state)


def test_exact_frequency_series_against_larger_basis(pair):
    coeff = sign.free_series()
    assert sum(coeff) == Fraction(166, 65)
    a = pair.a
    h = a.free[:a.m, :a.m]
    for time in [.033, .78, 1.2, np.pi/2, np.pi]:
        state = pair.initial(-1.)
        x, y, _, _ = pair.unpack(state)
        c = expm(-1j*h*time)@x[:a.m]
        x[:a.m], y[:a.m] = c.real, c.imag
        reference = sum(float(b)*np.cos(2*k*time) for k, b in enumerate(coeff))
        assert abs(sign.by_vertices(pair, state)-reference) < 1.e-10


def test_fixed_optical_maxwell_jet(pair):
    state = pair.initial(-1.)
    first = pair.rate(0., state)
    x, y, p, w = pair.unpack(first)
    assert max(np.linalg.norm(a) for a in [x, p, w]) < 1.e-11
    # V'(time) and the first transverse derivative vanish. Include the original mass.
    second = np.r_[pair.base@y, 0*y, 0*p, 0*w]
    values = []
    for j in range(1, 4):
        v = sign.Rotation(pair, j)
        m = v.t
        c = state[:pair.size]
        values.append(4*(y@m@y+c@m@second[:pair.size]))
    d = np.array([-8/15, 8*np.sqrt(1.5)/35, 16/(35*np.sqrt(2))])
    curvature = d@(3*np.array(values)/(np.sqrt(2)*np.arange(2, 5)**2))
    assert abs(curvature-5424/65) < 1.e-10
