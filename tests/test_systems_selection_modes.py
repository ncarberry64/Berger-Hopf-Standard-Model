"""Independent angular spinor, current, Maxwell and spectral checks."""
import json
from math import comb
from pathlib import Path

import numpy as np
import pytest

from bhsm.systems import circulation_moving as cm, circulation_streams as cs, selection_modes as sm


@pytest.fixture(scope="module")
def setup():
    path = Path(__file__).resolve().parents[1]/"artifacts/systems/electron.json"
    a = cm.Linked(json.loads(path.read_bytes()), 5)
    data = cs.response(a, a.lam/3)
    return a, data, sm.Spectrum(a, data, 4)


def component(z, r, s, k):
    i, j, y = abs(r), abs(s), abs(z[0])**2
    norm = np.sqrt((2*k+i+j+1)*comb(k+i+j, j)/comb(k+j, j))
    factor = (z[0] if r >= 0 else z[0].conjugate())**i*(z[1] if s >= 0 else z[1].conjugate())**j
    return factor*norm*sum(comb(k+j, l)*comb(k+i, k-l)*y**l*(y-1)**(k-l) for l in range(k+1))


@pytest.mark.parametrize("r,s", [(9, 0), (-4, 5), (-2, -3)])
def test_angular_phases_and_free_dirac_rows(setup, r, s):
    a = setup[0]
    zero = np.zeros_like(a.y)
    h = sm.Sector(a, r, s, 5, zero, zero, zero+1)
    phase = np.exp(1j*np.array([.582, -.47]))
    index = 52
    z = phase*np.sqrt([a.y[index], 1-a.y[index]])
    def spinors(q):
        u = [component(q, r, s, k) for k in range(h.size)]
        d = [1j*component(q, r+1, s+1, k) for k in range(h.m-h.size)]
        return np.array([u+[0.]*len(d), [0.]*len(u)+d])
    rows = spinors(z)
    np.testing.assert_allclose(rows[0, :h.size], h.u[index]*phase[0]**r*phase[1]**s, atol=1.e-12)
    k1 = np.conj(z[::-1])*[-1., 1.]
    def diff(k):
        def g(t):
            return spinors(np.cos(t)*z+np.sin(t)*k)
        step = .0002
        return (g(-2*step)-8*g(-step)+8*g(step)-g(2*step))/(12*step)
    one, two, three = [diff(k) for k in [k1, 1j*k1, 1j*z]]
    action = 1.5*rows-1j*np.array([one[1]-1j*two[1]+three[0], one[0]+1j*two[0]-three[1]])
    np.testing.assert_allclose(action, rows@h.operator[:h.m, :h.m], atol=5.e-9, rtol=0)
    np.testing.assert_allclose(h.operator[:h.m, h.m:], a.mu*np.eye(h.m), atol=1.e-13)


def test_plane_exchange_changes_energy_sign(setup):
    a, data, _ = setup
    v, p, _, _ = a.fields(data[-1])
    scale = 1+a.lam/3*data[1][0]
    h, swapped = [sm.Sector(a, r, s, 6, v, p, scale) for r, s in [(-4, 5), (5, -4)]]
    sign = np.r_[(-1.)**np.arange(h.size), -(-1.)**np.arange(h.m-h.size)]
    transform = np.kron([[0., -1.], [1., 0.]], np.diag(sign))
    np.testing.assert_allclose(swapped.operator@transform, -transform@h.operator, atol=1.e-11)
    state = np.linspace(.1, 1., 2*h.m)
    np.testing.assert_allclose(swapped.rows(transform@state), sm.vacancy(h.rows(state)), atol=1.e-11)


