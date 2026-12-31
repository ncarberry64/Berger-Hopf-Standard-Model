"""Variational preparation, constrained budgets and coupled histories."""
import json

import numpy as np
import pytest

from bhsm.systems import recirc_loop, transfer_rays
from bhsm.systems.preparation_design import Layer, maximize
from bhsm.systems.preparation_history import errors, history, start
from bhsm.systems.preparation_joint import joint
from bhsm.systems.preparation_stress import data
from bhsm.systems.preparation_waves import Waves
from scripts import bhsm_flow_preparation as driver


@pytest.fixture(scope="module")
def layer():
    electron = driver.load(driver.ROOT, driver.ELECTRON)
    sky = recirc_loop.model(*transfer_rays.stationary(electron), degree=5)
    return Layer(electron, sky, order=7)


def test_angular_minimum_and_multiplier(layer):
    m = layer.loop
    a = layer.initial("neutral")[0]
    center = layer.prepared(a)
    first, second = layer.steady_fields(layer.sources(a)[2])
    for i, direction in enumerate(np.eye(layer.degree)):
        test = layer.prepared(a, direction)
        _, l, r, v = test
        left, right = layer.shifted(layer.sources(a)[2], m.bulk@l, m.bulk@r, v)
        assert max(abs(left-right-(first-second)-layer.cov[:, i])) < 1.e-11
        assert abs(layer.budget(test)-layer.budget(center)-.5*layer.cov[i, i]) < 1.e-11
        assert abs(m.bulk[0]@l+layer.mass*v[0]-layer.inventory) < 1.e-11
        assert max(abs((r+layer.start)[layer.mean])) < 1.e-11


def test_maximizer_is_a_global_bound():
    rng = np.random.default_rng(14)
    g = np.array([.08, .01, -.02])
    h = np.array([[.01, -.03, 0], [-.03, .02, .01], [0, .01, -.03]])
    x, maximum = maximize(g, h, 1.)
    assert abs(maximum-g@x-x@h@x) < 1.e-13
    mu = .5*x@(g+2*h@x)
    assert min(np.linalg.eigvalsh(mu*np.eye(3)-h)) > 0
    sphere = rng.normal(size=(1000, 3))
    sphere /= np.linalg.norm(sphere, axis=1)[:, None]
    assert np.max(sphere@g+np.sum((sphere@h)*sphere, axis=1)) < maximum


def test_strain_age_projection(layer):
    w = Waves(layer)
    check = Waves(layer, order=16)
    assert np.max(abs(w.q-check.q)) < 1.e-12
    assert np.max(abs(w.k.T@w.bulk@w.k-.8*np.eye(4))) < 1.e-12
    assert np.max(abs(w.rot@w.bulk-w.bulk@w.rot)) < 1.e-12
    assert np.max(abs(w.q@np.diag(w.split)-np.diag(w.split)@w.q)) < 1.e-12
    assert np.all(w.rk[:, :2] == 0.)
    assert max(abs(w.split*w.k[:, 1])) > 0


@pytest.mark.parametrize("case", ["angular", "shape", "joint"])
def test_controls_use_same_budget(layer, case):
    w = Waves(layer)
    prep, d, rays = start(layer, case, w)
    c, target, _, ops, _, pressure = data(layer)
    cost = layer.budget(prep)+.5*(d@(w.freq2*d)+rays@w.bulk@rays)
    cost += w.scale*pressure@d+rays@w.bulk@w.k@d
    assert abs(cost-layer.budget(layer.initial("neutral"))) < 1.e-10
    assert max(abs(rays[(w.split == 0) & (abs(w.rot).sum(axis=0) == 0)])) == 0
    x, l, r, v = prep
    m = layer.loop
    sources = layer.sources(x)
    first, second = layer.shifted(sources[2], m.bulk@l, m.bulk@r, v)
    h = layer.operators(layer.r.unpack(x)[2], *sources[:2], (first-second)/layer.unit)[0]
    h += w.scale*np.einsum("i,ijk->jk", d, ops)
    curvature = 2*((target@h@c)**2-(target@c)*(target@h@h@c))
    if case == "joint":
        assert curvature == pytest.approx(joint(layer, w)[3]["best"], abs=1.e-11)
        assert curvature > .004
    elif case == "shape":
        assert 0 < curvature < .002
    else:
        assert curvature < -.008


def test_relative_equilibrium(layer):
    h = history(layer, "steady", cycles=1, cells=96)
    assert max(abs(h["share"]-1)) < 1.e-10
    assert max(abs(h["flex"])) < 1.e-10
    assert max(abs(h["cut"]+h["shear"])) < 1.e-12
    assert max(errors(layer, h).values()) < 1.e-9


@pytest.mark.parametrize("eps", [0., .25, 1.])
def test_recoil_work_and_passivity(layer, eps):
    h = history(layer, "neutral", cycles=1, cells=96, eps=eps)
    assert max(errors(layer, h).values()) < 1.e-7
    if eps == .25:
        assert h["cut"][-1] > .01 and h["shear"][-1] > 1.e-6
        assert h["total"][0]-h["cut"][-1] < layer.budget(layer.initial("steady"))
    else:
        assert max(abs(h["cut"]+h["shear"])) == 0.


def test_comparison_record():
    record = json.loads((driver.ROOT/driver.OUTPUT).read_bytes())
    for k in driver.INPUTS:
        driver.load(driver.ROOT, k)
    assert not record["physical_prediction"] and not record["FULL_BHSM_COMPLETE"]
    s = record["results"]["coupled"]["runs"]
    assert s["joint"]["first_loss"] < s["neutral"]["first_loss"]
    assert s["joint"]["peak_share"] < s["neutral"]["peak_share"]
    for mode in ("neutral", "joint", "shape", "angular", "light", "no_strain"):
        assert s[mode]["first_loss"] > s[mode]["first_angular_floor"] > s[mode]["margin"]
    assert s["push"]["low_share"] > .999
