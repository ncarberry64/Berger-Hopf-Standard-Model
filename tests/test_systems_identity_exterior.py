"""Independent exterior traces, magnetic storage and compensated patch tests."""
import json
from pathlib import Path

import numpy as np
import pytest
from scipy.special import roots_legendre

from bhsm.systems.identity_exterior import audit, boundary, limits, weight


def integrate(a, f):
    x, w = roots_legendre(64)
    return .5*(1-a)*(w@f(a+.5*(1-a)*(1+x)))


@pytest.mark.parametrize("a", [.1, .4, .5, .6, .93])
def test_exterior_field_with_arbitrary_harmonic_interior_background(a):
    # -Delta applied to sqrt(y)*(1+c*y)*exp(i phi), plus a source-free
    # interior potential from compensation on the far side of the cut.
    c, background = .8-.4j, -3+7j
    u, du = weight(a)
    v = np.sqrt(a)*(1+c*a)+background*u
    dv = .5/np.sqrt(a)+1.5*c*np.sqrt(a)+background*du
    charge = integrate(a, lambda y: weight(y)[0]*np.sqrt(y)*(3+c*(15*y-8)))
    assert abs(boundary(a, -dv, -1j*v)-charge) < 2.e-13


@pytest.mark.parametrize("t", [0., .75])
def test_moving_trace_and_stored_magnetic_moment(t):
    # The mode of the vector potential is (1+t)*g(y) dphi.
    def g(y):
        return y**1.5*(y-.5)**2

    def dg(y):
        return np.sqrt(y)*(y-.5)*(3.5*y-.75)

    def stored(s):
        def integrand(y):
            return 4*y*(1-y)*weight(y)[1]*(1+s)*dg(y)
        return integrate(.5+.17*s, integrand)

    a, dt = .5+.17*t, 1.e-5
    trace = boundary(a, 0., -g(a), .17, (1+t)*dg(a))
    derivative = (stored(t+dt)-stored(t-dt))/(2*dt)
    charge = integrate(a, lambda y: -1j*weight(y)[0]*g(y)/y)
    if t == 0:
        assert trace == 0 and abs(charge) > .01
    else:
        assert abs(trace-boundary(a, 0., -g(a))) > .01
    assert abs(trace+1j*derivative-charge) < 2.e-10


def test_compensation_bound_sharp_as_measures_at_arc_edges_and_cut():
    # P=G. Concentrate the arc at its two edges on the core. Put the
    # positive remainder opposite, and the compensator aligned, just inside a.
    a, q, norm, theta = .4, .82, 1.07, np.pi/3
    result = limits(a, q, norm, theta)
    edges = np.mean(np.exp(1j*np.array([-theta, theta])))
    u = weight(a+1.e-11)[0]

    def moment(fraction):
        return norm*(fraction*edges-(1-fraction)*u)-(norm-q)*u

    assert abs(moment(1.)-result["full_arc_lower"]) < 1.e-8
    assert abs(moment(result["null_arc_fraction_upper"])) < 1.e-8
    assert limits(a, .1, norm, theta)["null_arc_fraction_upper"] == 1.


def test_longitudinal_rms_by_direct_angular_average():
    # Construct real traces saturating the Cauchy step alone.
    a = .4
    u, du = weight(a)
    A = 4*a*(1-a)
    result = limits(a, .82, 1.07, np.pi/3)
    target = result["full_arc_lower"]
    ey, ephi = -u, 1j*A*a*du
    scale = target/boundary(a, ey, ephi)
    phase = np.exp(2j*np.pi*np.arange(64)/64)
    normal = 2*np.sqrt(A)*(phase*scale*ey).real
    tangent = 2*(phase*scale*ephi).real/np.sqrt(a)
    rms = np.sqrt(np.mean(normal**2+tangent**2))
    assert abs(rms-result["longitudinal_first_rms_over_coupling_lower"]) < 1.e-8


def test_all_archived_cuts():
    folder = Path(__file__).resolve().parents[1]/"artifacts/systems"

    def read(name):
        return json.loads((folder/(name+".json")).read_bytes())

    archives = {1174: read("parent_patterns_history"), 1430: read("sustained_motion_history")}
    result = audit(read("electron"), archives)
    assert result["inherited_first_mode_by_symmetry"] == 0
    assert not result["physical_prediction"] and not result["encapsulation_proved"]
    for turn, lower, cap in [("1174", .251, .82246), ("1430", .374, .76942)]:
        for data in result["cases"][turn].values():
            assert [x["cut"] for x in data["tubes"]] == [.4, .5, .6]
            assert abs(data["tubes"][1]["null_arc_fraction_upper"]-cap) < 1.e-5
            for tube in data["tubes"]:
                assert tube["full_arc_lower"] > lower
                assert (tube["full_arc_null_min_compensation_ratio"]
                        > tube["available_compensation_ratio_upper"])
