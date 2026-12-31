"""Two-plane moments, reciprocal work, steady states and launch controls."""
import json

import numpy as np
import pytest
from scipy.special import eval_jacobi, eval_legendre

from bhsm.systems import recirc_loop, transfer_rays
from bhsm.systems.directional_vertices import Rotation
from bhsm.systems.opposing_motion import budget, checks, evolve
from bhsm.systems.opposing_pair import Pair, saddle
from bhsm.systems.radial_induction import Energy
from scripts import bhsm_opposing_current as driver


@pytest.fixture(scope="module")
def bath():
    electron = driver.load(driver.ROOT, driver.ELECTRON)
    return electron, recirc_loop.model(*transfer_rays.stationary(electron), degree=5)


@pytest.fixture(scope="module")
def pair(bath):
    return Pair(*bath, order=7)


def test_orbit_average_and_residual(pair):
    m = pair.loop
    for p, q in [(.37, -.21), (.1, .81), (-.63, -.62)]:
        z = p*q+np.sqrt((1-p*p)*(1-q*q))*np.cos(np.arange(21)*2*np.pi/21)
        for j in range(1, 6):
            k = np.sqrt(2*(j+1))*(p+q)/2*eval_jacobi(j, 0, 1, z)
            expected = np.sqrt((j+1)/2)*(eval_legendre(j, p)*eval_legendre(j+1, q)
                                          +eval_legendre(j+1, p)*eval_legendre(j, q))
            assert np.mean(k) == pytest.approx(expected, abs=1.e-13)
    j = np.arange(1, 6)
    beta = (j+1)/((2*j+1)*(2*j+3))
    assert np.max(abs(pair.response-np.diag(1/3-beta))) < 1.e-12
    ratio = 1-np.diag(pair.susceptibility)/pair.static
    assert max(abs(ratio[:3]+1/np.array([9, 34, 83]))) < 1.e-12


def test_rigid_filter_polynomial(pair):
    y = pair.r.a.y
    phi = pair.r.a.p[:, 1:4]/2
    f = phi@(-pair.loop.read[:3]*pair.static[:3]/np.array([9, 34, 83]))
    assert max(abs(f+(2295*y**3-1800*y**2-9060*y+6022)/63495)) < 1.e-13
    row = pair.report(pair.initial("bare")[0])
    assert row["signal"]*pair.loop.scale**2 == pytest.approx(60749/177786, abs=1.e-11)


def test_charged_reciprocity(pair):
    rng = np.random.default_rng(7)
    state = pair.initial("neutral")[0]+rng.normal(size=pair.size)*.0003
    shift = rng.normal(size=pair.degree)*.003
    source = pair.sources(state)
    expected, flow, _ = Energy(pair.r, 0).jet(state)
    assert pair.bare(state) == pytest.approx(expected, abs=1.e-11)
    for i, w in enumerate(shift):
        value, rate, _ = Rotation(pair.r, i+1).jet(state)
        assert value == pytest.approx(source[2][i], abs=1.e-11)
        flow += w*rate
    assert max(abs(flow-pair.rate(state, source, shift))) < 1.e-11


@pytest.mark.parametrize("saved", [True, False])
def test_relative_equilibrium(bath, saved):
    p = Pair(*bath, order=6, saved=saved)
    state, left, right, speed = p.initial("steady")
    m = p.loop
    a, b = p.fields(p.sources(state)[2], m.bulk@left, m.bulk@right)
    assert max(abs(left+m.k@a-p.u*speed)) < 1.e-11
    assert max(abs(m.rot@(right+m.k@b))) < 1.e-11
    assert max(abs((right+p.start)[p.mean])) < 1.e-11
    h = evolve(p, "steady", cycles=1, cells=64)
    assert max(abs(h["signal"]-p.report(state)["signal"])) < 1.e-11
    assert max(abs(h["share"]-1)) < 1.e-10


@pytest.mark.parametrize("saved", [True, False])
def test_lower_cost_perturbation(bath, saved):
    pair = Pair(*bath, order=6, saved=saved)
    a, b, vec = saddle(pair)
    state, *more = pair.initial("steady")
    assert a < -25 and b >= 0
    for t in (1.e-6, .1, .6):
        trial = state.copy()
        x, y, _, _ = pair.r.unpack(trial)
        x *= np.sqrt(1-t)
        y[:] = np.sqrt(t)*vec
        change = budget(pair, (trial, *more))-budget(pair, (state, *more))
        assert change == pytest.approx(t*(a+b*t), abs=2.e-12)


def test_transparent_control(pair):
    v = evolve(pair, "neutral", cycles=1, cells=96, eps=0.)
    assert max(abs(v["signal"])) < 1.e-11
    assert max(abs(v["loss"])) == 0
    assert max(checks(pair, v).values()) < 1.e-7


def test_neutral_exclusion(pair):
    v = evolve(pair, "neutral", cycles=1, cells=128)
    gap = budget(pair, pair.initial("neutral"))-budget(pair, pair.initial("steady"))
    assert 0 < gap < .008 < .017 < v["loss"][-1]
    assert max(v["charge"]) > .98
    assert max(v["share"]) < .09
    assert max(checks(pair, v).values()) < 1.e-7


def test_inherited_record():
    data = json.loads((driver.ROOT/driver.OUTPUT).read_bytes())
    assert not data["physical_prediction"] and not data["FULL_BHSM_COMPLETE"]
    assert data["inputs_sha256_lf"] == driver.INPUTS
    prior = driver.load(driver.ROOT, driver.RETURN)["results"]["closed"]
    source = data["results"]["origin"]["contributions"]["total"]
    assert abs(prior["signal"]-source["differential"]) < 1.e-12
    r = data["results"]["response"]["runs"]
    assert r["bare"]["final_period_signal"][0] < 0 < r["bare"]["final_period_signal"][1]
    assert r["push"]["sampled"]["signal"][0] > 0
    assert r["neutral"]["loss_after_one"] > 2*r["neutral"]["initial_excess"]
