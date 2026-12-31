"""Use direct uneliminated material labels and an arbitrarily moving storage test."""
from math import pi

import numpy as np
import pytest
from scipy.integrate import quad
from scipy.special import roots_legendre

from bhsm.systems.parent_work import integral, response_kernel, trial_work


def direct(y, normal):
    t, w = roots_legendre(100)
    x, w = (1+t)*pi/4, w*pi/4
    radial = lambda s: np.exp(normal*np.cos(s)**2)*np.cos(s)**2
    Z = quad(radial, 0, pi/2)[0]
    F = np.array([quad(radial, 0, j)[0]/Z for j in x])
    P = radial(x)/Z*15/8*(1-F**2)**2
    return w@(P*np.exp(-y*np.cos(x)**2)/np.cos(x))


def test_direct_matter_pressure_and_normalized_work():
    h = .00002
    baseline = direct(0, 0)
    for y in (-.12, 0, .18):
        total, material = trial_work(y)
        slope = -(direct(y, h)-direct(y, -h))/(2*h*baseline)
        assert material == pytest.approx(slope, abs=2.e-10)
        # Integrate the normal equation before weighting the answer.
        def pressure(x):
            def load(t):
                F = (2*t+np.sin(2*t))/pi
                return (15/(2*pi)*np.sin(t)*(1-F**2)**2*np.exp(-y*np.cos(t)**2)
                        *(1+2*y*np.cos(t)**2)/baseline)
            return quad(load, x, pi/2)[0]
        assert total == pytest.approx(quad(lambda x: pressure(x)*np.cos(x)**2, 0, pi/2)[0])


def test_mixed_reaction_from_independent_perturbations():
    h = .0001
    a, b = trial_work(h), trial_work(-h)
    assert (a[0]-a[1]-b[0]+b[1])/(2*h) == pytest.approx(integral(response_kernel), abs=5.e-10)
    assert min(response_kernel(x) for x in np.linspace(.01, 1.48, 40)) > 0


def test_storage_sign_for_independent_velocity_profile():
    # Manufacture a periodic M with zero flux at the median and pole.
    for t in (.17, .4, .86):
        def mt(x):
            return np.sin(x)*np.cos(x)**4*2*pi*np.cos(2*pi*t)
        def ang(x):
            return np.cos(x)**7*(1+.4*np.sin(2*pi*t))
        def pressure(x):
            return quad(lambda y: mt(y)+np.tan(y)*ang(y), x, pi/2)[0]
        # P' = -Mdot - tan(x) Pi(x)
        probe = integral(lambda x: x*mt(x))
        assert integral(pressure)-integral(lambda x: x*ang(x)*np.tan(x)) == pytest.approx(probe)