def test_transverse_rows_and_second_curl(setup):
    a, _, mode = setup
    m, n = mode.m, 6
    y, w = a.y, a.w
    x, z = np.sqrt(y), np.sqrt(1-y)
    f, _ = sm.toroidal(y, m, n)
    project, _, freq = sm.projection(a, m, n)
    for k in range(n):
        # For m=4 the one-form and its differentiated coefficients are polynomials.
        g = np.polynomial.Legendre.fit(y, (1-y)*f[:, k], k+3, domain=[0., 1.])
        omega = freq[k]
        tor = g(y)/z
        jr, j1 = m*tor/(x*omega), -2*x*g.deriv()(y)/omega
        curl2 = -4*z*(g.deriv()(y)+y*g.deriv(2)(y))/omega+m*jr/x
        np.testing.assert_allclose(curl2, omega*tor, atol=2.e-9, rtol=0)
        zero = np.zeros_like(y)
        for i, wave in enumerate([(zero, zero, zero, tor), (zero, jr, j1, zero)]):
            np.testing.assert_allclose(project(wave)[1], np.eye(2*n)[k+i*n], atol=3.e-12)
        assert abs(w@(jr**2+j1**2)-1) < 1.e-11


def test_four_signed_transitions_and_continuity(setup):
    a, data, mode = setup
    x, z = np.sqrt(a.y), np.sqrt(1-a.y)
    child = sm.rows(a, data[-1])
    test, grad = sm.radial(a.y, mode.m, 0, 5)
    project, _, _ = sm.projection(a, mode.m, len(mode.L))
    for b, (sector, vec) in enumerate(mode.sectors):
        lo, hi = mode.cuts[b:b+2]
        weight = 1 if b < 2 else -1
        background = child if b < 2 else sm.vacancy(child)
        j = lo+np.argmin(abs(mode.D[lo:hi]-4.))
        trial = sector.rows(vec[:, j-lo])
        left, right = (background, trial) if b % 2 == 0 else (trial, background)
        a0 = np.stack((left[0], 1j*left[1]), axis=-1)
        a1 = np.stack((right[0], 1j*right[1]), axis=-1)
        def bilinear(matrix, mass):
            return weight*np.einsum("tij,i,jk,tik->t", a0.conj(), mass, matrix, a1)
        rho = bilinear(np.eye(2), [1., 1.]).real
        jr = bilinear([[0., -1.], [-1., 0.]], [1., -1.]).imag
        hopf = bilinear(np.diag([1., -1.]), [1., -1.]).real
        cross = bilinear([[0., -1j], [1j, 0.]], [1., -1.]).real
        j1, j2 = x*hopf-z*cross, z*hopf+x*cross
        r, current = project((rho, jr, j1, j2))
        np.testing.assert_allclose(r, mode.R[:, j], atol=1.e-12)
        np.testing.assert_allclose(current, mode.B[:, j], atol=1.e-12)
        div = test.T@(a.w*mode.m*j1/x)-grad.T@(a.w*2*x*z*jr)
        np.testing.assert_allclose(div, mode.D[j]*r[:5], atol=1.e-9, rtol=0)
        assert mode.sign[j] == weight*(-1)**b


def test_canonical_symmetry_and_dynamic_feedback(setup):
    a, _, mode = setup
    matrix = mode.matrix()
    n, k = len(mode.D), len(mode.omega)
    form = np.zeros_like(matrix)
    form[:n, :n] = np.diag(mode.sign)
    form[n:n+k, n+k:] = form[n+k:, n:n+k] = np.eye(k)/a.lam
    np.testing.assert_allclose(form@matrix, matrix.T@form, atol=1.e-11)
    vals, vectors = np.linalg.eig(matrix)
    j = np.argmax(np.where(abs(vals-4) < .003, vals.imag, -1.))
    freq, state = vals[j], vectors[:, j]
    assert .000173 < freq.imag < .000174
    assert min(abs(vals-freq.conjugate())) < 1.e-10
    assert abs(np.vdot(state, form@state)) < 1.e-8
    matter, wave, velocity = state[:n], state[n:n+k], state[n+k:]
    np.testing.assert_allclose((mode.omega**2-freq**2)*wave, a.lam*mode.B@matter, atol=1.e-10)
    np.testing.assert_allclose(velocity, freq*wave, atol=1.e-10)
    np.testing.assert_allclose(sm.reduction(mode, freq)@matter, freq*matter, atol=1.e-10)
