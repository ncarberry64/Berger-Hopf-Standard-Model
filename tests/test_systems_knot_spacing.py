"""Held fields, local spin statistics and relaxed mechanical response are separate tests."""
import json

import mpmath as mp
import numpy as np
import pytest
import sympy as sp

from bhsm.systems import knot_spacing as ks
from scripts import bhsm_knot_spacing as study


def test_pinned_scope(tmp_path):
    record = study.audit(study.ROOT)
    assert record == json.loads((study.ROOT/study.OUTPUT).read_bytes())
    assert record["checkpoint"].startswith("0dcb7060")
    assert not any(record[k] for k in ("physical_prediction", "physical_spin_derived",
                                      "electron_knot_selected", "material_exchange_derived",
                                      "stable_spacing_derived", "fitted_material_data"))
    for name in record["inputs_sha256_lf"]:
        item = tmp_path/name
        item.parent.mkdir(parents=True, exist_ok=True)
        item.write_bytes(b"{}")
        with pytest.raises(ValueError, match="changed checkpoint input "+name):
            study.audit(tmp_path)
        item.write_bytes((study.ROOT/name).read_bytes())
    assert study.audit(tmp_path) == record


@pytest.mark.parametrize("d", [0, .25, 1.5, 2, 6])
def test_singular_values_and_electrostatic_integral(d):
    axes = np.eye(3)
    delta = np.array([1, 2, -2])*d/3
    matrix = np.array([[ks.overlap(delta, a, b) for b in axes] for a in axes])
    mag, elec = ks.relaxed(d)
    x = d**2/4
    assert np.allclose(np.linalg.svd(matrix, compute_uv=False), [-mag, -mag, (1+x)**-3])
    assert np.trace(matrix)/3 == pytest.approx((1-x)/(1+x)**4)
    with mp.workdps(39):
        # Fourier-space Coulomb integral from the transformed density, length one.
        def sinc(k):
            return mp.sin(k*d)/(k*d) if d and k else 1
        value = 2*mp.quad(lambda k: mp.exp(-2*k)*sinc(k), [0, 1, 8, 25, mp.inf])
        assert elec == pytest.approx(float(value), abs=1e-14)


def test_no_interior_minimum_sign_bounds():
    x, t = sp.symbols("x t", positive=True)
    mag = -sp.sqrt(1+x/4)/(1+x)**3
    A = mag.diff(x)
    B = -sp.diff(1/(1+x*t**2), x)
    assert sp.simplify(A.subs(x, 0)/sp.integrate(B.subs(x, 0), (t, 0, 1))) == sp.Rational(69, 8)
    assert sp.simplify(A.diff(x)/A+3/(1+x)+18/((1+x)*(23+5*x))+1/(2*(4+x))) == 0
    assert sp.simplify(B.diff(x)/B+2/(1+x)-2*(1-t*t)/((1+x)*(1+x*t*t))) == 0
    # The clamped extremum has nonzero angular derivative for just one rotating axis.
    a = np.array([1., 0., 0.])
    step = 1.e-6

    def value(angle):
        b = (np.cos(angle), np.sin(angle), 0.)
        return ks.overlap((0, 0, 2), a, b)
    assert (value(step)-value(-step))/(2*step) == pytest.approx(1/8)


@pytest.mark.parametrize("delta", [(0, 0, 2), (.5, -.3, 1.1), (2, 0, 0)])
def test_local_spin_weight_from_two_spinors(delta):
    sigma = np.array([[[0, 1], [1, 0]], [[0, -1j], [1j, 0]], [[1, 0], [0, -1]]])
    w = np.array(delta)/2
    for xi in [np.array([1., 0.]), np.array([1., 2.+1j])/np.sqrt(6)]:
        n = np.array([np.vdot(xi, s@xi).real for s in sigma])
        U = 1j*np.einsum("i,ijk->jk", w, sigma)
        cols = np.column_stack([(np.eye(2)+sign*U)@xi for sign in (-1, 1)])
        cols /= np.sqrt(1+w@w)
        assert ks.midpoint(delta, n) == pytest.approx(abs(np.linalg.det(cols))**2)


def test_compliance_includes_host_and_relaxing_electronic_mode():
    # F = .5 v^T H v - B p^T v with v = (strain, internal coordinate).
    H = np.array([[4., 1.5], [1.5, 3.]])
    p = np.array([.4, 2.])
    free = np.linalg.solve(H, p)
    clamped_chi = p[1]**2/H[1, 1]
    result = ks.strain_response(H[0, 0]-H[0, 1]**2/H[1, 1],
                                p[0]-p[1]*H[0, 1]/H[1, 1])
    assert result == pytest.approx((free[0], p@free-clamped_chi))
    assert result[0] < 0 < result[1]


def test_reject_invalid_parameters():
    with pytest.raises(ValueError):
        ks.strain_response(0, 1)
    with pytest.raises(ValueError):
        ks.relaxed(-1)
    with pytest.raises(ValueError):
        ks.overlap((0, 0, 0), (1, 1, 0), (0, 0, 1))
