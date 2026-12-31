"""Vary the folded action directly and check gain, return bounds and pressure signs."""
from math import pi

from flint import arb, ctx
import numpy as np
import pytest
from scipy.special import roots_legendre

from bhsm.systems import closure_motion as study

x, w = roots_legendre(160)
x = pi*(x+1)/4
w *= pi/4
c, s = np.cos(x), np.sin(x)
F = 2*(x+c*s)/pi
L = 1-F*F
P = 15/(2*pi)*c**2*L**2
ZETA = w@(P/c)
E0 = w@(L*c)


def metric(a, q, R):
    y = np.arctan2(np.exp(a)*s, c)
    angular = R*c*np.exp(q*c*c)
    charge_weight = P/(R*np.cos(y)*np.exp(q*np.cos(y)**2))
    radius = 1/(w@charge_weight)
    electric = L*angular*R**6/radius
    magnetic = L/ angular*R**6*radius
    weight = w*charge_weight*radius
    return (ZETA*radius, w@electric/(ZETA*E0), w@magnetic/(ZETA*E0),
            weight@np.cos(y)**2, (w*electric)@(c*c)/(w@electric),
            (w*magnetic)@(c*c)/(w@magnetic))


@pytest.mark.parametrize("a,q", [(0., 0.), (-.08, -.31), (-.2, -.55)])
def test_two_weights_and_fixed_displacement_work(a, q):
    R = 1.005
    r, E, B, tm, te, tb = metric(a, q, R)
    with ctx.workprec(112):
        e, h, u, v = study.angular_moments(arb(str(q)))
    np.testing.assert_allclose([E, B, te, tb],
                               [R**7*float(e)/(r*E0), R**5*r*float(h)/(ZETA**2*E0),
                                float(u), float(v)], rtol=2.e-12)
    assert .893 < tm <= 1. and .818 < te < .839 and .758 < tb < .790
    def variation(taper):
        rad, e, b = metric(a, taper, R)[:3]
        return (1.3/e+.7*b)/rad
    step = 1.e-5
    work = -(variation(q+step)-variation(q-step))/(2*step)
    assert work == pytest.approx((1.3/E*te+.7*B*tb)/r, abs=3.e-9)


def test_noncoincident_motion_and_electric_magnetic_growth():
    _, E, B, *_ = metric(0., 0., 1.)
    assert E == pytest.approx(1.) and 1.16986 < B/E < 1.16987
    t = np.linspace(0., pi, 801)
    a = -.2*np.sin(t-.5*np.sin(t))**2
    q = -.55*np.sin(t+.5*np.sin(t))**2
    R = 1+np.sin(2*t)**2/128
    r, e, b = np.array([metric(*args)[:3] for args in zip(a, q, R)]).T
    assert e.min() > .93 and e.max() < 1.17
    v = np.maximum.reduce((np.zeros(len(t)-1), -np.diff(np.log(e)), .5*np.diff(np.log(b/e))))
    assert np.exp(v.sum()) < 1.30 and np.sum(abs(np.diff(np.log(r)))) < 1.175


def test_coefficient_domains_distinct():
    study.radius_transfer()
    study.kinetic_projection()
    for deep, pair in ((False, False), (True, False), (True, True)):
        row = study.response(deep=deep, two_weights=pair)
        assert not row["charge_pattern_returns"] and not row["winding_decided_by_this_bound"]
    with pytest.raises(ValueError):
        study.response(deep=False, two_weights=True)
