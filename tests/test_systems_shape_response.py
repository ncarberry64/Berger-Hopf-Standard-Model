"""Independent controls on the scalar channel, frequency disk and pointwise comparison."""
import json
from types import SimpleNamespace as NS

import numpy as np
import pytest
from scipy import linalg as la

from bhsm.systems import deformation, deformation_basis, deformation_fields as df
from bhsm.systems import shape_border, shape_field, shape_trace
from scripts.bhsm_shape_response import ROOT, OUTPUT, inputs


@pytest.fixture(scope="module")
def sample():
    data = inputs()
    return deformation.resume(data, data["deformation"]["results"]["scan"][-1])


def test_scalar_pencil_on_round_metric():
    nodes, w = np.polynomial.legendre.leggauss(42)
    bg = NS(y=(1+nodes)/2, w=w/2, S=np.ones_like(nodes))
    for key in [df.O, df.A, df.B]:
        modes = shape_field.profiles(bg, key, 9)
        k = 2*np.arange(9)+sum(key)
        np.testing.assert_allclose(modes.mass, np.eye(9), atol=1.e-11)
        np.testing.assert_allclose(modes.kinetic, np.eye(9), atol=1.e-11)
        np.testing.assert_allclose(modes.stiffness, np.diag(k*(k+2)), atol=1.e-10)


def test_mass_source_and_adjoint(sample):
    run, sol, third = sample
    bg, d = run.bg, run.response.d
    t = shape_trace.density(run, sol, third)
    cols = shape_field.geometry_columns(run)
    v, err = shape_field.vertex(run, t, cols)
    assert err < 1.e-11
    assert np.max(abs(v[:, d.q])) == 0.
    np.testing.assert_allclose(v@run.w, t[1, df.A], atol=1.e-21)
    # Reconstruct the independent charged scale vertex against each scalar profile.
    f = run.first.u[:, run.first.ix.u][:, 1:]
    charged = v[:, :d.n].T@((bg.w/bg.S)[:, None]*f)
    np.testing.assert_allclose(charged, run.response.p.V[:d.n, :d.j], atol=1.e-15, rtol=0.)


def test_scalar_operator_variation(sample):
    run = sample[0]
    bg = run.bg
    cols = shape_field.geometry_columns(run)
    modes = shape_field.profiles(bg, df.A, 10)
    y = bg.y
    s = y**2-y
    grad = 2*np.sqrt(y*(1-y))*(2*y-1)
    c, speed = shape_field.radial_mix(bg, cols, modes, s, grad, 2.25)
    rng = np.random.default_rng(342)
    x = rng.normal(size=len(cols.columns))
    u, h, b, q = [np.einsum("yk...,k->y...", val, x) for val in (cols.u, cols.h, cols.b, cols.q)]
    z = -.9+.17j
    # Vary the unexpanded static scalar residual including determinant and shift.
    def weak(t):
        scale, lapse = bg.S+t*u, 1+t*h
        velocity = -t*b[:, 0]*grad
        mass_time = 2.25*scale**4*lapse*s-1j*z*scale**2*velocity/lapse
        flux = la.expm(-t*q)[:, :, 0]*(grad*scale**2*lapse)[:, None]
        flux += t*b*(velocity*scale**2/lapse)[:, None]
        return modes.f.T@(bg.w*mass_time)+np.einsum("y,yki,yi->k", bg.w, modes.g.conj(), flux)
    step = 1.e-6
    expected = (weak(step)-weak(-step))/(2*step)
    np.testing.assert_allclose((c+z*speed)@x, expected, atol=1.e-9, rtol=1.e-7)


def test_frequency_disk_with_exact_known_poles():
    # A symmetric indefinite pencil with roots 0.5 +/- 0.03i.
    g = np.diag([1., -1.])
    h = np.array([[.5, .03], [.03, -.5]])
    run = NS(w=np.array([1., 1j]), z=.5+.03j, response=NS(d=NS(g=g, h=h)))
    disk = shape_border.border(run)["disk"]
    shift = .8*disk["minimum_perturbation"]
    assert shift < disk["radius"] < run.z.imag
    poles = la.eigvals(h+shift*g, g)
    assert sum(abs(poles-run.z) < disk["radius"]) == 1
    for theta in np.arange(17)*2*np.pi/17:
        mat = (run.z+disk["radius"]*np.exp(1j*theta))*g-h
        assert la.norm(la.inv(mat), 2) < disk["resolvent_upper"]


def test_tensor_addition_rule_for_both_orientations():
    # Sum at a point in component coordinates, independently of the saved shape amplitudes.
    y = np.array([.18, .5, .71])
    for n in (3, 4, 5, 6):
        for sign in (1, -1):
            rows = []
            for i in range(1-n, n):
                for j in range(1-n, n):
                    basis = deformation_basis.basis((i, j), 4)
                    if sign*n in basis.tensor_curl:
                        rows.append(basis.evaluate(y)[2][:, basis.tensor_curl == sign*n])
            assert len(rows) == n*n-4
            matrix = np.concatenate(rows, axis=1).reshape(len(y), len(rows), 9)
            for q in matrix:
                vals = la.eigvalsh(q.conj().T@q)
                np.testing.assert_allclose(vals[:4], 0., atol=2.e-13)
                np.testing.assert_allclose(vals[4:], (n*n-4)/5., atol=2.e-13)


def test_conditional_conclusions():
    saved = json.loads((ROOT/OUTPUT).read_bytes())
    r = saved["results"]
    assert not saved["physical_prediction"] and not saved["formal_promotion"]
    assert saved["turns"] == 1432 and saved["additional_trips"] == 0
    assert not r["promotes_shared_shape"] and not r["stable_excitation_derived"]
    assert not r["comparison"]["inputs_to_forward"] and not r["stretch"]["higher_orders_bounded"]
    assert r["comparison"]["two_sided_log_scale_gap"] > 1500
    assert r["comparison"]["fixed_volume_log_scale_gap"] > 880
    assert r["stability"]["minimum_growth_inside"] > .001
    threshold = r["stability"]["disk"]["minimum_perturbation"]
    assert threshold > 2.e-5
    assert 0 < r["scalar"]["general"]["bare_radial_bound"] < threshold
    for row in r["scalar"]["example"]["scan"]:
        assert 0. < row["correction_upper"] < threshold
        assert max(row["checks"].values()) < 1.e-8
