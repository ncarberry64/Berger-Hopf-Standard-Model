"""Continuum constraints tested independently on a moving two-sided cap."""
from copy import deepcopy
from fractions import Fraction as Q
import json
from math import cos, exp, pi, sin
from pathlib import Path

import pytest
from scipy.integrate import quad, solve_ivp

from bhsm.systems import finite_pressure as fp


def load():
    root = Path(__file__).resolve().parents[1]/"artifacts/systems"
    return [json.loads((root/(n+".json")).read_bytes())
            for n in ("flow_support", "knot_response", "electron")]


def test_moving_pressure_inputs_and_scope():
    data = load()
    out = fp.audit(*data)
    assert not out["pressure_closed"] and not out["periodic_motion_measured"]
    assert Q(out["uniform_bounds"]["B_upper"]) < 2
    for row in out["rows"].values():
        assert float(row["minimum_mean_moment_if_storage_returns"]) > .075
    bad = deepcopy(data)
    bad[1]["results"]["parent_support"]["normal"]["rows"]["e"]["field_source_norm"] = "0"
    with pytest.raises(ValueError, match="archived load"):
        fp.audit(*bad)


def test_sharp_geometric_threshold_and_gauge_square():
    for shape in (-9/40, -.08, 0, .2, 1/4):
        def beta(x, z):
            c = cos(x)
            F = (2*x+sin(2*x))/pi
            return c*(1-F*F)**2*exp(z*c*c)
        for z in (4*shape/3, -2*shape/3):
            norm = quad(lambda x: beta(x, z), 0, pi/2)[0]
            a = 4*quad(lambda x: beta(x, z)*fp.cap(x, shape)[2], 0, pi/2)[0]/norm-1
            assert a > .04
        def cost(x):
            p, _, w, h, hx = fp.cap(x, shape)
            assert hx > 0
            return ((3*w-1-a)*beta(x, z)/norm)**2/hx
        assert quad(cost, 0, pi/2)[0] < 2
    assert fp.cap(pi/2-.001, -.24)[-1] < 0


def manufactured(t, x, speed):
    # Manufacture the proper source directly from the moving bulk equation.
    c, s = cos(x), sin(x)
    F = (2*x+sin(2*x))/pi
    R, Rt = 1+.1*cos(t), -.1*sin(t)
    shape, st = .17*sin(t), .17*cos(t)
    CK = 8*pi*pi*R**5
    Z = CK*R*(1-F*F)*c*exp(-4*shape*c*c/3)
    Zt = Z*(6*Rt/R-4*st*c*c/3)
    Zx = Z*(-8*F*c*c/(pi*(1-F*F))-s/c+8*shape*c*s/3)
    V = 4*exp(8*shape*c*c/3)/(c*c)
    a = 2+cos(2*t)
    u, ux, uxx = a*c*c, -2*a*c*s, 2*a*(s*s-c*c)
    v, vt = -2*sin(2*t)*c*c, -4*cos(2*t)*c*c
    d = -(Zt*v+Z*vt-Zx*ux-Z*uxx+Z*V*u)/R
    return fp.local_terms(x, shape, R, CK, u, ux, v, d, speed)


def test_virial_on_each_side_of_a_moving_cut():
    # Integrate conformal time over a non-periodic segment.
    t1, t2 = .23, 1.12
    cut = lambda t: .83+.22*sin(2*t)
    speed = lambda t: .44*cos(2*t)
    terms = []
    for side in (-1, 1):
        def span(t):
            return (0, cut(t)) if side < 0 else (cut(t), pi/2)
        def inside(t):
            def integrand(x):
                m, _, _, bulk = manufactured(t, x, 0)
                return (1+.1*cos(t))*(m-bulk)
            return quad(integrand, *span(t))[0]
        def storage(t):
            return quad(lambda x: manufactured(t, x, 0)[1], *span(t))[0]
        def face(t):
            return -side*(1+.1*cos(t))*manufactured(t, cut(t), speed(t))[2]
        term = quad(face, t1, t2)[0]
        assert abs(term) > 1
        assert quad(inside, t1, t2)[0]+storage(t2)-storage(t1) == pytest.approx(term, abs=1.e-9)
        terms.append(term)
    assert abs(sum(terms)) < 1.e-11


def test_tip_identity_with_strain_change():
    # Regular polynomial field, singular test truncated before the pole.
    end = 1.37
    def homogeneous(x, y):
        p, V = fp.cap(x, 0)[:2]
        return y[1]/p, p*V*y[0]
    test = solve_ivp(homogeneous, (0, end), (1., 0.), rtol=2.e-12, atol=1.e-13,
                     method="DOP853", dense_output=True).sol
    shape = .21
    def integrand(x):
        c, s = cos(x), sin(x)
        F = (2*x+sin(2*x))/pi
        u, ux, uxx = c*c, -2*c*s, 2*(s*s-c*c)
        p0, V0 = fp.cap(x, 0)[:2]
        p, V = fp.cap(x, shape)[:2]
        px = p*(-8*F*c*c/(pi*(1-F*F))-s/c+8*shape*c*s/3)
        phi, flux = test(x)
        return phi*(-px*ux-p*uxx+p*V*u)-(p-p0)*flux*ux/p0-(p*V-p0*V0)*phi*u
    phi, flux = test(end)
    p = fp.cap(end, shape)[0]
    target = flux*cos(end)**2+phi*p*sin(2*end)
    assert quad(integrand, 0, end)[0] == pytest.approx(target, rel=1.e-9)
