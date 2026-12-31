"""Second-order path loads against independent matrix and angular checks."""
import json
from pathlib import Path
from types import SimpleNamespace

import numpy as np
from scipy.linalg import expm_frechet

from bhsm.systems import coupled_response as cp, timing_kinetic as kin, timing_pressure as tp


def test_pressure_by_finite_exponential_derivative():
    v = np.array([.6, 0., .8])
    grid = SimpleNamespace(i0=np.array(1.35))
    i, j = kin.A, kin.neg(kin.A)
    q = np.array([[.1, -.21j, .13], [-.21j, .09j, .07], [.13, .07, -.1-.09j]])
    h = np.array(.04+.11j)
    b = np.array(.12-.15j)
    b2 = -.07
    fields = v, kin.conjugates({i: h}), kin.conjugates({i: q}), {}
    e2, _, _, strain = tp.terms([(i, j), (j, i)], grid, fields, kin.conjugates({i: b}))
    expected = [e2+b2, strain(b2, 0, 0), strain(b2, 1, 2)]

    def full(e, phase):
        pop = grid.i0+2*e*(b*phase).real+e**2*b2
        clock = 1+2*e*(h*phase).real
        shape = -2*e*(q*phase).real
        vals = []
        for r, s in ((0, 0), (1, 2)):
            test = np.zeros((3, 3))
            test[r, s] = -1
            mat, grad = expm_frechet(shape, (test+test.T)/2)
            l = np.sqrt(v@mat@v)
            vals.append(pop*clock*(v@grad@v)/(2*l))
        return np.array([pop*l, *vals])

    step = .001
    result = np.mean([(full(step, k)+full(-step, k)-2*full(0., k))/(2*step**2)
                      for k in (1., 1j)], axis=0)
    np.testing.assert_allclose(result, expected, atol=2.e-8, rtol=0.)


def test_all_second_order_sectors_with_saved_rotation():
    path = Path(__file__).resolve().parents[1]/"artifacts"/"systems"
    def load(name):
        return json.loads((path/(name+".json")).read_bytes())

    row = load("coupled_response")["results"]["scan"][-1]
    response = cp.Response(*cp.fp.ec.build(load("electron"), load("circulation")), row["orders"])
    z, w = cp.restore_leading(response, row)
    grid = kin.Orbits(response, 20, 48)
    fields = kin.first_order(grid, w/w[np.argmax(abs(w[:response.d.n]))])
    s = kin.transport(grid, fields, z)
    result = tp.audit(grid, fields, s)
    assert max(result["checks"].values()) < 1.e-8
    data = result["profiles"]
    assert data.shape == (5, 7, 8, 2)
    assert np.linalg.norm(data[0, 1]-data[0, 0]) > 1.e-3
    assert data[0, 2, 0, 0] < 0 < data[0, 3, 0, 0]
    assert min(np.linalg.norm(data[:, 1], axis=(1, 2))) > 1.
    assert not result["full_source"] and not result["second_geometry_supplied"]
