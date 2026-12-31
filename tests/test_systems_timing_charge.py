"""Checks on the amplitude derivative and optical current timing calculation."""
import json
from pathlib import Path

import numpy as np
import pytest
from scipy.special import roots_legendre

from bhsm.systems import coupled_response as cp
from bhsm.systems import timing_charge as tc


@pytest.fixture(scope="module")
def restored():
    path = Path(__file__).resolve().parents[1]/"artifacts"/"systems"
    def read(key):
        return json.loads((path/(key+".json")).read_bytes())
    a, state = cp.fp.ec.build(read("electron"), read("circulation"))
    row = read("coupled_response")["results"]["scan"][-1]
    response = cp.Response(a, state, row["orders"])
    return response, row, *cp.restore_leading(response, row)


def test_curl_and_normalization_including_mixed_angles():
    y, w = roots_legendre(64)
    y, w = (y+1)/2, w/2
    for m, n in ((1, 0), (2, 0), (1, 1), (1, -1), (0, 0), (0, 2)):
        _, _, b, om = tc.vectors(y, m, n, 8)
        gram = np.einsum("i,aib,aic->bc", w, b.conj(), b)
        np.testing.assert_allclose(gram, np.eye(len(om)), atol=1.e-11, rtol=0.)
        if m == 1 and n == -1:
            assert om.min() <= -2 and np.sum(om == -2) == 1
        t = np.linspace(.02, .98, 37)
        def at(k):
            return tc.vectors(t+k*2.e-6, m, n, 8)[2]
        dr = (at(-2)-8*at(-1)+8*at(1)-at(2))/(24.e-6)
        x, z = np.sqrt(t[:, None]), np.sqrt(1-t[:, None])
        u, v, h = at(0)
        curl = np.stack((1j*(m*h/x-n*v/z),
                         1j*n*u/z-2*x*z*dr[2]+x*h/z,
                         2*x*z*dr[1]+z*v/x-1j*m*u/x))
        np.testing.assert_allclose(curl, at(0)*om, atol=3.e-8, rtol=0.)


def test_cubic_depletion_is_derivative_of_joint_energy(restored):
    response, _, _, column = restored
    d = response.d
    mode = response.p.mode
    x = column/column[np.argmax(abs(column[:d.n]))]
    force = tc.depletion(response, column)
    g = d.h[:d.n, :d.n]-np.diag(mode.sign*mode.D)
    vertex = d.h[:d.n, d.n:]
    first = mode.cuts[2]
    families = np.arange(d.n) >= first
    def energy(a, b):
        # The two vectors use their own exchanged bases.
        p = np.array([np.linalg.norm(a[:first])**2+np.linalg.norm(b[first:d.n])**2,
                      np.linalg.norm(a[first:d.n])**2+np.linalg.norm(b[:first])**2])
        total = 0.
        for j, v in enumerate([a, b]):
            u = v[:d.n]
            removed = p[(families.astype(int)+j)%2]*u
            total -= np.vdot(removed, g@u+vertex@v[d.n:]).real
        return total
    rng = np.random.default_rng(37)
    y = rng.normal(size=len(x))+1j*rng.normal(size=len(x))
    for w in (np.r_[y[:d.n], np.zeros(len(x)-d.n)], np.r_[np.zeros(d.n), y[d.n:]]):
        eps = 1.e-5
        def sample(k):
            return energy(x+k*eps*w, x.conj())
        derivative = (sample(-2)-8*sample(-1)+8*sample(1)-sample(2))/(12*eps)
        np.testing.assert_allclose(derivative, 2*np.vdot(w, force).real, atol=1.e-9, rtol=0.)
    assert abs(np.vdot(x, force).imag) < 1.e-12


