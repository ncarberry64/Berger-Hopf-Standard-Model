"""Independent checks of the signed variation and tensor relaxation."""
import json
from pathlib import Path

import numpy as np
import pytest

from bhsm.systems import organize_cost as oc
from bhsm.systems.directional_vertices import Rotation


@pytest.fixture(scope="module")
def electron():
    root = Path(__file__).resolve().parents[1]
    return json.loads((root/"artifacts/systems/electron.json").read_bytes())


@pytest.fixture(scope="module")
def layer(electron):
    _, lam = oc.constants(electron)
    return oc.Layer(electron, oc.model(None, lam/3, degree=3, rigid_only=True), order=6)


def test_trials_keep_momenta_and_lower_the_budget(electron, monkeypatch):
    def no_target(*args, **kwargs):
        raise AssertionError("selected column requested")
    monkeypatch.setattr(oc.Layer, "solve", no_target)
    data = oc.audit(electron)
    trials = data["cutoff_trials"]
    assert [r["radial_order"] for r in trials] == [4, 8, 12, 16]
    assert all(0 < r["gauss"] < .001 and 0 < r["angular"] < .05 for r in trials)
    assert np.max(np.diff([r["total"] for r in trials])) < -15.9
    assert data["raw_pressure_controls"]["speed_quartic"] < 0
    assert data["dynamical_stability"] == "open"
    assert not data["physical_prediction"]


def test_signed_spectrum_and_rigid_source(layer):
    r, a = layer.r, layer.r.a
    k = np.arange(1, a.order+1)
    levels = np.r_[a.n+1.5, a.n+1.5+2*k, -a.n-.5-2*k]
    energy = np.hypot(levels, a.mu)
    assert np.linalg.eigvalsh(r.base) == pytest.approx(np.sort(np.r_[energy, -energy]))
    rigid = Rotation(r, 0)
    assert np.max(abs(rigid.t-a.n*np.eye(r.size))) < 1.e-11
    assert np.max(abs(rigid.mag)) == 0
    assert 2*layer.loop.scale*layer.inventory == pytest.approx(-2*a.n)


def test_finite_complex_variation_with_full_gauss_load(layer):
    rng = np.random.default_rng(3131)
    r = layer.r
    x, z = rng.normal(size=(2, r.size))
    x, z = x/np.linalg.norm(x), z/np.linalg.norm(z)
    state = np.r_[x, 0*x, np.zeros(2*r.a.field_order)]
    reduced = oc.Reduced(layer)
    coeff = reduced.path(state, z)
    for t in (.001, .137, .469, .999):
        trial = np.sqrt(1-t)*state
        trial[r.size:2*r.size] = np.sqrt(t)*z
        assert reduced.cost(trial)-reduced.cost(state) == pytest.approx(
            coeff@(t**np.arange(1, 5)), abs=1.e-11)
    # A pure phase rotation leaves all real moments unchanged.
    assert np.max(abs(reduced.path(state, x))) < 1.e-12


def test_velocity_quartic_and_exact_shear(layer):
    reduced = oc.Reduced(layer)
    r = layer.r
    state = r.initial(1.)
    second, fourth = reduced.speed_path(state)
    # Both degree-zero diagonal and shear contribute. The former has conserved means.
    assert fourth == pytest.approx(-2/(9*r.a.lam)*(1/8.8+1/8), abs=1.e-10)
    for t in (-.75, .25, .75):
        moved = state.copy()
        moved[-r.a.field_order] = t
        assert reduced.cost(moved)-reduced.cost(state) == pytest.approx(
            t**2*second+t**4*fourth, abs=1.e-10)
