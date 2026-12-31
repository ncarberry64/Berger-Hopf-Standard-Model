"""Sharp path work, independent wall integrals and conjugate controls."""
import json
from math import cosh, pi, sqrt
from pathlib import Path

import numpy as np
import pytest
from scipy.integrate import quad

from bhsm.systems import axial_response, binding_paths as bp, renewal_profile
from bhsm.systems.spike_period import response


def passive(ends):
    """Find zero periods on each cut and read energy from the upper wall."""
    t = np.sin(pi*np.asarray(ends)/2)
    n = len(t)//2
    nodes, weights = np.polynomial.legendre.leggauss(96)
    matrix = []
    for i in range(0, len(t), 2):
        a, b = t[i:i+2]
        u = a+(b-a)*np.sin((nodes+1)*pi/4)**2
        other = np.delete(t, [i, i+1])
        denominator = (1-u*u)*np.prod(abs(u[:, None]-other), axis=1)
        matrix.append((weights/np.sqrt(denominator))@np.vander(u, n+1))
    A = np.array(matrix)
    poly = np.r_[1., np.linalg.solve(A[:, 1:], -A[:, 0])]

    def integrand(x):
        y = cosh(pi*x/2)
        return np.polyval(poly, y)/sqrt(np.prod(y-t))-1
    return 2*quad(integrand, 0., 18., epsabs=2.e-12)[0], np.polyval(poly, t)


@pytest.mark.parametrize("count", [1, 2, 3, 5])
def test_distributing_obstructions(count):
    extent = .75
    centers = np.arange(1, 2*count, 2)/count-1
    ends = (centers[:, None]+extent/(2*count)*np.array([-1, 1])).ravel()
    total, p = passive(ends)
    e, g, _ = bp.envelope(count, extent)
    assert abs(total-e) < 5.e-12
    assert np.max(abs(p-bp.optimum(ends))) < 2.e-12
    assert abs(bp.force(ends, p)-count*g) < 1.e-10


@pytest.mark.parametrize("ends", [
    [-.84, -.56, .25, .71],
    [-.9, -.77, -.58, -.23, .31, .58],
    [-.84, -.79, -.43, -.31, -.09, .07, .42, .81],
])
def test_independent_wall_variation(ends):
    n = len(ends)//2
    energy, p = passive(ends)
    d = np.tile([-.5, .5], n)
    step = 1.e-5
    derivative = (passive(ends+step*d)[0]-passive(ends-step*d)[0])/(2*step)
    assert abs(derivative-bp.force(ends, p)) < 1.e-7
    e, slope, _ = bp.envelope(n, 2*d@ends)
    assert energy > e
    assert derivative > n*slope
    _, t, wt = bp.arrangement(ends)
    optimum = bp.optimum(ends)
    assert abs(wt@(p-optimum)**2+n*slope-derivative) < 1.e-7
    monic = np.polyfit(t, optimum, n)
    assert abs(monic[0]-1.) < 1.e-10
    assert np.max(abs(np.polyval(monic, t)-optimum)) < 1.e-10


def test_given_period_and_supplied_work():
    d = 1.e-5

    def value(delta):
        return bp.free_period_work(.25-delta/2, .625+delta/2, -1.)
    trial = response(.25, .625, period=-1.)
    derivative = (value(d)-value(-d))/(2*d)
    assert abs(derivative-pi*(trial["inner_tip"]+trial["outer_tip"])) < 1.e-8


def test_constant_drop_and_pressure_stiffness():
    d = 1.e-5
    threshold = bp.critical(2, .75)
    for factor in (.5, 1., 2.):
        def response_at(a):
            return np.asarray(bp.driven(2, a, factor*threshold, 1.))
        _, slope, stiff = response_at(.75)
        diff = (response_at(.75+d)-response_at(.75-d))/(2*d)
        assert np.allclose(diff[:2], [slope, stiff], atol=1.e-7)
        assert slope > 0
        assert abs(stiff) < 1.e-10 if factor == 1. else stiff*(factor-1) > 0


def test_unit_pressure_balance_and_loss_of_contrast():
    e, g, k = bp.envelope(2, .75)
    # Normalize a hypothetical path action and the test charge cost to one each.
    h = 1.e-5
    def relative_energy(d):
        return bp.envelope(2, .75+d)[0]-e-g*d
    assert relative_energy(h) > 0
    assert relative_energy(h)+(1-h)**2-1 < 0
    for scale in (.95, 1.05):
        delta = relative_energy(2*scale*h/sqrt(k))+np.cos(h)**4-1
        assert delta*(scale-1) > 0


def test_archived_inputs():
    def load(name):
        return json.loads((Path(__file__).resolve().parents[1]/"artifacts"/"systems"/
                           (name+".json")).read_bytes())
    c, r, *_ = axial_response.inputs(*map(load, ("parent_return", "mixed_flow", "slice_path", "coupled")))
    sol = renewal_profile.form(c, r, n=40, order=288, shapes=28)
    out = bp.audit(load("relaxation"), sol, load("spikes"))
    assert .791 < out["required_converted_slope_squared"] < .792
    assert 0. < out["saved_energy_above_floor"] < .001
    assert not out["physical_prediction"]
