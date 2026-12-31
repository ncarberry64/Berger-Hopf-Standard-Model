"""Independent path, response, sign and conservation tests of the odd transfer."""
import json
from pathlib import Path

import numpy as np
import pytest
from scipy.linalg import expm
from scipy.special import eval_jacobi

from bhsm.systems import transfer_rays as tr
from bhsm.systems.selection_rays import sky

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture(scope="module")
def inputs():
    def saved(name):
        return json.loads((ROOT/"artifacts/systems"/(name+".json")).read_bytes())
    return saved("electron"), saved("seed_routes")["results"]["distributed"]["stiffness"]/2


@pytest.fixture(scope="module")
def model(inputs):
    flux, gamma = tr.stationary(inputs[0])
    gram = tr.block(flux, gamma, 40)
    c, h, read = tr.system(gram, gamma)
    return flux, gamma, c, h, read


def test_transfer_summary(inputs):
    data = tr.audit(*inputs)
    assert data["release"]["mean_shift"] == 0
    assert data["release"]["curvature"] > 7.e-5
    assert 6.e-12 < data["release"]["mean_pressure"] < 7.e-12
    assert not data["prepared_bias"]["bias_generated"]
    assert not data["physical_prediction"] and not data["attraction_derived"]


def test_bias_moments():
    (vr, v1, v2), wt = sky(14)
    rigid = np.zeros(2)
    nodes, weights = np.polynomial.legendre.leggauss(12)
    for y, w in zip((nodes+1)/2, weights/2):
        a, b = np.sqrt(y)*v1, np.sqrt(1-y)*v2
        change = tr.bias(a, b)
        for f in [1., vr, vr*vr, v1*vr, v2*vr, v1*v2, v1*v1, v2*v2]:
            assert abs(wt@(change*f)) < 2.e-14
        u = np.sqrt(2*y)*(3*y-2)
        v = np.sqrt(2*(1-y))*(1-3*y)
        np.testing.assert_allclose([wt@(v1*change), wt@(v2*change)], [u, v], atol=1.e-13)
        rigid += w*np.array([wt@(a*change), wt@(b*change)])
    np.testing.assert_allclose(rigid, 0, atol=1.e-13)


def test_symbols_from_path_fourier():
    p, m = np.array([.15, -.5, -.2]), np.array([.3, -.7, .2])
    a, b = (p+m)/2, (p-m)/2
    theta = np.arange(32)*np.pi/32
    y = (1+p*m+np.outer(np.cos(2*theta), np.sqrt((1-p**2)*(1-m**2))))/2
    f = eval_jacobi(1, 1, 1, 2*y-1)
    shift = np.sqrt(2)*((3*y-2)*a+(1-3*y)*b)
    diag = -((1-3*(a*a+b*b))*f+8*((1-y)*a*a-y*b*b))/np.sqrt(20/3)
    shear = -2*a*b*f/np.sqrt(4/15)
    observed = np.stack([np.fft.rfft(f, axis=0)[1]/len(y) for f in [shift, diag, shear]], axis=1)
    np.testing.assert_allclose(observed, tr.symbols(p, m), atol=1.e-14)


def test_cross_terms_need_oriented_population(model):
    flux, gamma, c, _, _ = model
    x, w = np.polynomial.legendre.leggauss(34)
    p, m = np.meshgrid(x, x)
    _, reflected = tr.population(flux, gamma, p, -m)
    v = tr.symbols(p, m).reshape(-1, 3)
    reversed_gram = 2*(v.T*(reflected*np.outer(w, w)).ravel())@v
    flip = np.diag([-1., 1., 1.])
    np.testing.assert_allclose(reversed_gram, flip@(c@c.T)@flip, atol=1.e-9)


def test_two_evolutions_and_stored_energy(model):
    _, gamma, c, h, read = model
    a = gamma/6
    generator = np.block([[np.zeros_like(h), np.eye(5)], [-h, np.zeros_like(h)]])
    nu, amp = tr.amplitudes(h, read)
    initial = np.zeros(5)
    initial[3] = 1/np.sqrt(24.8)
    chi = read@np.linalg.solve(h, read)
    for bias in [-1, 0, 1]:
        start = initial if not bias else np.zeros(5)
        eq = -bias*np.linalg.solve(h, read)
        for t in [.0, .7, 1.11, 6.5, 43.]:
            state = expm(t*generator)@np.r_[start-eq, np.zeros(5)]
            q, velocity = eq+state[:5], state[5:]
            r, d = q[:3], q[3:]
            shift = a*(bias+c[0]@r)
            e = (velocity@velocity+4*r@r+24.8*d@d+shift*shift/a)/2+np.sqrt(gamma)*d@c[1:]@r
            assert e == pytest.approx(a/2 if bias else .5, abs=1.e-12)
            if bias:
                assert bias*shift >= a-2*chi
            else:
                assert shift == pytest.approx(amp@np.cos(nu*t), abs=1.e-15)


def test_all_phase_window(model):
    _, _, _, h, read = model
    nu, amp = tr.amplitudes(h, read)
    t, wt = np.polynomial.legendre.leggauss(36)
    floor = tr.window_lower(nu, amp, np.pi)
    assert floor > 2.5e-6
    phases = np.random.default_rng(541).uniform(0, 2*np.pi, (200, 1, 5))
    samples = np.cos(np.outer(t*np.pi/2, nu)+phases)@amp
    assert np.min((samples**2)@(wt/2)) >= floor**2
    assert tr.window_lower(nu, amp, 0) == 0


def test_sign_bound_is_sharp_on_energy_ellipsoid(model):
    _, gamma, _, h, read = model
    a, v = gamma/6, np.linalg.solve(h, read)
    chi = read@v
    critical = (a-chi)**2/(2*chi)
    delta = -(a-chi)*v/chi
    assert delta@h@delta/2 == pytest.approx(critical)
    assert a+read@(-v+delta) == pytest.approx(0., abs=1.e-16)
    assert a+read@(-v+1.01*delta) < 0
