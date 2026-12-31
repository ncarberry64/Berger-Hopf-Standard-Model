"""Direct checks of spinor frame forces, including exchanged physical columns."""
import json
from math import factorial
from pathlib import Path
from types import SimpleNamespace as NS

import numpy as np
import pytest
from scipy.linalg import expm, expm_frechet

from bhsm.systems import coupled_exchange, coupled_response as cp
from bhsm.systems import deformation_basis as db, deformation_fields as df
from bhsm.systems import deformation_spin as spin, selection_modes as sm


@pytest.fixture(scope="module")
def saved():
    path = Path(__file__).resolve().parents[1]/"artifacts"/"systems"
    def read(key):
        return json.loads((path/(key+".json")).read_bytes())
    a, state = cp.fp.ec.build(read("electron"), read("circulation"))
    row = read("coupled_response")["results"]["scan"][-1]
    response = cp.Response(a, state, row["orders"])
    z, v = cp.restore_leading(response, row)
    unit = v/v[np.argmax(abs(v[:response.d.n]))]
    bg = df.background(response)
    first = df.first_fields(bg, response, df.fundamental(bg, response, z), unit)
    return bg, response, z, unit, first


def test_free_and_stationary_operator(saved):
    bg, _, _, _, _ = saved
    rng = np.random.default_rng(237)
    for r, s in ((4, 0), (0, 5), (-1, 3), (1, -2)):
        p = bg.a.fields(bg.state[-1])[1]
        sector = sm.Sector(bg.a, r, s, 7, bg.V, p, bg.S)
        c = rng.normal(size=2*sector.m)+1j*rng.normal(size=2*sector.m)
        left = spin.rows(bg.y, r, s, 7, np.eye(2*sector.m))
        right = spin.rows(bg.y, r, s, 7, c)
        values = bg.w@spin.contract(spin.op(bg, []), spin.bilinear(left, right))
        np.testing.assert_allclose(values, sector.operator@c, atol=1.e-11, rtol=0.)


def test_both_axes_return_all_saved_charged_rows(saved):
    bg, response, z, unit, first = saved
    a, mode = bg.a, response.p.mode
    transform = coupled_exchange.transformation(NS(m=a.m, size=a.order+1))
    base = [spin.rows(a.y, a.n, 0, a.order+1, bg.state[-1]),
            spin.rows(a.y, 0, a.n, a.order+1, transform@bg.state[-1])]
    for axis in (0, 1):
        key = (1-axis, axis)
        op = spin.op(bg, [first[key]])
        out = []
        for t, (sector, vectors) in enumerate(mode.sectors):
            owner = t//2 if not axis else 1-t//2
            source = base[owner]
            side = (-1)**t
            r, s = df.add(source.key, (side*key[0], side*key[1]))
            if axis:
                vectors = (-1)**(t//2)*coupled_exchange.transformation(sector)@vectors
            target = spin.rows(a.y, r, s, sector.size, vectors)
            density = spin.bilinear(target, source) if side == 1 else spin.bilinear(source, target)
            out.append((-1)**owner*(a.w@spin.contract(op, density)))
        expected = mode.sign*(z-mode.D)*unit[:len(mode.D)]
        np.testing.assert_allclose(np.concatenate(out), expected.conj() if axis else expected,
                                   atol=1.e-11, rtol=0.)


def test_local_hessian_matches_action_in_each_sector(saved):
    bg, _, z, _, _ = saved
    rng = np.random.default_rng(54)
    for key in df.EVEN+((1, 0),):
        tests = df.even_fields(bg, db.basis(key, 4), z)
        mat = spin.static(bg, tests)
        trial = df.select(tests, slice(None), reverse=True, test=True)
        c = rng.normal(size=tests.ix.size)+1j*rng.normal(size=tests.ix.size)
        op = spin.op(bg, [trial, df.synthesize(tests, c)])
        direct = bg.w@spin.contract(op, spin.stationary(bg))
        np.testing.assert_allclose(mat@c, direct, atol=1.e-11, rtol=0.)


def finite_frame(bg, wave, t):
    """Unexpanded exponential, testing normal and spatial spin connections."""
    y = bg.y[0]
    x, b = np.sqrt(y), np.sqrt(1-y)
    q, beta = wave.q[0], wave.b[0]
    rot = np.zeros((2, 3, 3))
    rot[0, 1, 0], rot[1, 2, 0] = b/x, -x/b
    rot -= rot.swapaxes(1, 2).copy()
    f = 1j*np.array(wave.key)/[x, b]
    dq = np.concatenate((wave.qr, f[:, None, None]*q+rot@q-q@rot))
    dbeta = np.concatenate((wave.br, f[:, None]*beta+rot@beta)).T
    c = expm(.5*t*q)
    inverse = np.linalg.inv(c)
    def change(direction):
        return expm_frechet(-.5*t*q, -.5*t*direction, compute_expm=False)
    spatial = np.array([change(row) for row in dq])
    normal = change(-1j*wave.z*q)-t*np.einsum("i,ijk->jk", beta, spatial)
    omega = c@(normal+t*dbeta@inverse)
    eps = np.zeros((3, 3, 3))
    eps[0, 1, 2] = eps[1, 2, 0] = eps[2, 0, 1] = 1.
    eps -= eps.swapaxes(1, 2).copy()
    axial = np.einsum("abc,ai,bk,ick", eps, inverse, c, spatial)
    triad = (1+t*wave.h[0])*inverse
    potential = bg.A[0]+t*wave.A[0]
    return dict(rho=bg.V[0]+t*(wave.V[0]+beta@potential),
                mass=bg.mu*(1+t*wave.h[0])*(bg.S[0]+t*wave.u[0]),
                stress=triad, orbit=-t*beta, current=-triad@potential,
                chi=.5*np.trace(triad)+.25*(1+t*wave.h[0])*axial,
                spin=-.5*t*beta+.25*np.einsum("abc,bc->a", eps, omega))


def test_exponential_frame_through_fourth_order():
    rng = np.random.default_rng(242)
    def val(*shape):
        return rng.normal(size=(1, *shape))
    def strain():
        x = val(3, 3)
        return .5*(x+x.transpose(0, 2, 1))-np.trace(x[0])*np.eye(3)/3
    bg = NS(y=np.array([.62]), V=val(), A=val(3), S=val(), mu=.04)
    wave = NS(key=(1, -1), z=.35+.002j, q=strain(), qr=strain(), h=val(),
              b=val(3), br=val(3), u=val(), A=val(3), V=val())
    samples = .21*np.exp(2j*np.pi*np.arange(20)/20)
    values = [finite_frame(bg, wave, t) for t in samples]
    for n in range(5):
        for name, analytic in spin.op(bg, [wave]*n).items():
            terms = [v[name]/t**n for v, t in zip(values, samples, strict=True)]
            direct = factorial(n)*np.mean(terms, axis=0)
            np.testing.assert_allclose(analytic[0], direct, atol=1.e-10, rtol=0.)
