"""Transverse momentum tested by independent matter, electromagnetic and geometric forms."""
from pathlib import Path
import json

import numpy as np
import pytest

from bhsm.systems import coupled_shift as cs, formation_phase as fp, selection_modes as sm


@pytest.fixture(scope="module")
def charged():
    path = Path(__file__).resolve().parents[1]/"artifacts"/"systems"
    def load(name):
        return json.loads((path/(name+".json")).read_bytes())
    a, state = fp.ec.build(load("electron"), load("circulation"))
    mode = sm.Spectrum(a, state, 1, 19, 45)
    return mode, state, 10


def symmetric_momentum(mode, state, count):
    """Evaluate the symmetric tensor directly with both mechanical derivatives."""
    a = mode.a
    x, z = np.sqrt(a.y), np.sqrt(1-a.y)
    c = state[-1]
    v, p, _, _ = a.fields(c)
    s = 1+a.lam/3*state[1][0]
    energy = c@a.matter(v, p, s)@c
    bg = sm.rows(a, c)
    u, d = a.spin(c)
    grad = a.du@u, a.dd@d
    grid = cs.harmonics(a.y, 1, count)
    result = []
    for i, (sector, vecs) in enumerate(mode.sectors):
        sign = 1 if i < 2 else -1
        side = (-1)**i
        r, t = (a.n, 0) if i < 2 else (0, a.n)
        U, D = bg if i < 2 else sm.vacancy(bg)
        du, dd = grad if i < 2 else tuple(-v for v in sm.vacancy(grad))
        dup = sm.radial(a.y, r+side, t, sector.size)[1]
        ddown = sm.radial(a.y, r+side+1, t+1, sector.m-sector.size)[1]
        for j, col in enumerate(vecs.T):
            V, W = sector.rows(col)
            mat = col.reshape(2, sector.m).T
            dv, dw = dup@mat[:sector.size], ddown@mat[sector.size:]
            c1 = sm.dot(U, V)-sm.dot(D, W)
            c2 = sm.dot(U, W)+sm.dot(D, V)
            sr = side*(sm.dot(D, V)-sm.dot(U, W))
            rho, jr, j1, j2 = sm.products(x, z, (U, D), (V, W))
            avg = sign*energy+.5*side*mode.D[mode.cuts[i]+j]-v
            dr = sm.dot(du, V)+sm.dot(dd, W)-sm.dot(U, dv)-sm.dot(D, dw)
            radial = side*(x*z*dr+avg*jr)+.5*sr
            first = ((r+side/2)*rho+sm.dot(D, W))/x-x*p*rho+.5*(x*c1-z*c2)+avg*j1
            second = (t*rho+sm.dot(D, W))/z-z*p[::-1]*rho+.5*(z*c1+x*c2)+avg*j2
            result.append(.5*sign*sum(g.T@(a.w*m)
                                      for g, m in zip(grid, (radial, first, second), strict=True)))
    return np.stack(result)

