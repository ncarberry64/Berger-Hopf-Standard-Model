"""Shape and flux tests for optically supported angular regions."""
import json
from pathlib import Path

import numpy as np
import pytest
from scipy.integrate import quad

from bhsm.systems import binding_contact as contact, binding_cuts as bc


@pytest.fixture(scope="module")
def beta():
    raw = Path(__file__).resolve().parents[1]/"artifacts"/"systems"/"electron.json"
    mu, coupling = contact.constants(json.loads(raw.read_bytes()))
    return mu/coupling


def metric(y, cap):
    if cap:
        return (2*np.sin(bc.coordinate(y, cap))**2/np.pi)**2
    return 4*y*(1-y)


@pytest.mark.parametrize("cap", [True, False])
def test_primitive_and_metric_majorant(cap):
    maximum = 4/np.pi**2 if cap else 1.
    for y in np.linspace(.02, .98, 31):
        assert abs(bc.volume(bc.coordinate(y, cap), cap)-y) < 1.e-11
        assert metric(y, cap) <= maximum*4*y*(1-y)+1.e-13
        h = 1.e-6
        for d in (.14, .54, .85):
            diff = [bc.primitive(bc.coordinate(y+i*h, cap), d, cap) for i in [-1, 1]]
            assert abs((diff[1]-diff[0])/(2*h)*metric(y, cap)-(y-d)) < 1.e-8


@pytest.mark.parametrize("cap, charge, location", [(True, .45375222, .6719422),
                                                   (False, .63791502, .7731384)])
def test_optimum_and_jensen(beta, cap, charge, location):
    q, a, lo, hi, h = bc.threshold(beta, cap)
    assert abs(q-charge) < 1.e-7 and abs(a-location) < 2.e-6
    assert abs(h-quad(lambda y: (y-lo)/metric(y, cap), lo, a)[0]) < 1.e-10
    end = h-quad(lambda y: (hi-y)/metric(y, cap), a, hi)[0]
    if cap:
        assert hi < 1. and abs(end) < 1.e-10
    else:
        assert hi == 1. and end > 0.
    assert all(bc.cost(q, t, cap) > beta**3-1.e-10 for t in np.linspace(q, .999, 61))
    test = bc.comparison(beta, cap)
    assert q < test["jensen_ceiling"] < test["coarse_ceiling"] < .8


@pytest.mark.parametrize("cap", [True, False])
def test_ordinary_bounded_return_converges(cap):
    # Reference outside [l,r], with a narrow rectangular return immediately after the cut.
    a, q = .55, .32
    lo, hi, h = bc.envelope(q, a, cap)
    target = bc.cost(q, a, cap)
    def interval(u, v):
        return quad(lambda y: v(y)**3, *u, epsabs=1.e-12)[0]

    def left(y):
        return quad(lambda s: (s-lo)/metric(s, cap), lo, y)[0]
    cost_left = interval((lo, a), left)
    errors = []
    for width in (.03, .003, .0003):
        d = a+width
        def moving(y):
            return h+quad(lambda s: (s-lo-(hi-lo)*(s-a)/width)/metric(s, cap), a, y)[0]

        at_d = moving(d)
        def after(y):
            return at_d+quad(lambda s: (s-hi)/metric(s, cap), d, y)[0]

        cost = cost_left+interval((a, d), moving)+interval((d, hi), after)+(1-hi)*after(hi)**3
        errors.append(cost-target)
    assert 0 < errors[2] < .15*errors[1] < .03*errors[0]
