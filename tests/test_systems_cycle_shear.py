"""Check the shear criterion with exact face integrals and independent characteristics."""
from fractions import Fraction as Q
from math import factorial, prod

import numpy as np
import pytest
import sympy as sp

from bhsm.systems import cycle_shear as shear
from scripts import bhsm_self_organization as saved


@pytest.fixture(scope="module")
def electron():
    return saved.load(saved.ROOT, saved.ELECTRON)


def test_shear_audit_without_target(electron, monkeypatch):
    def forbidden(*args, **kwargs):
        raise AssertionError("unexpected charged target solve")

    from bhsm.systems.preparation_design import Layer
    monkeypatch.setattr(Layer, "solve", forbidden)
    row = shear.audit(electron)
    assert 0.17 < row["face_min_eigenvalue"] < 0.18
    assert not row["physical_prediction"] and not row["free_shear_cycle"]
    ratios = row["required_degree_two_per_degree_zero_pressure"]
    assert ratios["2"] == pytest.approx(-np.sqrt(14)/504)
    assert ratios["4"] == pytest.approx(np.sqrt(14)/756)


def test_exact_cross_and_bulk_moments():
    # Integrate over independent radius, squared inclination and azimuth.
    u, v, w, y = sp.symbols("u v w y")  # first three are squared components

    def moment(i, j, k, l):
        r = Q(factorial(j), 2)/prod(Q(2*(i+l+m)+1, 2) for m in range(j+1))
        z = Q(factorial(i)*factorial(j+k), factorial(i+j+k+1))
        az = Q(factorial(2*j)*factorial(2*k),
               4**(j+k)*factorial(j)*factorial(k)*factorial(j+k))
        return r*z*az

    def average(p):
        terms = sp.Poly(72*u*v*p, u, v, w, y).terms()
        return sum(coefficient*moment(*powers) for powers, coefficient in terms)

    b, c, s2 = u-v, 2*y-1-u+v, 4*y*(1-y)*w
    mean = 5*(b*b+(c*c+s2)/2)-1
    cos2, cos4 = 10*b*c, 5*(c*c-s2)/2
    assert average(1) == Q(4, 5) and average(mean) == 0
    assert average(cos2)/8 == average(cos4)/8 == Q(1, 105)
    assert 14*average(mean**2)/16 == Q(8, 35)
    assert 14*average(cos2**2+100*b*b*s2)/32 == Q(8, 21)
    assert 14*average(cos4**2+25*c*c*s2)/32 == Q(4, 21)


def test_stiffness_and_invalid_modes():
    assert shear.stiffness(0) == (8, 48)
    assert shear.stiffness(7)[1] == Q(-767, 10395)
    assert shear.stiffness(6)[1] == 13
    assert shear.stiffness(8)[1] == Q(-136, 9)
    assert all(shear.stiffness(n+1)[1] < shear.stiffness(n)[1] for n in range(5, 40))
    for n in (-1, .5):
        with pytest.raises(ValueError, match="integer harmonic"):
            shear.transfer(n)


@pytest.mark.parametrize("n", [0, 1, 2, 3, 4, 7, 11])
def test_transport_integrated_from_the_face(electron, n):
    waves = shear.Waves(shear.environment(electron, 5, 5, 7))
    mask = waves.split > 0
    gram = waves.q[mask][:, mask]

    def vertex(t):
        return (waves.rotation(t) @ waves.k)[mask][:, [1, 3]]

    x, w = np.polynomial.legendre.leggauss(64)

    def ell(a):
        # Solve d ell / da + i n ell = i n K from ell(0)=0.
        t = (1+x)*a/2
        samples = np.array([vertex(s) for s in t])
        return 1j*n*a/2 * np.einsum("t,tij->ij", w*np.exp(1j*n*(t-a)), samples)

    end = np.linalg.norm(ell(2*np.pi), axis=0)
    assert end[0] < 1.e-10
    if n in (2, 4):
        assert end[1] > 1.
    else:
        assert end[1] < 1.e-10
    d = np.diag(waves.freq2[[1, 3]] - n*n).astype(complex)
    for t, weight in zip(np.pi*(1+x), w/2):
        k = vertex(t)
        d += weight * k.T @ gram @ (ell(t)-k)
    expected = shear.transfer(n)
    assert np.max(abs(d[:, :expected.shape[1]] - expected)) < 1.e-10
