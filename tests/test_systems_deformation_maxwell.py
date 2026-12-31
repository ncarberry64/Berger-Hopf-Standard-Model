"""Canonical Maxwell checks for the metric and field sources."""
import json
from pathlib import Path
from types import SimpleNamespace

import numpy as np
from scipy.linalg import expm

from bhsm.systems import coupled_response, deformation_fields as df, deformation_maxwell as em


def test_linear_field_and_longitudinal_constraint():
    root = Path(__file__).resolve().parents[1]/"artifacts"/"systems"
    def read(name):
        return json.loads((root/(name+".json")).read_bytes())
    response = coupled_response.Response(*coupled_response.fp.ec.build(read("electron"),read("circulation")),
                                         (6, 13, 29, 5, 26, 5))
    bg = df.background(response)
    z = -.79+.24j
    t = df.fundamental(bg, response, z)
    mat = em.linear(bg, t)
    ix = t.ix
    def check(a, b):
        np.testing.assert_allclose(a, b, atol=1.e-8, rtol=0.)
    check(mat, mat.T)
    check(mat[ix.A, ix.P], -z*np.eye(ix.A.stop-ix.A.start)/bg.lam)
    check(mat[ix.V, ix.L], -np.diag(np.sqrt(t.lap))/bg.lam)
    check(mat[ix.L, ix.L], np.eye(len(t.lap))/bg.lam)
    # Normalize by both curl eigenvalues before testing spatial orthogonality.
    omega = response.p.mode.omega
    normalized = bg.lam*mat[ix.A, ix.A]/np.outer(omega, omega)
    np.testing.assert_allclose(normalized, np.eye(len(omega)), atol=2.e-12, rtol=0.)
    for index in (ix.A.start, ix.P.stop-1, ix.q.start, ix.b.stop-1):
        check(mat[:, index], em.residual(bg, [df.select(t,index)], t))


def test_variation_of_moving_field_energy():
    rng = np.random.default_rng(711)
    n = 3
    bg = SimpleNamespace(y=np.array([.2,.4,.9]), w=np.array([.1,.3,.6]), lam=.23,
                         D=rng.normal(size=(n,3)), B=rng.normal(size=(n,3)))
    def wave(batch):
        x = SimpleNamespace(z=0.)
        for name in em._NAMES:
            shape = () if name == "h" else (3,3) if name == "q" else (3,)
            a = rng.normal(scale=.2, size=(n,)+shape)
            if name == "q":
                a = (a+a.transpose(0,2,1))/2
            setattr(x, name, a[:,None] if batch else a)
        return x
    signal, tests = wave(False), wave(True)
    def hamiltonian(x, y):
        f,q,b,d,mag,g,_ = [x*getattr(signal,k)+y*getattr(tests,k)[:,0] for k in em._NAMES]
        d, mag = d+bg.D, mag+bg.B
        metric = np.array([expm(mat) for mat in q])
        def quad(v):
            return np.einsum("nj,njk,nk->n",v,metric,v)
        shift = (b*np.cross(d,mag)).sum(axis=1)
        return bg.w@((1+f)*(quad(d)+quad(mag))/2-shift+(g*d).sum(axis=1))/bg.lam
    points = .17*np.cos((np.arange(10)+.5)*np.pi/10)
    transform = np.linalg.inv(np.vander(points, increasing=True))
    table = np.array([[hamiltonian(x,y) for x in points] for y in points])
    for order in (1,2,3):
        expected = transform[1]@table@transform[order]
        actual = em.residual(bg, [signal]*order, tests)[0]
        assert abs(expected-actual)<1.e-9
