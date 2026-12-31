"""Independent meridian spin and field derivatives for the degree-three parent probe."""
import json
from pathlib import Path

import numpy as np
import pytest

from bhsm.systems import formation_magnetic as fm
from bhsm.systems.sm_surface_flux import profiles


def saved(name):
    return json.loads((Path(__file__).resolve().parents[1]/"artifacts/systems"/(name+".json")).read_bytes())


@pytest.fixture(scope="module")
def cut():
    item = saved("particle_identity_history")["trials"]["e"]
    layer = fm.model(saved("electron"), item["model"]["mu"]).layer
    return layer, np.array(item["state"])[:layer.size]


def independent(l, state, r, m, n, phase, vacancy):
    """Direct spin matrices. The lower-component i and both angular phases are retained."""
    x, z = np.sin(r), np.cos(r)
    y = x*x
    a = l.r.a
    re, im, p, _ = l.r.unpack(state)
    up, down = a.spin(re+1j*im)
    t = np.array([1-y if vacancy else y])
    u, du = fm.profile(t, a.n, 0, len(up))
    d, dd = fm.profile(t, a.n+1, 1, len(down))
    q = np.concatenate([u@up, 1j*d@down]).ravel()
    qr = np.concatenate([du@up, 1j*dd@down]).ravel()
    s1 = np.array([[0., 1.], [1., 0.]])
    s2 = np.array([[0., -1j], [1j, 0.]])
    s3 = np.diag([1., -1.])
    if vacancy:
        move = np.kron(np.eye(2), s2)
        q, qr = move@q.conj(), -move@qr.conj()
    gamma = [-s1, x*s3-z*s2, z*s3+x*s2]
    alpha = [np.kron(g, s3) for g in gamma]
    orbital = [a.n, 0] if not vacancy else [0, a.n]
    H = 1.5*np.kron(np.eye(2), s3)+a.mu*np.kron(np.eye(2), s1)
    val = fm.basis(np.array([y, 1-y]), 1, 0, len(p))[0]@p
    for j, w in enumerate((x, z)):
        diag = np.repeat(orbital[j]+np.arange(2), 2)/w-w*val[j]
        H = H+alpha[j+1]@np.diag(diag)
    if (m, n) == (1, 0):
        h, dh = x*(3*y-2), z*(9*y-2)
    else:
        h = x**m*z**n
        dh = (m*z/x-n*x/z)*h
    Y = h*np.cos(phase)
    grad = np.array([dh*np.cos(phase), -m*h*np.sin(phase)/x, -n*h*np.sin(phase)/z])
    dt = -1j*H@q-alpha[0]@qr
    response = Y*dt-.5*np.einsum("i,ijk,k->j", grad, alpha, q)
    return q, qr, response, alpha, np.kron(gamma[0], np.eye(2)), Y


@pytest.mark.parametrize("mode", [(1, 0), (3, 0), (2, 1), (1, 2), (0, 3)])
def test_local_dirac_and_pressure_against_differentiated_meridian(cut, mode):
    l, state = cut
    a = l.r.a
    m, n = mode
    for point in (.37, .5, .81):
        r = np.arcsin(np.sqrt(point))
        y = np.array([point])
        fields = fm.snapshot(l, state, y)
        coeff = fm.coefficients(y, fields, m, n)
        for phase in (0., np.pi/2):
            check = np.zeros(4)
            for sign, v in ((1, False), (-1, True)):
                def at(t):
                    return independent(l, state, r+t, m, n, phase, v)
                q, qr, dq, alpha, g, h = at(0.)
                eps = 1.e-5
                dr = (at(-2*eps)[2]-8*at(-eps)[2]+8*at(eps)[2]-at(2*eps)[2])/(12*eps)
                pi = -1j*qr+.5*g@q
                dpi = -1j*dr+.5*g@dq+h*fields["er"][0]*q
                p = np.vdot(dq, alpha[0]@pi)+np.vdot(q, alpha[0]@dpi)
                j = [2*np.vdot(dq, op@q) for op in [np.eye(4), *alpha[1:]]]
                check += sign*np.array([*j, p]).real
            if phase:
                names = ["charge_sine", "intrinsic_phi_sine", "intrinsic_psi_sine",
                         "pressure_matter_sine"]
                np.testing.assert_allclose(check, [coeff[k][0] for k in names], atol=2.e-8)
            else:
                np.testing.assert_allclose(check[3], coeff["pressure_matter_cosine"][0], atol=2.e-8)


def test_unchanged_stress_against_earlier_profile(cut):
    l, state = cut
    y = np.linspace(.07, .95, 40)
    data = fm.snapshot(l, state, y)
    pressure = profiles(l, state)[0][3]
    np.testing.assert_allclose(data["P"][:len(y)], np.polynomial.legendre.legval(2*y-1, pressure),
                               atol=1.e-9)


def test_full_cross_products_cancel_normal_maxwell_stress(cut):
    l, state = cut
    y = np.array([.12, .37, .5, .88])
    data = fm.snapshot(l, state, y)
    def first(k):
        return data[k][:len(y)]
    def second(k):
        return data[k][len(y):][::-1]
    e = np.stack([first("er"), first("e"), second("e")], axis=1)
    b = np.stack([0*y, second("b"), first("b")], axis=1)
    for m, n in ((3, 0), (0, 3), (1, 2), (2, 1)):
        h = y**(m/2)*(1-y)**(n/2)
        v = np.stack([0*y, m*h/np.sqrt(y), n*h/np.sqrt(1-y)], axis=1)
        de, db = -np.cross(v, b), np.cross(v, e)
        c = fm.coefficients(y, data, m, n)
        np.testing.assert_allclose(c["electric_radial_sine"], de[:, 0])
        for i, label in enumerate(("radial", "phi", "psi")):
            np.testing.assert_allclose(c["magnetic_"+label+"_sine"], db[:, i])
        pressure = (e*de+b*db)@np.array([-1., 1., 1.])
        assert np.max(abs(pressure)) < 1.e-18


def test_hidden_release_and_four_equal_weights():
    out = fm.audit(saved("electron"), saved("forward_pressure"), saved("particle_identity_history"))
    row = out["cases"]["e"]["four"]
    assert len(row["harmonics"]) == 4 and not out["physical_prediction"]
    assert min(r["charge_sine"][0] for r in row["harmonics"]) < -.04
    assert row["rms_per_unit_fold"]["magnetic"] > .012
    for i in range(2):
        a, b = row["harmonics"][i], row["harmonics"][3-i]
        np.testing.assert_allclose(a["pressure_matter_sine"][0], -b["pressure_matter_sine"][0])
        np.testing.assert_allclose(a["charge_sine"][0], b["charge_sine"][0])
        assert abs(a["intrinsic_phi_sine"][0]) < 1.e-12
