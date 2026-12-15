"""Independent differential identities and boundary cases for the gravity bridge."""
import json
from fractions import Fraction as F

import pytest
import sympy as sp

from bhsm.systems.gravity import annular_gap, response


def test_projection_identities_and_certificate():
    """Differentiate the actual screened force factor before checking polynomial signs."""
    t, u, r = sp.symbols("t u r", positive=True)
    dt = sp.Rational(3, 2)*t*(1-t**2)

    def D(z):
        return sp.factor(r*sp.diff(z, r) + dt*sp.diff(z, t))

    force = 2*t/(1+t)
    y = D(force)/r**2
    a = sp.cancel(-D(y)/y)
    n = sp.cancel(-r**2*D(D(D(y))/r**2)/y)
    assert a == (1+6*t+3*t**2)/2
    coeff = response()["sign_certificate"]
    for name, expression in (("lower", n-18*a), ("upper", 35*a-n)):
        exact = sp.cancel((1+u)**6*expression.subs(t, (sp.Rational(6, 7)+u)/(1+u)))
        computed = sum(sp.Rational(c)*u**k for k, c in enumerate(coeff[name]))
        assert sp.expand(exact-computed) == 0
        assert all(F(c) >= 0 for c in coeff[name])


def test_annuli_and_minimax():
    report = response()
    assert report == json.loads(json.dumps(report))
    assert report["physical_prediction"] is False
    bounds = report["bounds"]
    p = F(bounds["inner_inverse_length_squared_min"])
    q = F(bounds["outer_inverse_length_squared_max"])
    gap = F(bounds["max_absolute_normalized_residual_min"])
    assert bounds["separated"] and p > q > 0
    assert gap == F(901, 1349)
    length_squared = 2/(p+q)
    assert p*length_squared-1 == 1-q*length_squared == gap
    scaled = annular_gap((15, 16), (50, 55), rv=10, support=10)
    assert F(scaled["inner_inverse_length_squared_min"]) == p/100
    assert F(scaled["max_absolute_normalized_residual_min"]) == gap


def test_weak_pairing_and_sheet():
    r = sp.symbols("r", positive=True)
    w = (r-2)**4*(3-r)**4
    y = 4*r**5 + 9
    lap = sp.diff(y, r, 2) + sp.diff(y, r)/r
    z = sp.diff(w, r, 3)-sp.diff(sp.diff(w, r)/r, r)
    for strong, weak in ((y, sp.diff(w, r)), (lap, z)):
        assert sp.integrate(sp.expand(w*sp.diff(strong, r)+weak*y), (r, 2, 3)) == 0
        assert sp.integrate(sp.expand(weak), (r, 2, 3)) == 0


def test_no_automatic_exclusion():
    close = annular_gap((2, 3), (4, 5))
    assert not close["separated"]
    assert close["max_absolute_normalized_residual_min"] == "0"
    for args in [((2, 3), (4, 5), 0, 1), ((2, 3), (3, 4), 1, 1),
                 ((2, 3), (4, 5), 1, 2), ((1, 2), (3, 4), 1, 0)]:
        with pytest.raises(ValueError):
            annular_gap(*args)
    with pytest.raises(TypeError):
        annular_gap((1.5, 2), (4, 5))
