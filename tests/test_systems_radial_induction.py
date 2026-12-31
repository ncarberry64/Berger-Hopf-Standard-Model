"""Checks of reciprocal charge, canonical constraints and the passing parent."""
import json

import numpy as np
import pytest

from scripts import bhsm_radial_induction as driver
from bhsm.systems import radial_induction as ri
from bhsm.systems import radial_transfer as rt


@pytest.fixture(scope="module")
def model():
    return ri.Induction(driver.load(driver.ROOT, "artifacts/systems/electron.json"))


@pytest.fixture(scope="module")
def budget():
    return driver.load(driver.ROOT, "artifacts/systems/loop_charge.json")["results"][
        "releases"]["trials"]["equal_energy"]["energy"]


def noisy(model, budget):
    rng = np.random.default_rng(41)
    x = model.initial(budget, 1)
    delta = rng.normal(size=len(x))
    delta[2*model.r.size:-4] *= .001
    return x+.002*delta


@pytest.mark.parametrize("attribute", ["bare", "load"])
def test_hamiltonian_gradient_and_hessian(model, budget, attribute):
    energy = getattr(model, attribute)
    x = noisy(model, budget)[:-4]
    rng = np.random.default_rng(32)
    l, r = rng.normal(size=(2, len(x)))
    l[2*model.r.size:] *= .0001
    r[2*model.r.size:] *= .0001
    eps = .00001
    _, flow, hess = energy.jet(x)
    vp, fp, _ = energy.jet(x+eps*l)
    vm, fm, _ = energy.jet(x-eps*l)
    assert abs((vp-vm)/(2*eps)-model.bracket(flow, l)) < 1.e-6
    assert abs(model.bracket((fp-fm)/(2*eps), r)-hess(l, r)) < 1.e-5
    assert abs(hess(l, r)-hess(r, l)) < 1.e-9


def test_original_radial_operator_when_parent_terms_removed(model, budget):
    x = noisy(model, budget)[:-4]
    np.testing.assert_allclose(model.bare.jet(x)[1], model.r.rate(0., x), atol=2.e-12)


def test_load_direct_grid_integral(model, budget):
    x = noisy(model, budget)[:-4]
    c, s, p, w = model.r.unpack(x)
    a = model.r.a
    def rows(z):
        up, down = a.spin(z)
        return np.column_stack((a.u@up, a.d@down))
    z = c+1j*s
    # Multiply the potential on the grid before projecting the product with q.
    # Projecting A*psi back onto the matter cutoff first discards high rows.
    kinetic = 2*(rows(z).conj()*rows(a.free@z)).real.sum(axis=1)
    u, d = np.hsplit(rows(z), 2)
    diag = (abs(u)**2-abs(d)**2)@[1., -1.]
    tilt = 2*(u.conj()*d).real@[1., -1.]
    field = a.p@p
    kinetic -= 2*((a.y*field+(1-a.y)*field[::-1])*diag
                  +np.sqrt(a.y*(1-a.y))*(field[::-1]-field)*tilt)
    voltage = model.r.sources(c, s)[0]
    radial = -2*np.sqrt(a.y*(1-a.y))*(a.dv[:, model.r.scalar]@voltage)
    transverse = a.y*(a.p@w)**2
    magnetic = 4*(1-a.y)*((a.p+a.y[:, None]*a.dp)@p)**2
    energy = kinetic+(.5*radial**2+transverse+magnetic)/a.lam
    assert abs((a.w*a.v[:, 2])@energy-model.load.jet(x)[0]) < 1.e-9


def test_differentiated_constraints_and_reciprocal_work(model, budget):
    z = noisy(model, budget)
    state = model.evaluate(z)
    dx = state["dz"]
    step = 1.e-6
    left, right = model.evaluate(z-step*dx), model.evaluate(z+step*dx)
    def rate(key):
        return (right[key]-left[key])/(2*step)
    assert abs(rate("total")) < 2.e-6
    assert abs(rate("u")-state["du"]) < 1.e-9
    m = model.mass(z[:-4])[0]-model.m0
    assert abs(model.b*rate("du")+model.K*state["u"]+model.D*state["h"]-m) < 1.e-6
    assert abs(rate("rays")-state["ray_power"]) < 1.e-8
    assert abs(2*state["amplitude"]*rate("amplitude")-state["direct"]-state["internal"]) < 1.e-7


