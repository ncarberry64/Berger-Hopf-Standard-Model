"""Independent field, current, witness and material checks in the flat chart."""
from fractions import Fraction as Q
import json
from pathlib import Path

import numpy as np
from numpy.polynomial.legendre import leggauss
import pytest
from scipy.integrate import quad
import sympy as sp

from bhsm.systems import knot_inverse as ki


def _field(point):
    x, y, z = point
    d = 1+point@point
    return 12*np.array([2*(x*z-y), 2*(y*z+x), 2-d+2*z*z])/d**3


@pytest.mark.parametrize("xyz", [[0, 0, 0], [.041, .01, 0], [.23, -.6, 1.7], [-1, .4, .02]])
def test_static_maxwell_and_flux(xyz):
    p = np.array(xyz)
    eps = 1.e-5
    def value(direction):
        return np.array(ki.inverse_profile(p+eps*direction))
    deriv = np.array([(value(e)-value(-e))/(2*eps) for e in np.eye(3)])
    assert np.trace(deriv) == pytest.approx(0, abs=2e-8)
    assert (deriv-deriv.T)[[1, 2, 0], [2, 0, 1]] == pytest.approx(_field(p), abs=2e-8)


def test_field_error_from_spatial_quadrature():
    # Spherical coordinates. Azimuth is immaterial and the angular integrand
    # is polynomial. Infinite radial tail included with r=tan(t).
    nodes, weights = leggauss(64)
    c, w = leggauss(5)
    for gain in (0, 1.5, -2.):
        integral = 0.
        for t, dt in zip(nodes, weights):
            r = np.tan((1+t)*np.pi/4)
            for z, dz in zip(c, w):
                point = r*np.array([np.sqrt(1-z*z), 0, z])
                v = _field(point)-gain*np.array(ki.inverse_profile(point))
                integral += dt*dz*r*r*(1+r*r)*(v@v)
        assert integral/36 == pytest.approx(float(ki.mismatch_squared(gain)), abs=3e-13)


def test_moment_and_exterior_dipole():
    # 1/2 times r x j integrated in the axial projection, q=v=L=1.
    coefficient = 8/(3*np.pi)*quad(lambda r: r**4/(1+r*r)**3, 0, np.inf)[0]
    assert coefficient == pytest.approx(.5, abs=2e-13)
    r = 1.e5
    b = np.array(ki.inverse_profile([r, 0., 0.]))*r**3
    assert b == pytest.approx([0, 6, -1.5*np.pi], rel=3.e-5)


def _space(p, r, z, d):
    """Exact cylindrical integral on R³ divided by pi² for rational fields."""
    num, den = sp.fraction(sp.cancel(p))
    power = sp.degree(den, r)//2
    factor = den.subs({r: 0, z: 0})
    assert sp.expand(den-factor*d**power) == 0
    total = 0
    for (a, b), weight in sp.Poly(num, r, z).terms():
        if b % 2:
            continue
        n = sp.Rational(a+2, 2)
        m = sp.Rational(b+1, 2)
        assert power > n+m
        total += weight*sp.gamma(n)*sp.gamma(m)*sp.gamma(power-n-m)
    return sp.simplify(total/(factor*sp.pi*sp.gamma(power)))


def test_arbitrary_aligned_gain_witness_and_causal_bounds():
    r, z = sp.symbols("r z", real=True)
    d = 1+r*r+z*z
    def curl(field):
        a, b, c = field
        return sp.Matrix([-b.diff(z), a.diff(z)-c.diff(r), (r*b).diff(r)/r]).applyfunc(sp.factor)
    def inner(a, b):
        return _space(a.dot(b), r, z, d)
    potential = 3*sp.Matrix([2*r*z, 2*r, 1-r*r+z*z])/d**2
    b = curl(potential)
    j = curl(b)
    Y = -2*sp.Matrix([r, 0, z]).cross(b)
    assert sp.cancel(Y.dot(b)) == 0
    first, second = curl(d*Y), curl(Y)
    assert inner(b, b) == 18
    assert [inner(first, b), inner(second, b)] == [48, 18]
    assert [inner(first, first), inner(first, second), inner(second, second)] == [768, 168, 108]
    optimal = first*sp.Rational(3, 76)+second*sp.Rational(2, 19)
    assert inner(optimal, b) == inner(optimal, optimal) == 18*ki.witness_bound_squared()
    assert sp.cancel(j.dot(j)-24**2*(4+r*r)/d**6) == 0
    assert 18*sp.integrate(r*sp.sqrt(1+3*r*r), (r, 0, 1)) == 14
    chi = 3*z/(2*d)
    corrected = potential-sp.Matrix([chi.diff(r), 0, chi.diff(z)])
    assert sp.cancel(corrected.dot(corrected)-9*((9*(d-1)+1)*d-4*z*z)/(4*d**4)) == 0
    assert sp.simplify(corrected.dot(corrected).subs({r: 1/sp.sqrt(3), z: 0})) == sp.Rational(243, 64)


@pytest.mark.parametrize("u", [0., .002, .4, 1., 5.])
def test_sourced_tensor_direct_fourier(u):
    # Angular integration of (I-kk^T) exp(2i u p cos theta) after
    # radial integration of p² exp(-2p). Normalize each channel at u=0.
    def radial(c):
        return ((1-1j*u*c)**-3).real
    longitudinal = .75*quad(lambda c: (1-c*c)*radial(c), -1, 1)[0]
    transverse = .375*quad(lambda c: (1+c*c)*radial(c), -1, 1)[0]
    l, t, f = ki.sourced_channels(u)
    assert (l, t, f) == pytest.approx((longitudinal, transverse, (longitudinal+2*transverse)/3),
                                      abs=1.e-12)


def test_titanium_stress_with_explicit_amplitude_recovery():
    materials = json.loads((Path(__file__).resolve().parents[1]/
                            "artifacts/systems/materials.json").read_bytes())
    result = ki.audit(materials)
    assert Q(result["titanium"]["short_absolute_MHz_ceiling"]) < 95
    assert 6.35 < float(result["mixed_site"]["missing_log_slope_at_least"]) < 6.37
    for u in (.05, .4, 1., 2., 10., 50.):
        for p in (.5, .75, 1.):
            def response(scale, eta):
                L, T, _ = ki.sourced_channels(scale*u)
                return [T+p*eta*(L-T), scale**-3*(1-3*p*eta)]
            far = [response(1, eta) for eta in (1/26, 25/26)]
            short = response(3/np.sqrt(13), .5)
            for a in (28, 68):
                for b in (-80, -40):
                    assert abs(short@np.linalg.solve(far, [a, b])) < 95
    with pytest.raises(ValueError):
        ki.causal_bounds(-1.)
    with pytest.raises(ValueError):
        ki.sourced_channels(-1.)
