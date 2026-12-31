"""Independent checks on the charged, electromagnetic and spin-frame tensor couplings."""
import json
from pathlib import Path

import numpy as np
import pytest

from bhsm.systems import coupled_geometry as cg, coupled_vertex as cv
from bhsm.systems import formation_phase as fp, formation_shear as fs


@pytest.fixture(scope="module")
def sample():
    def load(name):
        path = Path(__file__).resolve().parents[1]/"artifacts"/"systems"/(name+".json")
        return json.loads(path.read_bytes())

    a, state = fp.ec.build(load("electron"), load("circulation"))
    release = fp.Release(a, state, (12, 19, 45, 44))
    return release.p.mode, state, release.initial()


def test_signed_launch_and_unweighted_normalization(sample):
    mode, state, (v, _, _, onset) = sample
    row = cv.vertex(mode, state)
    assert len(row) == len(mode.D)+2*len(mode.omega)
    source = -2*(row@v[:len(row)])/fs.NORM
    assert abs(source-onset["projected_source"]) < 1.e-11
    assert abs(source-0.073880206421) < 1.e-11


def test_move_derivative_to_other_column(sample):
    # In contrast with the implementation, differentiate the perturbed spin row.
    mode, state, _ = sample
    a = mode.a
    x, z, t, b = cv.frame(mode)
    p = a.fields(state[-1])[1]
    result = []
    for i, (weight, r, s, pair, _) in enumerate(cv.background(mode, state)):
        for j, side in enumerate((1, -1)):
            sec, vec = mode.sectors[2*i+j]
            grads = [cv.sm.radial(a.y, r+side+k, s+k, n)[1]
                     for k, n in enumerate((sec.size, sec.m-sec.size))]
            for col in vec.T:
                c = col.reshape(2, sec.m).T
                u, d = sec.rows(col)
                dr = (2*x*z)[:, None]
                deriv = (dr*(grads[0]@c[:sec.size]), dr*(grads[1]@c[sec.size:]))
                phi = tuple(((r+side+k)/x-x*p)[:, None]*v for k, v in enumerate([u, d]))
                psi = tuple(((s+k)/z-z*p[::-1])[:, None]*v for k, v in enumerate([u, d]))
                _, radial, first, _ = cv.sm.products(x, z, pair, psi)
                second = cv.sm.products(x, z, pair, phi)[3]
                diff = cv.sm.products(x, z, pair, deriv)[3]
                result.append(.5*weight*(a.w@(side*t*(radial-diff)-b*(first+second))))
    np.testing.assert_allclose(cv.matter(mode, state), result, atol=1.e-11, rtol=0)


def tensor(mode):
    y = mode.a.y
    h = np.zeros((len(y), 3, 3), complex)
    h[:, 0, 2] = h[:, 2, 0] = -.5j*(1-y)
    h[:, 1, 2] = h[:, 2, 1] = .5*np.sqrt(1-y)*(1-5*y)
    return h


def test_fields_by_direct_tensor_contraction(sample):
    mode, state, _ = sample
    w, y, lam = mode.a.w, mode.a.y, mode.a.lam
    k, s = len(mode.L), state[0]
    h = tensor(mode).conj()
    basis = cg.shifts(y, k)
    zero = np.zeros_like(basis.tor)
    wave = np.concatenate([np.array([zero, zero, basis.tor]),
                           np.array([1j*basis.pr, basis.ph, zero])], axis=2)
    curl = np.roll(wave, k, axis=2)*mode.omega
    def contraction(a, b):
        return np.einsum("i,ijk,ij,kil->l", w, h, a, b)

    electric, magnetic, current = np.zeros((3, len(y), 3))
    electric[:, 0] = s["electric"]
    magnetic[:, 1], magnetic[:, 2] = s["b1"], s["b2"]
    current[:, 1], current[:, 2] = np.sqrt(y)*s["current1"], np.sqrt(1-y)*s["current2"]
    f, df = cv.sm.radial(y, 1, 0, k)
    grad = np.array([(2*np.sqrt(y*(1-y)))[:, None]*df, 1j*f/np.sqrt(y[:, None]), zero])
    assert np.max(abs(contraction(electric, grad))) == 0.
    direct = (contraction(magnetic, curl)/lam, contraction(current, wave)/2,
              contraction(electric, 1j*wave)/lam)
    np.testing.assert_allclose(cv.maxwell(mode, state), direct, atol=2.e-13, rtol=0)