def canonical_field(mode, state, count):
    """Project delta(E dot Lie_beta A) and account explicitly for Gauss."""
    a, c, y, f = mode.a, state[-1], mode.a.y, state[0]
    x, z = np.sqrt(y), np.sqrt(1-y)
    br, b1, b2 = cs.harmonics(y, 1, count)
    _, p, _, dp = a.fields(c)
    axis = [y*p, (1-y)*p[::-1]]
    derivatives = [p+y*dp, -p[::-1]-(1-y)*dp[::-1]]
    # Remove the regular coordinate powers before polynomial differentiation.
    def derivative(values):
        b, db = sm.basis(y, 0, 0, count+1)
        return db@(b.T@(a.w[:, None]*values))

    d1 = derivative(b1)/x[:, None]-b1/(2*x[:, None]**3)
    d2 = derivative(b2/(x*z)[:, None])*x[:, None]+b2/(2*y*z)[:, None]
    beta = axis[0][:, None]*b1/x[:, None]+axis[1][:, None]*b2/z[:, None]
    radial = 2*(x*z)[:, None]*(axis[0][:, None]*d1+axis[1][:, None]*d2)
    first = 2*z[:, None]*br*derivatives[0][:, None]+beta/x[:, None]
    second = 2*x[:, None]*br*derivatives[1][:, None]
    # Lie derivative coefficients are (radial, -i first, -i second).
    ar, a1, a2 = cs.harmonics(y, 1, len(mode.L))
    g, dg = sm.radial(y, 1, 0, len(mode.L))
    disp = sum(v.T@(a.w[:, None]*b) for v, b in zip(
        (-ar, a1, a2), (radial, first, second), strict=True))/a.lam
    gauss = mode.R.T@((-dg.T@((2*x*z*a.w)[:, None]*radial)
                       -g.T@((a.w/x)[:, None]*first))/mode.L[:, None])
    charge = mode.R.T@g.T@(a.w[:, None]*beta)
    # Integrate the radial derivative of beta^y delta A_y onto E_0 via Gauss.
    potential = -ar.T@((a.w*f["charge"])[:, None]*br)
    weight = a.w*f["electric"]/a.lam
    potential += (-ar.T@((weight/x)[:, None]*b1)+
                  a1.T@((2*x*z*x*weight)[:, None]*d1)+a2.T@((2*x*z*z*weight)[:, None]*d2))
    return gauss+charge, potential, disp


def test_spin_and_orbital_momentum(charged):
    mode, state, count = charged
    np.testing.assert_allclose(cs.matter(mode, state, count),
                               symmetric_momentum(mode, state, count), atol=1.e-10, rtol=0.)


def test_field_via_lie_derivative(charged):
    mode, state, count = charged
    for physical, canonical in zip(cs.field(mode, state, count),
                                   canonical_field(mode, state, count), strict=True):
        np.testing.assert_allclose(physical, canonical, atol=1.e-10, rtol=0.)


def test_shift_reacts_through_signed_form(charged):
    mode, state, count = charged
    v = cs.vertex(mode, state, count)
    n, k, lam = len(mode.D), len(mode.omega), mode.a.lam
    assert v.shape == (n+2*k, 2*count)
    assert cs.vertex(mode, state, 0).shape == (n+2*k, 0)
    # Check the sign through the force seen by a shift and the reciprocal charged work.
    col = np.sin(np.arange(len(v)))
    shift = np.cos(np.arange(2*count))
    source = v@shift
    forced = np.r_[mode.sign*source[:n], lam*np.roll(source[n:], k)]
    dual = np.r_[mode.sign*col[:n], np.roll(col[n:], k)/lam]
    momentum = np.vstack(canonical_field(mode, state, count))
    momentum[:n] += symmetric_momentum(mode, state, count)
    assert abs(dual@forced+shift@(momentum.T@col)) < 1.e-9


@pytest.mark.parametrize("synthetic", [False, True])
def test_phase_launch_transverse_constraint(charged, synthetic):
    mode, state, count = charged
    a = mode.a
    gamma = a.lam/3
    if synthetic:
        # Kinematic check only. Magnify the scale variation without moving any stationary data.
        y = a.y
        u = .01*((2*y-1)**2-1/3)/gamma
        du = .04*(2*y-1)/gamma
        state = (state[0], (u, du, *state[1][2:]), *state[2:])
    scale = 1+gamma*state[1][0]
    h1, h2, mom, _ = cs.profiles(a, state, gamma)
    spin = fp.phase_data(mode, state, (h1, h2))
    # The transverse part is removed by geometric momentum, for every profile.
    speed = gamma/2*mom/scale[:, None]
    radial = cs.harmonics(a.y, mode.m, count)[0]
    ds = 2*np.sqrt(a.y*(1-a.y))*gamma*state[1][1]
    geometry = speed.T@((6/gamma*a.w*ds)[:, None]*radial)
    charged_source = spin.T@cs.vertex(mode, state, count)[:len(spin)]
    if synthetic:
        assert np.max(abs(geometry)) > .001
    else:
        assert np.max(abs(geometry)) < 1.e-10
    np.testing.assert_allclose(charged_source+geometry, 0, rtol=0, atol=1.e-11)
