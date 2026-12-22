"""A local orbital test with the metric and its induced magnetic flux retained."""
from dataclasses import replace
from math import cos, exp, pi, sin, sinh

import numpy as np
import pytest
from scipy.integrate import quad

from bhsm.systems import gap_orbit as go


@pytest.mark.parametrize("g", [0., 2., float("inf")])
def test_midplane_field_by_independent_integration(g):
    k, H, V, coupling, r = .82, 1.13, .32, -.21, 1.8
    bottom, top = .04, -.01
    mid = 0 if g == float("inf") else k*(bottom-top)/(
        2*k*np.cosh(k*H/2)+g*sinh(k*H/2))
    def potential(z):
        return (bottom if z < 0 else -top)*sinh(k*abs(z))/sinh(k*H/2) + (
            mid*sinh(k*(H/2-abs(z)))/sinh(k*H/2))
    # Sheet field from the free-space Green function, and flux by a strip integral.
    integ = quad(lambda z: (potential(-z)-potential(z))*exp(-k*z), 0, H/2)[0]
    B = -coupling*k*k*(V/H)**2*integ/2
    flux = B*quad(lambda x: 2*np.sqrt(r*r-x*x)*cos(k*x), -r, r)[0]
    circ = coupling*V/H*mid*quad(
        lambda t: k*sin(k*r*cos(t))*r*cos(t), 0, 2*pi)[0]
    phi = V/H*mid*quad(lambda t: cos(k*r*cos(t)), 0, 2*pi)[0]/(2*pi)
    got = go.mode(k, H, g, V, coupling, r, bottom, top)
    assert [x[0] for x in got] == pytest.approx([phi, circ, flux], abs=2e-13)


def test_probe_by_level_differentiation():
    p = go.Pattern(1., .012, .015, 4)
    loop = go.Loop(1.9, 2.3, -1., 3)
    def at(H=p.H, flux=.2):
        fields = go.sample(p, .8, go.SP, (.07, .19), H, 1.1, .51, -.35, loop.radius)
        return go.orbital(loop, fields, flux)
    step = 1.e-4
    for var, x, observable in [("H", p.H, "total_opening_force"), ("flux", .2, "total_current")]:
        diff = (at(**{var: x-step})["level"]-at(**{var: x+step})["level"])/(2*step)
        assert diff == pytest.approx(at()[observable], rel=2e-7)
    def change(H, flux):
        return at(H, flux)
    dI = (change(p.H+step, .2)["total_current"]-change(p.H-step, .2)["total_current"])/(2*step)
    df = (change(p.H, .2+step)["total_opening_force"]-
          change(p.H, .2-step)["total_opening_force"])/(2*step)
    assert dI == pytest.approx(df, rel=1e-6)


def test_interchange_and_reversal():
    base = go.Loop(1., 2., -1., 2)
    def probe(V=.12, h1=.02, h2=.03, s=.2):
        return np.array(go.mode(.7, .9, 0., V, s, base.radius, h1, h2))
    fields = probe()
    for flip in (probe(-.12), probe(h1=.03, h2=.02)):
        assert flip[2] == pytest.approx(fields[2])
        assert flip[:2] == pytest.approx(-fields[:2])
    assert probe(h1=.03)[1, 0] == 0
    assert probe(h1=-.03)[2, 0] == 0
    opposite = replace(base, winding=-base.winding)
    for key in ("reference_current", "total_current", "moment_change"):
        assert go.orbital(base, fields)[key] == pytest.approx(-go.orbital(opposite, probe(s=-.2))[key])
    assert go.orbital(base, fields)["level"] == go.orbital(opposite, probe(s=-.2))["level"]
    assert go.orbital(base, fields)["total_opening_force"] == go.orbital(
        opposite, probe(s=-.2))["total_opening_force"]
    assert go.orbital(replace(base, mass=0), fields)["current_from_flux"] == 0


def test_uniform_centers_cancel_first_order():
    pattern = go.Pattern(.9, .03, -.013, 3)
    mean = np.mean([go.sample(pattern, .7, go.AB, (i/11, j/11), pattern.H, .8, .2, -.2, 2.)
                    for i in range(11) for j in range(11)], axis=0)
    assert mean == pytest.approx(np.zeros((3, 2)), abs=1e-15)
    with pytest.raises(ValueError):
        go.Loop(2., 1., -1., 0)
