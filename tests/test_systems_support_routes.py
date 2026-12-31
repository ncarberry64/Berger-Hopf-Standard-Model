import json
from pathlib import Path

import numpy as np
import pytest
from scipy.special import roots_legendre

from bhsm.systems import support_routes as route


def saved(name):
    return json.loads((Path(__file__).resolve().parents[1]/"artifacts"/"systems"/
                       (name+".json")).read_text(encoding="utf8"))


def field(x, y, cuts, p, c):
    # Roots on the downstream half plane, continued by reflection in x.
    t = -1j*np.sinh(route.K*(x+1j*y))
    denom = np.prod([np.sqrt(t-z) for z in np.sin(route.K*cuts)], axis=0)
    return (t*t+p*t+c)/denom


def test_saved_and_budget():
    data = route.audit(saved("axial_response"), saved("spikes"))
    assert data["positive_offset"]["moment"] == pytest.approx(.0606123539)
    assert data["positive_offset"]["upper"] == data["negative_offset"]["lower"]
    assert data["mirror_current_moment"] == 0
    assert not data["physical_prediction"] and not data["calibration_known"]
    for row in data["two_layers"].values():
        assert row[-1]["minimum_mobility"] == pytest.approx(.53076197)
        assert row[-1]["threshold_fraction"] == pytest.approx(.5980815955)


@pytest.mark.parametrize("h,amplitude", [(.125, 0.), (0., 1.), (0., -.25)])
def test_independent_volume_integrals(h, amplitude):
    # Direct integration of j over a half strip. Split y at the singular ends
    # and cluster in x at the cut. Exponential tails are negligible at 26.
    xg, wg = roots_legendre(96)
    r, w = (xg+1)/2, wg/2
    x = np.r_[r**4, 1+25*r]
    dx = np.r_[4*r**3*w, 25*w]
    cuts = np.array([-.625, -.25, .25, .625])+h
    row = route.displaced(h)
    p, c = row["linear"]-amplitude, row["constant"]
    moment = energy = flux_difference = 0.
    for bottom, top in zip(np.r_[-1., cuts], np.r_[cuts, 1.]):
        y = bottom+(top-bottom)*np.sin(route.K*r)**2
        dy = (top-bottom)*w*route.K*np.sin(2*route.K*r)
        velocity = field(x[:, None], y, cuts, p, c)
        angular = -x[:, None]*velocity.imag-y*(velocity.real-1)
        moment += 2*dx@angular@dy
        energy += dx@(abs(velocity)**2-1)@dy
        flux_difference += 2*dx@(velocity.real-1)@dy
    extra = route.coefficients()
    assert abs(flux_difference) < 2.e-10
    assert abs(moment-row["moment"]-amplitude*extra["moment"]) < 2.e-10
    assert abs(energy-row["energy"]-amplitude**2*extra["energy"]) < 1.e-7


@pytest.mark.parametrize("h", [-.125, .125])
def test_period_and_torque(h):
    row = route.displaced(h)
    p, c = row["linear"], row["constant"]
    cuts = np.array([-.625, -.25, .25, .625])+h
    t, w = roots_legendre(96)
    for lo, hi in zip(cuts[::2], cuts[1::2]):
        y = lo+(hi-lo)*np.sin((t+1)*route.K/2)**2
        dy = (hi-lo)*route.K*np.sin(route.K*(t+1))*w/2
        v = field(0., y, cuts, p, c)
        assert np.max(abs(v.real)) < 1.e-9
        # Evaluate with a definite downstream trace in case of signed zero.
        v = field(1.e-15, y, cuts, p, c)
        assert abs(2*dy@v.imag) < 1.e-8
    x = .375
    v = field(x, t, cuts, p, c)
    flux = w@(x*v.real*v.imag+.5*t*(v.real**2-v.imag**2))
    _, from_walls = route._walls(np.sin(route.K*cuts), p, c, 128, start=x)
    assert flux == pytest.approx(from_walls, abs=2.e-11)
    assert flux*h < 0
    rev = field(-x, t, cuts, p, c)
    np.testing.assert_allclose(rev, v.conj(), atol=1.e-12)


def test_spatial_sensitivity():
    eps = 2.e-4
    pos, neg = route.displaced(eps), route.displaced(-eps)
    shift = route.susceptibility()
    assert shift["slope"] == pytest.approx((pos["moment"]-neg["moment"])/(2*eps), rel=5.e-8)
    assert shift["curvature"] == pytest.approx(
        (pos["energy"]+neg["energy"]-2*route.displaced(0.)["energy"])/eps**2, rel=1.e-5)
    de = (route.displaced(.125+eps)["energy"]-route.displaced(.125-eps)["energy"])/(2*eps)
    assert de == pytest.approx(route.displaced(.125)["derivative"], rel=1.e-6)
    for a, b in [(0., .5), (.3, .3), (.7, 1.)]:
        with pytest.raises(ValueError):
            route.displaced(0., a, b)