def test_fixed_angular_action_and_mixed_photon(restored):
    r, row, z, v = restored
    a = r.p.mode.a
    result = tc.audit(r, row, z, v)
    assert max(result["checks"].values()) < 1.e-11
    assert 2.34e-5 < result["rate"][0] < 2.35e-5
    assert 5.9e-8 < result["rate"][1] < 6.1e-8
    assert 1.e-5 < result["mixed_current"] < 2.e-5
    assert result["full_nonlinear_response"] is False
    # Direct fixed-speed action, summing both angles in a different relative phase.
    packets = tc.packets(r, v, np.exp(.73j))
    rhs = tc.sources(a, packets)
    terms = []
    for key, source in rhs.items():
        m, n, order = key
        data = tc.project(a, key, source, row["orders"][2])
        coupling = tc.kernels(a, data, (m-n)*z.real).sum().real
        terms.append((-1. if order == 1 else 1.)*(1. if m or n else .5)*coupling)
    assert abs(sum(terms)-result["fixed_rate"]*result["signed_norm"]) < 1.e-14


def test_first_and_second_order_fourier_terms_are_exact(restored):
    r, _, _, v = restored
    a = r.p.mode.a
    groups = tc.packets(r, v)
    rhs = tc.sources(a, groups)
    t = .13
    x, b = np.sqrt(a.y), np.sqrt(1-a.y)
    for phi, psi in ((.4, 0.), (0., 1.1), (1., -.41)):
        direct = 0.
        for j, group in enumerate(groups):
            def current(state):
                c = np.asarray(tc.sm.products(x, b, state.conj(), state), complex)
                c[1] *= 1j
                return c
            state = sum(value*(np.sqrt(t)*np.exp(1j*(m*phi+n*psi)) if m or n else np.sqrt(1-t))
                        for (m, n), value in group.items())
            direct += (-1)**j*(current(state)-current(group[0, 0]))
        expanded = sum((2 if m or n else 1)*np.real(value*np.exp(1j*(m*phi+n*psi)))
                       *(np.sqrt(t*(1-t)) if order == 1 else t)
                       for (m, n, order), value in rhs.items())
        np.testing.assert_allclose(expanded, direct, atol=5.e-14, rtol=0.)


def test_second_fields_back_reaction_matches_source_derivative(restored):
    r, _, z, v = restored
    a, d, mode = r.p.mode.a, r.d, r.p.mode
    x = v/v[np.argmax(abs(v[:d.n]))]
    norm = np.linalg.norm(x[:d.n])
    groups = tc.packets(r, x, phase=1.)
    rhs = tc.sources(a, groups)
    fields = tc.induced(a, rhs, z, len(mode.L))
    projected = {key: tc.project(a, key, val, len(mode.L)) for key, val in rhs.items()}
    terms = tc.cubic(a, projected, z)
    terms.pop("occupation")
    force = tc.second(r, v, z)
    assert abs(np.vdot(x, force)/norm**4-sum(terms.values()).sum()) < 1.e-15
    assert np.linalg.norm(force[d.n:]) == 0.

    # Independent variation of the charge/current coupling at fixed induced field.
    rng = np.random.default_rng(26)
    variation = rng.normal(size=d.n)+1j*rng.normal(size=d.n)
    def energy(step):
        trial = [g.copy() for g in groups]
        for j, (sector, vecs) in enumerate(mode.sectors):
            side = (-1)**j
            coeff = variation[mode.cuts[j]:mode.cuts[j+1]]
            rows = sector.rows(vecs@(coeff if side == 1 else coeff.conj()))
            trial[j//2][side, 0] = groups[j//2][side, 0]+step*np.asarray(rows)
        # sources subtracts the background once. Scale that subtraction to
        # the actual probability in each column's four angular neighbors.
        for group in trial:
            probability = sum(np.sum(a.w[None, :, None]*abs(value)**2)
                              for key, value in group.items() if key != (0, 0))
            group[0, 0] = group[0, 0]*np.sqrt(probability)
        total = 0.
        for (m, n, order), value in tc.sources(a, trial).items():
            if order == 2:
                total += (2 if m or n else 1)*np.vdot(value, fields[m, n]*a.w).real
        return total
    h = 1.e-5
    slope = (energy(h)-energy(-h))/(2*h)
    assert abs(slope-2*np.vdot(variation, force[:d.n]).real/norm**3) < 1.e-11
