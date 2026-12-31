"""Tests of the return loop beyond the prescribed-speed controls."""
import numpy as np
import pytest

from bhsm.systems import recirc_loop as loop, recirc_static, transfer_rays
from scripts import bhsm_returning_flow as driver


@pytest.fixture(scope="module")
def bath():
    return transfer_rays.stationary(driver.load(driver.ROOT, driver.ELECTRON))


@pytest.fixture(scope="module")
def model(bath):
    return loop.model(*bath)


def test_saved_materialization():
    data = driver.audit()
    assert driver.encode(data) == (driver.ROOT/driver.OUTPUT).read_bytes().replace(b"\r\n", b"\n")
    assert not any(data[key] for key in ["physical_prediction", "formal_promotion", "FULL_BHSM_COMPLETE"])
    c = data["results"]["closed"]
    assert c["launch"]["signal"][-1] == pytest.approx(.99813849, abs=2.e-7)
    assert c["reversal"]["signal"][-1] == pytest.approx(1.00071486, abs=2.e-7)
    assert c["reversal"]["budget"][40] < .87
    assert min(c["reversal"]["work"]) < 0 < max(c["reversal"]["work"])


def test_angular_source_against_free_orbit_integral(model, bath):
    # Unshifted direct response from stationary free label quadrature.
    changes = recirc_static.moments(*bath, 32)[:, 0]
    bare = -model.scale*model.k.T@model.bulk[:, 1]/np.sqrt(2)
    assert np.allclose(bare, changes[1:4], atol=2.e-11, rtol=0)
    expected = np.sum(model.read*model.a*np.sqrt(2)*bare/(1+model.a/3))/model.scale**2
    assert loop.target(model)[3] == pytest.approx(expected, abs=1.e-13)


def test_orbit_norm_and_frequencies(bath):
    m = loop.model(*bath, degree=5)
    n = loop.model(*bath, degree=5, order=36)
    assert np.max(abs(m.q-n.q)) < 1.e-11
    for t in [.19, 1.54, 2.7]:
        p = m.rotation(t)
        assert np.max(abs(p.T@m.bulk@p-m.bulk)) < 1.e-11
        assert np.max(abs(p@m.rotation(np.pi-t)-np.eye(len(p)))) < 1.e-11


@pytest.mark.parametrize("ratio", [.1, 1., 20.])
def test_zero_torque_and_angular_inventory(model, ratio):
    u, sky = np.eye(len(model.q))[:2]
    inertia, speed, eq, signal = loop.steady(model, ratio)
    assert model.scale*(model.bulk[0]@eq+inertia*speed) == pytest.approx(-5., abs=1.e-10)
    shifted = eq+model.k@(model.a*(model.k.T@model.bulk@(eq-sky)))
    assert np.max(abs(shifted-u*speed)) < 1.e-12
    assert signal == pytest.approx(-.0004981465185, abs=1.e-12)
    for fraction in [0., .45]:
        _, w, _, d = loop.steady(model, ratio, fraction)
        assert d == pytest.approx(fraction*signal, abs=1.e-13)
        assert w == speed


def test_least_cost_kick(model):
    inertia, _, _, d, kick, bound = loop.target(model)
    assert abs(model.bulk[0]@kick) < 1.e-13
    assert loop.storage(model, kick, 0., inertia) == pytest.approx(4*bound)
    read = (model.read*model.a)@model.k.T@model.bulk/model.scale
    assert read@kick == pytest.approx(-2*d)
    for z in np.eye(len(kick)):
        perturbed = kick/2+z+(read@z/d)*kick/2
        assert abs(read@perturbed+d) < 1.e-12
        assert loop.storage(model, perturbed, 0., inertia) >= bound-1.e-12


@pytest.mark.parametrize("eps", [0., .1, .5, .9, 1.])
def test_history_and_reconstruction(model, eps):
    run = loop.evolve(model, eps=eps, inertia_ratio=.6, reverse=True, cycles=2, cells=180)
    assert max(loop.reconstruct(model, run, .6)) < 1.e-7
    if eps in (0., 1.):
        assert max(abs(run["budget"]-4)) < 1.e-10
    else:
        assert 0 < run["budget"][-1] < 4


def test_transparency_cannot_launch(model):
    run = loop.evolve(model, eps=0., cycles=2)
    assert max(abs(run["signal"])) == max(abs(run["speed"])) == 0.


def test_reject_unphysical_inputs(model):
    for kw in [dict(inertia_ratio=0.), dict(eps=-.1), dict(eps=1.01)]:
        with pytest.raises(ValueError):
            loop.evolve(model, **kw)