def test_ray_projection_from_complete_orbits(model):
    x, w = np.polynomial.legendre.leggauss(42)
    p, q = np.meshgrid(x, x)
    a, b = (p+q)/2, (p-q)/2
    f, fa, fb = ri.intensity(model.flux, 1.5/model.gamma, a, b)
    h = np.sqrt((1-p**2)*(1-q**2))
    angle = np.arange(32)*np.pi/16
    y = (1+(p*q)[..., None]+h[..., None]*np.cos(2*angle))/2
    pulse = np.sqrt(5)*(6*y*y-6*y+1)
    coeff = np.fft.rfft(pulse, axis=-1)/len(angle)
    assert np.max(abs(coeff[..., 5:])) < 1.e-12
    for k, factor in zip((2, 4), model.f):
        predicted = 2*k*k*w@(abs(coeff[..., k])**2*(4*f+a*fa+b*fb)/4)@w
        assert abs(predicted-factor) < 1.e-7


def test_fitted_ray_positivity_and_even_mode_bound(model):
    # D=4I+L.dI changes sign locally. Its radial projections remain positive.
    bounds = rt.angular_bounds(model)
    assert bounds["gram_weight_lower"] > 2600
    n = 256
    x = np.cos(np.pi*np.arange(n+1)/n)
    p, q = np.meshgrid(x, x)
    a, b = (p+q)/2, (p-q)/2
    f, left, right = ri.intensity(model.flux, 1.5/model.gamma, a, b)
    d = 4*f+a*left+b*right
    assert np.min(d) < 0 < np.max(d)
    flux = model.flux
    assert max(2*flux.even.degree(), 1+2*flux.odd.degree(), 2+2*flux.cross.degree()) <= 34
    v = (1-p**2)*(1-q**2)
    w = (45/4*(p*q)**2*v*4/model.f[0]+45/64*v**2*16/model.f[1])*d**2
    def loss(degree):
        return (degree*np.pi/(2*n))**2
    upper = np.max(f)/(1-loss(34))
    assert np.min(f)-upper*loss(34) > 480
    assert np.max(w)/(1-loss(76)) < 16000
    # Cauchy on both quadratures, conditional on the sampled energy cap.
    assert np.sqrt(8*.3*16000) < 200


@pytest.mark.parametrize("direction", ["least", 1, -1])
def test_matched_total_and_different_required_ray_energy(model, budget, direction):
    z = model.initial(budget, direction)
    start = model.evaluate(z)
    assert abs(start["total"]-model.energy) < 1.e-10
    if direction == "least":
        assert .00608 < start["rays"] < .00609
        assert np.ptp(z[-4:-2]*model.k2/model.f) < 1.e-13
    else:
        assert .01404 < start["rays"] < .01405
        assert sum(z[-2:]) == 0 and np.sign(z[-2]) == direction


def test_no_unseen_negative_budget_at_exact_target(model, budget):
    rng = np.random.default_rng(71)
    assert model.evaluate(model.initial(budget))["total"] < model.energy-.014
    assert model.evaluate(model.initial(13.))["total"] < model.energy-.013
    for _ in range(16):
        z = np.r_[model.target, 12*rng.normal(size=4)]
        data = model.evaluate(z)
        assert data["total"] >= model.energy+min(1-model.alpha, 1-model.beta)*data["rays"]-1.e-12


def test_time_reversal_is_a_diagnostic_not_a_backward_solution(model, budget):
    z = noisy(model, budget)
    parity = np.ones_like(z)
    n = model.r.size
    parity[n:2*n] = -1
    parity[-4-model.r.a.field_order:-4] = -1
    parity[-2:] = -1
    x, y = model.evaluate(z), model.evaluate(parity*z)
    assert abs(x["total"]-y["total"]) < 1.e-12
    assert abs(x["direct"]+y["direct"]) < 1.e-12
    np.testing.assert_allclose(x["dz"], -parity*y["dz"], atol=1.e-10)


def test_spectrum_and_initial_split(model, budget):
    q = rt.preparation(model, budget)
    assert .15 < q["negative_temporal_weight"] < .151
    w = rt.response_frequencies(model)
    assert 7 < w["beat_period_in_cycles"][0] < 8
    assert 1.85 < w["live_low"][1] < 1.87


def test_input_guard_and_no_promotion(tmp_path):
    key = next(iter(driver.INPUTS))
    f = tmp_path/key
    f.parent.mkdir(parents=True)
    f.write_bytes(b"{}")
    with pytest.raises(ValueError):
        driver.audit(tmp_path)
    report = json.loads((driver.ROOT/driver.OUTPUT).read_bytes())
    assert not any(report[k] for k in ("physical_prediction", "formal_promotion", "FULL_BHSM_COMPLETE"))
    assert report["results"]["saved_angular_growth"] > 0
    for t in report["results"]["trials"].values():
        assert max(t["ray_energy_range"]) < .3
        assert max(t["weight_range"]) < .09
        assert abs(t["cycle_weights"][-1]-t["cycle_weights"][0]-
                   t["weight_gain_parent"]-t["weight_gain_internal"]) < 1.e-7
