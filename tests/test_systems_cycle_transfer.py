"""Local conservation through a whole variable-width motion on a fixed parent."""
from flint import arb, ctx
import numpy as np
import pytest
from scipy.special import roots_legendre

from bhsm.systems import cycle_width
from bhsm.systems.flow_normal import spread

nodes, weights = roots_legendre(72)


def tail(cut):
    half = (np.pi/2-cut)/2
    return cut+(nodes+1)*half, weights*half


def density(y, a):
    # Differentiate the inverse map at the destination.
    d = np.exp(-a)
    x = np.arctan2(d*np.sin(y), np.cos(y))
    jac = d/(np.cos(y)**2+(d*np.sin(y))**2)
    F = (2*x+np.sin(2*x))/np.pi
    return 15/(2*np.pi)*jac*np.cos(x)**2*(1-F**2)**2


@pytest.mark.parametrize("a", [-.2, -.182, -.08, 0])
def test_first_moment_from_destination_density(a):
    y, w = tail(0.)
    beta = density(y, a)/np.cos(y)
    actual = w@(beta*y*np.tan(y))/(w@beta)
    with ctx.workprec(110):
        d = arb(a).exp()
        m = cycle_width.moments(d)
        W, N = cycle_width.pressure(d, m["zeta"])
    assert actual == pytest.approx(float(W), abs=1e-13)
    assert spread(a)[0] == pytest.approx(float(N), abs=1.e-13)
    assert actual-2*spread(a)[0]*float(m["ratio"]) > .0027


def state(t):
    return .091*(np.cos(t)-1), -.091*np.sin(t), -.091*np.cos(t)


def momentum(t, cut):
    y, w = tail(cut)
    a, speed, _ = state(t)
    return speed*w@(np.cos(y)*np.sin(y)*density(y, a))


def pressure(t, cut):
    # R_p = E0 = 1. Time-dependent positive trace.
    a, v, acc = state(t)
    x, wt = tail(0.)
    Z = wt@(density(x, a)/np.cos(x))
    y, w = tail(cut)
    P, velocity = density(y, a), np.cos(y)*np.sin(y)
    angular = (1+.4*np.sin(t))*w@(P*np.tan(y)/np.cos(y))/Z
    inertial = w@(P*velocity*(acc+v*v*np.cos(2*y)))
    swept = (v*np.sin(cut)*np.cos(cut))**2*density(cut, a)
    return angular+inertial+swept, angular, swept


@pytest.mark.parametrize("cut", [.05, .45, 1.1])
def test_pressure_transmission_over_period(cut):
    step = 1.e-5
    averages = []
    for t in np.pi*(nodes+1):
        p, angular, swept = pressure(t, cut)
        fixed = (momentum(t+step, cut)-momentum(t-step, cut))/(2*step)
        assert p-angular == pytest.approx(fixed, abs=1e-10)
        a = state(t)[0]
        def moving(time):
            y = np.arctan(np.exp(state(time)[0]-a)*np.tan(cut))
            return momentum(time, y)
        rate = (moving(t+step)-moving(t-step))/(2*step)
        assert p-swept-angular == pytest.approx(rate, abs=1e-10)
        averages.append(p-angular)
    assert abs(weights@averages) < 1e-13
    assert abs(pressure(np.pi, cut)[0]-pressure(np.pi, cut)[1]) > 1.e-8
