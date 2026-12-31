"""Coordinate checks of both charged spinors and stresses on the stationary optical slice."""
import json
from math import comb
from pathlib import Path

import numpy as np
import pytest

from bhsm.systems import circulation_moving as cm, circulation_stress as cs

X, Y, Z = np.array([[[0, 1], [1, 0]], [[0, -1j], [1j, 0]], [[1, 0], [0, -1]]])
S = np.array([np.kron(np.eye(2), s) for s in (X, Y, Z)])
ALPHA = np.array([np.kron(Z, s) for s in (X, Y, Z)])
M = np.kron(X, np.eye(2))


@pytest.fixture(scope="module")
def pair():
    path = Path(__file__).resolve().parents[1]/"artifacts/systems/electron.json"
    a = cm.Linked(json.loads(path.read_bytes()), 5, order=8, grid=64)
    c, level, _ = a.solve()
    return a, c, level


def polynomial(k, left, right, y):
    value = sum(comb(k+right, i)*comb(k+left, k-i)*y**i*(y-1)**(k-i)
                for i in range(k+1))
    return value*np.sqrt((2*k+left+right+1)*comb(k+left+right, right)/comb(k+right, right))


def spinor(a, c, z, hole):
    if hole:
        return np.kron(Y, Z)@spinor(a, c, z[::-1], False)
    y = abs(z[0])**2
    u = np.array([polynomial(k, a.n, 0, y) for k in range(a.order+1)])
    d = np.array([polynomial(k, a.n+1, 1, y) for k in range(a.order)])
    return z[0]**a.n*(c.reshape(2, -1)@
                      np.r_[np.c_[u, 0*u], np.c_[0*d, 1j*z[0]*z[1]*d]]).ravel()


def local(a, c, i, hole):
    x, t = np.sqrt(a.y[i]), np.sqrt(1-a.y[i])
    phase = np.exp(1j*np.array([.437, -.786]))
    z = phase*[x, t]
    k1 = np.conj(z[::-1])*[-1, 1]
    frame = np.array([k1, 1j*k1, 1j*z])
    ortho = np.array([[t, -x], [1j, 0], [0, 1j]])*phase
    rotate = (ortho@frame.conj().T).real
    def state(h, direction):
        return spinor(a, c, np.cos(h)*z+np.sin(h)*direction, hole)
    h = .0002
    derivatives = np.array([(state(-2*h, k)-8*state(-h, k)+8*state(h, k)-state(2*h, k))/(12*h)
                            for k in frame])
    psi = spinor(a, c, z, hole)
    p = a.fields(c)[1]
    potential = rotate.T@[0., x*p[i], t*p[-i-1]]
    pi = -1j*derivatives+.5*(S@psi)-potential[:, None]*psi
    return psi, rotate@pi, np.einsum("ij,jkl->ikl", rotate, ALPHA)


def test_jacobi_columns_and_derivatives():
    y = np.linspace(.02, .98, 18)
    for m, n in [(5, 0), (6, 1), (1, 0)]:
        v, d = cm.basis(y, m, n, 8)
        for k in range(8):
            g = polynomial(k, m, n, y+1.e-20j)
            np.testing.assert_allclose(v[:, k], g.real, atol=2.e-11)
            np.testing.assert_allclose(d[:, k], g.imag/1.e-20, atol=2.e-10)


@pytest.mark.parametrize("hole", [False, True])
def test_complex_coordinate_dirac_equation(pair, hole):
    a, c, level = pair
    v = a.fields(c)[0]
    for i in (8, 25, 39, 56):
        psi, pi, velocity = local(a, c, i, hole)
        h = np.einsum("ijk,ik->j", velocity, pi)+a.mu*M@psi+v[i]*psi
        np.testing.assert_allclose(h, (-level if hole else level)*psi, atol=2.e-9, rtol=0)


def test_two_spinors_give_the_charge_and_current(pair):
    a, c, _ = pair
    *_, rho, j = a.sources(c)
    for i in (10, 25, 40, 55):
        current = np.zeros(4)
        for hole in (False, True):
            psi, _, velocity = local(a, c, i, hole)
            current += (-1 if hole else 1)*np.r_[psi.conj()@psi, (velocity@psi)@psi.conj()].real
        y = a.y[i]
        np.testing.assert_allclose(current, [rho[i], 0., np.sqrt(y)*j[i], np.sqrt(1-y)*j[-i-1]],
                                   atol=2.e-12, rtol=0)


def test_maxwell_integrals_across_subregions(pair):
    a, c, _ = pair
    *_, rho, j = a.sources(c)
    v, p, dv, dp = a.fields(c)
    assert abs(a.w@v) < 1.e-13
    for values, target, end in [(rho, -4*a.y*(1-a.y)*dv, 0.),
                                (j, -4*(1-a.y)*(p+a.y*dp), 1.)]:
        poly = np.polynomial.Chebyshev.fit(a.y, values, a.field_order, domain=[0., 1.])
        integral = poly.integ(lbnd=end)
        np.testing.assert_allclose(a.lam*integral(a.y), target, atol=1.e-13, rtol=0)


def test_matter_and_field_tensor_from_individual_states(pair):
    a, c, level = pair
    data = cs.tensor(a, c, level)
    v = a.fields(c)[0]
    for i in (9, 30, 54):
        electric = np.array([data["electric"][i], 0., 0.])
        magnetic = np.array([0., data["b1"][i], data["b2"][i]])
        energy = (electric@electric+magnetic@magnetic)/(2*a.lam)
        flow = np.cross(electric, magnetic)/a.lam
        stress = energy*np.eye(3)-(np.outer(electric, electric)+np.outer(magnetic, magnetic))/a.lam
        for hole, sign in [(False, 1.), (True, -1.)]:
            psi, pi, velocity = local(a, c, i, hole)
            kinetic = sign*level-v[i]
            energy += sign*kinetic*np.vdot(psi, psi).real
            flow += sign*.5*((pi+kinetic*(velocity@psi))@psi.conj()).real
            deriv = ((velocity@psi).conj()@pi.T).real
            stress += sign*.5*(deriv+deriv.T)
        np.testing.assert_allclose([energy, *flow], [data["energy"][i], 0., data["flow1"][i],
                                                     data["flow2"][i]], atol=1.e-9, rtol=0)
        pr, p, q, t = [data[k][i] for k in ("pressure", "p11", "p22", "p12")]
        np.testing.assert_allclose(stress, [[pr, 0., 0.], [0., p, t], [0., t, q]], atol=1.e-9, rtol=0)


def test_total_angular_inventory_and_energy(pair):
    a, c, level = pair
    data = cs.tensor(a, c, level)
    assert abs(a.w@(np.sqrt(a.y)*data["flow1"])-5) < 1.e-10
    assert abs(a.w@(np.sqrt(1-a.y)*data["flow2"])+5) < 1.e-10
    row = cm.reading(a)
    assert abs(a.w@data["energy"]-row["pair_energy"]) < 1.e-10
    assert abs(a.w@data["field"]-row["electric"]-row["magnetic"]) < 1.e-10
