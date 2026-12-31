"""Independent checks on the comparison strip without rerunning earlier solves."""
from copy import deepcopy
import json
from math import pi, sin, sqrt
from pathlib import Path

import numpy as np
import pytest
from scipy.integrate import quad

from bhsm.systems import organize_gap as gap


def _saved():
    path = Path(__file__).resolve().parents[1] / "artifacts/systems/spikes.json"
    return json.loads(path.read_text(encoding="utf8"))


@pytest.mark.parametrize("a,b,n", [(.25, .625, 0), (.13, .52, 3), (.25, .625, 8)])
def test_concentration_by_direct_integration(a, b, n):
    def mode(i, y):
        return np.cos(i*pi*(1+y)/2) if i else 1/sqrt(2)

    exact = [[sum(quad(lambda y: mode(i, y)*mode(j, y), u, v)[0]
                  for u, v in ((-b, -a), (a, b))) for i in range(n+1)]
             for j in range(n+1)]
    assert np.max(abs(gap.cut_gram(a, b, n) - exact)) < 2.e-14
    check = gap.threshold(a, b, n)
    assert check["tail_norm_fraction"] == pytest.approx(
        np.linalg.eigvalsh(np.eye(n+1) - exact)[0], abs=1.e-10)
    assert 0 < check["trace_bound"] < check["tail_norm_fraction"] < 1

    # A one-cut trace u=(y-a)(b-y) extended by zero. Bound the left side
    # from below by its first 64 terms and the right side from above via
    # the exact L2 and H1 norms and Cauchy-Schwarz.
    x, w = np.polynomial.legendre.leggauss(80)
    width = b - a
    y = a + (1+x)*width/2
    m = np.arange(64)
    u = np.cos(pi*m[:, None]*(1+y)/2) @ (w*(y-a)*(b-y)*width/2)
    u[0] /= sqrt(2)
    lhs = pi/2 * (np.sqrt(np.maximum(0, m*m-n*n)) @ u**2)
    norm2 = width**5/30
    rhs = check["trace_bound"] * sqrt(norm2*(norm2 + width**3/3))
    assert lhs > rhs


@pytest.mark.parametrize("a,b,n", [(0., .5, 0), (.25, 1., 1), (.3, .2, 2), (.1, .8, -1)])
def test_unsupported_gap(a, b, n):
    with pytest.raises(ValueError, match="open cuts"):
        gap.threshold(a, b, n)


@pytest.mark.parametrize("length", [.15, .38, .72])
@pytest.mark.parametrize("shift", [.2, .8])
def test_paired_integral_and_virtual_work(length, shift):
    a = (1-length)*(1+shift)/2
    b = a + length
    A, B = sin(pi*a/2)**2, sin(pi*b/2)**2
    beta = B*(1-B)
    r = (A*(1-A)/beta)**.25
    d = (A + B - 2*A*B)/beta
    X = np.array([1.1, 2., 5.])
    P = r**4 + d*r*X + r*r*X**2
    rev = r**4*X**2 + d*r*X + r*r
    difference = (1+r*X)**2*P - (X+r)**2*rev
    assert r > 1 and d > 2*r*r and np.min(difference) > 0
    assert difference == pytest.approx(r*(r**2-1)*(d-2*r*r)*X*(X**2-1), rel=1.e-9)

    def moment(t, order):
        s = A + (B-A)*sin(t)**2
        return s**order/sqrt(s*(1-s))

    c = quad(moment, 0, pi/2, args=(1,))[0]/quad(moment, 0, pi/2, args=(0,))[0]
    assert (c-A)/(B-c) < r
    assert (B-c)**2/sin(pi*b) > (c-A)**2/sin(pi*a)


def test_controls_and_saved_inputs():
    saved = _saved()
    result = gap.audit(saved)
    p = saved["results"]["period"]["cases"]["passive"]
    costs = result["extra_energy_and_tip_balance"]
    assert costs["stop_through"] == pytest.approx(
        saved["results"]["period"]["cases"]["balanced_net_gap"]["circulation_cost"])
    q = costs["zero_slope_through"]
    period = costs["zero_slope_period"]
    assert (q - p["through"])*period/2 == pytest.approx(costs["zero_slope_cost"], abs=1.e-12)
    assert 0 < costs["zero_slope_cost"] < 5.e-6
    a, b = p["a"], p["b"]

    def slope(g):
        c = p["C"] + g/(2*p["side_integral"])
        return (sin(pi*b/2)**2-c)**2/sin(pi*b) - (c-sin(pi*a/2)**2)**2/sin(pi*a)

    assert abs(slope(period)) < 1.e-12
    assert slope(0.) < 0 < slope(2*period)
    assert not result["physical_prediction"] and not result["arbitrary_circulation_erased"]
    altered = deepcopy(saved)
    altered["results"]["period"]["cases"]["passive"]["through"] += .01
    with pytest.raises(ValueError, match="saved quarter gap"):
        gap.audit(altered)


def test_energy_of_local_tip_change():
    # Both the radial and angular gradient terms integrated over a slit disk.
    def density(u):
        f, df = (1-u)**2, -2*(1-u)
        return pi/2*((f/2 + u*df)**2 + f**2/4)

    assert quad(density, 0, 1)[0] == pytest.approx(pi/15, abs=1.e-14)