def complex_frame(h, coefficient):
    """Pointwise exp(coefficient*h) by spectral decomposition."""
    eig, vec = np.linalg.eigh(h)
    return (vec*np.exp(coefficient*eig)[:, None, :])@vec.swapaxes(1, 2)


def test_canonical_diagonal_and_lapse(sample):
    mode, state, _ = sample
    hz = tensor(mode)
    w, s = mode.a.w, state[0]
    em = np.array([s["electric"], s["b1"], s["b2"]]).T**2/mode.a.lam
    kinetic = np.array([s["pressure"], s["p11"], s["p22"]]).T+em-s["field"][:, None]
    lapse, scale, diag = cv.static(mode, state, 3)
    assert np.linalg.norm(scale) == 0.
    assert abs(lapse[0]+w@(np.sqrt(2*mode.a.y)*s["p12"]*hz[:, 1, 2])) < 1.e-12
    # Average the real and imaginary phases. Subtract the identity before summing.
    def value(step):
        total = 0.
        for h in (2*hz.real, 2*hz.imag):
            triad = complex_frame(h, -step/2)
            metric = complex_frame(h, step)
            dg = np.diagonal(metric, axis1=1, axis2=2)-1
            db = np.diagonal(triad, axis1=1, axis2=2)-1
            total += w@np.sum(db*kinetic+dg*em/2, axis=1)
        return total/(2*step**2)
    assert abs((4*value(.002)-value(.004))/3-diag) < 1.e-8


def test_spin_frame_by_finite_rotation(sample):
    mode, state, _ = sample
    h = tensor(mode)
    w, y = mode.a.w, mode.a.y
    j1, j2 = cv.spin(mode, state)
    def connection(matrix):
        return w@(j1*(matrix[:, 2, 0]-matrix[:, 0, 2])
                  +j2*(matrix[:, 0, 1]-matrix[:, 1, 0]))/4

    eps = .0003
    def motion(initial, rate):
        triad = complex_frame(initial, .5)
        dframe = (complex_frame(initial+eps*rate, -.5)
                  -complex_frame(initial-eps*rate, -.5))/(2*eps)
        return connection(triad@dframe)
    measured = (motion(2*eps*h.real, -2*h.imag)-motion(-2*eps*h.real, -2*h.imag))/(2*eps)
    assert abs(measured-cv.gyroscopic(mode, state)) < 1.e-8

    # Only the symmetric part of ∇β contributes after differentiating the frame.
    n = 4
    g = cg.shifts(y, n)
    strain = np.zeros((2*n, len(y), 3, 3), complex)
    strain[:n, :, 0, 2] = strain[:n, :, 2, 0] = g.rs.T
    strain[:n, :, 1, 2] = strain[:n, :, 2, 1] = 1j*g.ps.T
    strain[n:, :, 0, 0] = 1j*g.rr.T
    strain[n:, :, 1, 1] = 1j*g.pp.T
    strain[n:, :, 2, 2] = 1j*g.ss.T
    strain[n:, :, 0, 1] = strain[n:, :, 1, 0] = g.rp.T

    result = 0.
    for phase in (1., 1j):
        trial = 2*(h*phase).real
        direct, inverse = complex_frame(trial, eps/2), complex_frame(trial, -eps/2)
        grad = (phase*strain).real
        result += np.array([connection(direct@v@inverse-inverse@v@direct) for v in grad])/(8*eps)
    np.testing.assert_allclose(cv.shift(mode, state, n), result, atol=1.e-7, rtol=0)
    assert cv.shift(mode, state, 0).shape == (0,)
