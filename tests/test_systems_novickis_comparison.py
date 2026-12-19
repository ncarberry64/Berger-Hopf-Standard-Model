"""Direct geometry, current and texture checks of the external comparison."""
from fractions import Fraction as Q
import json

import pytest
import sympy as sp

from bhsm.systems import novickis_comparison as nc


def test_berry_normalization_and_common_phase():
    t, p, a = sp.symbols("theta phi a", real=True)
    z = sp.Matrix([sp.cos(t/2), sp.exp(sp.I*p)*sp.sin(t/2)])
    n = sp.Matrix([sp.sin(t)*sp.cos(p), sp.sin(t)*sp.sin(p), sp.cos(t)])
    b = -sp.I*(z.H*z.diff(p))[0]
    omega = n.dot(n.diff(t).cross(n.diff(p)))
    assert sp.trigsimp(2*b.diff(t)-omega) == 0
    dz = z.diff(p)-sp.I*a*z
    residual = (dz.H*dz)[0]-n.diff(p).dot(n.diff(p))/4-(b-a)**2
    assert sp.expand(residual.rewrite(sp.exp)) == 0
    assert sp.simplify((sp.eye(2)-z*z.H)*(dz-z.diff(p))) == sp.zeros(2, 1)
    for w1, w2 in [(1, 1), (0, 1), (-1, 1)]:
        transformed = 2*sp.conjugate(z[0]*sp.exp(sp.I*w1*a))*z[1]*sp.exp(sp.I*w2*a)
        expected = sp.exp(sp.I*nc.rotation_weight(w1, w2)*a)*2*sp.conjugate(z[0])*z[1]
        assert sp.simplify(transformed-expected) == 0


def test_exact_flux_does_not_preserve_shifted_helicity():
    # A_H = 2(cos²(u) dv + sin²(u) dw). Integrate in the positive Hopf orientation.
    u, t = sp.symbols("u t", real=True)
    v = (1-t)*2*sp.cos(u)**2
    w = (1-t)*2*sp.sin(u)**2
    density = v*w.diff(u)-w*v.diff(u)
    h = sp.integrate(density, (u, 0, sp.pi/2))*(2*sp.pi)**2/(4*sp.pi)**2
    for a in (0, Q(1, 2), 1, 2):
        assert h.subs(t, a) == nc.shifted_helicity(a)
    assert nc.shifted_helicity(Q(1, 2)) == Q(1, 4)
    with pytest.raises(ValueError):
        nc.shifted_helicity(1, Q(1, 2))


def test_pullback_of_crossing_light_waves():
    t, x, y, a = sp.symbols("t x y a", real=True)
    u, v = a*sp.sin(t-x), a*sp.sin(t-y)
    for wave in (u, v):
        assert wave.diff(t, 2)-wave.diff(x, 2)-wave.diff(y, 2) == 0
    def area(i, j):
        return u.diff(i)*v.diff(j)-v.diff(i)*u.diff(j)
    assert (area(x, y).diff(t)+area(y, t).diff(x)+area(t, x).diff(y)).expand() == 0
    div = sum(area(t, i).diff(i) for i in (x, y))
    assert sp.trigsimp(div-a*a*sp.sin(y-x)) == 0
    assert nc.wave_divergence(0., float(sp.pi/2), 0.25) == pytest.approx(1/16)
    assert nc.wave_divergence(1., 1., 0.25) == 0


def test_total_charge_is_unchanged_while_local_density_is_not():
    x, z = sp.symbols("x z", real=True)
    depth = sp.Rational(1, 2)
    b_y = (1+depth*sp.sin(x))/2
    change = sp.sin(z).diff(z)*b_y.diff(x)
    def mean(expr):
        return sp.integrate(expr, (x, 0, 2*sp.pi), (z, 0, 2*sp.pi))/(2*sp.pi)**2
    assert mean(change) == 0
    assert mean(change*sp.cos(x)*sp.cos(z)) == nc.weighted_density_change(Q(1, 2))
    with pytest.raises(ValueError):
        nc.weighted_density_change(1)


def test_two_direction_texture_and_nonuniqueness():
    x, y, p, q = sp.symbols("x y p q", positive=True)
    n = sp.Matrix([sp.sin(p*x)*sp.cos(q*y), sp.sin(p*x)*sp.sin(q*y), sp.cos(p*x)])
    nx, ny = n.diff(x), n.diff(y)
    omega = sp.trigsimp(n.dot(nx.cross(ny)))
    assert sp.trigsimp(omega-p*q*sp.sin(p*x)) == 0
    grad = sp.trigsimp(nx.dot(nx)+ny.dot(ny))
    energy = sp.integrate(3*grad/2+5*omega**2/2, (x, 0, 2*sp.pi/p))*p/(2*sp.pi)
    test = lambda p, q: nc.texture_energy(p, q, 3, 5)
    for a, b in ((2, 3), (1, 1), (2, 1), (1, 3)):
        assert energy.subs({p: a, q: b}) == test(a, b)
    assert nc.mixed_difference(test, 2, 1, 3, 1) == (30, 5)
    # A distinct invariant |grad n|⁴ has the same p²q² component.
    other = sp.integrate(grad**2, (x, 0, 2*sp.pi/p))*p/(2*sp.pi)
    diagnostic = lambda a, b: other.subs({p: a, q: b})
    assert nc.mixed_difference(diagnostic, 2, 1, 3, 1) == (24, 4)
    with pytest.raises(ValueError):
        nc.mixed_difference(test, 1, 1, 2, 3)
    with pytest.raises(ValueError):
        nc.texture_energy(0, 1, 3, 5)


def test_comparison_scope():
    record = nc.audit()
    assert json.loads(json.dumps(record, allow_nan=False)) == nc.audit()
    assert not any(record[k] for k in ("charge_from_linking_derived",
                                      "material_coefficient_transferred", "physical_prediction"))
    assert record["static"]["gauss_charge_in_e"] == 0
    assert record["two_direction_test"]["synthetic_relative_error"] == "0"
