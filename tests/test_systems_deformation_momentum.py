"""Momentum projected onto angular gradients outside the transverse evolution."""
import json
from pathlib import Path

import numpy as np
import pytest

from bhsm.systems import coupled_response as cp, deformation_fields as df
from bhsm.systems import deformation_momentum as momentum, deformation_solve as ds


@pytest.fixture(scope="module")
def release():
    root = Path(__file__).resolve().parents[1]/"artifacts"/"systems"
    def load(name):
        return json.loads((root/(name+".json")).read_bytes())

    row = load("coupled_response")["results"]["scan"][-1]
    r = cp.Response(*cp.fp.ec.build(load("electron"), load("circulation")), row["orders"])
    z, v = cp.restore_leading(r, row)
    run = ds.start(r, v, z, (26, 48))
    pressure = load("timing")["results"]["pressure"]
    return run, {k: ds.solve(run, k, pressure, 8, 16) for k in (df.O, (2, 0))}


def test_gradient_independence_and_divergence(release):
    run, cases = release
    for key, case in cases.items():
        t = momentum.longitudinal(run.bg, case, 4)
        bg, ix = run.bg, case.test.ix
        grad = df.vector_gradient(bg.y, key, t.b, t.br)
        np.testing.assert_allclose(grad, grad.swapaxes(-2, -1), atol=2.e-9, rtol=0.)
        div = grad.trace(axis1=-1, axis2=-2)
        expected = -case.test.V[:, ix.V][:, :4]*np.sqrt(case.test.lap[:4])
        np.testing.assert_allclose(div, expected, atol=2.e-9, rtol=0.)
        transverse = case.test.b[:, ix.b]
        cross = np.einsum("n,nki,nji->kj", bg.w, t.b.conj(), transverse)
        assert np.max(abs(cross)) < 1.e-11


def test_path_and_matter_momentum_reconstruction(release):
    run, cases = release
    result = momentum.audit(run, cases)
    assert result["maximum"] < 1.e-8
    assert np.all(result["scales"] > .1)
    # Omitting either the driving or the induced change would fail by far more.
    assert np.min(result["norm_by_term"][:, -2:]) > .01
    assert np.min(result["norm_by_term"][:, :3]) > 1.e-8
