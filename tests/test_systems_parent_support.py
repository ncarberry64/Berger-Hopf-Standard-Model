"""Rebuild displaced contact by transporting the probability before projection."""
from math import pi

import numpy as np
import pytest
from numpy.polynomial.legendre import Legendre, leggauss

from bhsm.systems.parent_support import margins, response


def test_projection_moved_before_solving():
    node, dx = leggauss(220)
    x = node*pi/2
    dx *= pi/4  # two copies, each carries half the weight
    c, F = np.cos(x), (2*x+np.sin(2*x))/pi
    h = 1-F*F
    P = dx*15*h*h*c*c/(2*pi)
    zeta = sum(P/c)
    assert sum(P) == pytest.approx(1)
    B = [Legendre.basis(i) for i in range(32)]
    def basis(u):
        return np.array([np.cos(u)*p(np.sin(u)) for p in B])
    u = basis(x)
    du = np.array([c*c*p.deriv()(np.sin(x))-np.sin(x)*p(np.sin(x)) for p in B])
    K = (du*(dx*h*c))@du.T+(u*(dx*h*4/c))@u.T

    def loads(t, widen=False):
        s = np.arctan(np.exp(t)*np.tan(x)) if widen else np.arctan(
            np.sinh(np.arcsinh(np.tan(x))+t))
        q = P/np.cos(s)
        if not widen:
            assert sum(q) == pytest.approx(zeta*np.cosh(t), rel=1.e-12)
        return basis(s)@(q/sum(q)), np.log(sum(q))

    old, _ = loads(0)
    v = np.linalg.solve(K, old)
    predicted = response()
    assert v@old == pytest.approx(predicted["static_gain"])
    t = .0006
    p, _ = loads(t)
    m, _ = loads(-t)
    first = (p-m)/(2*t)
    assert (p-2*old+m)@v/t**2 == pytest.approx(predicted["geometry"], abs=5.e-7)
    assert first@np.linalg.solve(K, first) == pytest.approx(predicted["odd_release"], abs=2.e-6)
    p, y = loads(t, True)
    m, z = loads(-t, True)
    assert (p-m)@v/(2*t) == pytest.approx(predicted["spread_field"], abs=5.e-7)
    assert (y-z)/(2*t) == pytest.approx(predicted["spread_metric"], abs=5.e-7)


def test_displacement_resolution():
    ref = response(16, 128)
    fine = response(24, 192)
    assert all(abs(ref[k]-fine[k]) < 1.e-9 for k in ref)
    assert ref["odd_limit"] < float(margins()["odd_release_upper"])


def test_residual_shear_equation():
    import sympy as sp
    x, lam = sp.symbols("x lam", positive=True)
    w, s = sp.Function("w")(x), sp.sin(x)
    a = s*s*w
    h = 1-lam*w
    lhs = -sp.diff(a, x, 2)+2*a/s**2+lam*s**2*a-s**4
    op = -sp.diff(s**4*sp.diff(h, x), x)/s**4+(4+lam*s*s)*h-4
    assert sp.simplify(op+lam*lhs/s**2) == 0
