"""Independent contour, flux, work and placement checks for two ideal screens."""
import json
from math import cos, log, pi

import numpy as np
import pytest
from scipy.integrate import quad

from bhsm.systems import spike_flow as sf


def test_limits_and_signed_flux():
    aa = sf.audit()
    json.dumps(aa, allow_nan=False)
    assert not aa["physical_prediction"] and not aa["physical_pressure_derived"]
    empty = sf.solve(.625, .625)
    assert empty["through_share"] == .625 and empty["excess_energy"] == 0
    assert sf.velocity(.2j, .625, .625, empty["C"]) == 1
    block = sf.solve(0., .625)
    assert block["through"] == 0 and block["inner_tip"] is None
    assert block["excess_energy"] == pytest.approx(-2*log(cos(sf.K*.625))/sf.K)
    pos, neg = sf.solve(.25, .625), sf.solve(.25, .625, -2.)
    for key in ("through", "around"):
        assert neg[key] == pytest.approx(-2*pos[key])
    for key in ("excess_energy", "inner_tip", "outer_tip"):
        assert neg[key] == pytest.approx(4*pos[key])
    assert sf.solve(.25, .625, 0)["through_share"] is None
    with pytest.raises(ValueError):
        sf.solve(.4, .3)


def test_actual_cut_fluxes_walls_and_period():
    a, b = .25, .625
    row = sf.solve(a, b)
    def w(z):
        return sf.velocity(z, a, b, row["C"])
    assert abs(w(10+.3j)-1) < 1.e-12
    assert abs(w(-10+.3j)-1) < 1.e-12
    assert max(abs(w(x+1j).imag) for x in (-1., -.1, .3, 1.)) < 1.e-12
    assert max(abs(w(x+.3j).real) for x in (1.e-10, -1.e-10)) < 1.e-8
    assert abs(w(1.e-9+.3j).imag+w(-1.e-9+.3j).imag) < 1.e-10
    # Direct integration in y, independent of the solver's root substitutions.
    for lo, hi, name in [(0., a, "through"), (b, 1., "around")]:
        flux = 2*quad(lambda y: w(1j*y).real, lo, hi)[0]
        assert flux == pytest.approx(row[name], abs=1.e-9)
    assert quad(lambda x: w(x+1j).real-1., 0., 12.)[0]*2 == pytest.approx(row["excess_energy"])
    # Circulation on a closed rectangle enclosing one slit.
    pts = [-.25+.1j, .25+.1j, .25+.8j, -.25+.8j, -.25+.1j]
    def line(p, q):
        return quad(lambda t: ((q-p)*w(p+t*(q-p))).real, 0., 1.)[0]
    assert abs(sum(line(p, q) for p, q in zip(pts, pts[1:]))) < 1.e-11


def test_tip_work_against_local_stress_and_level_curves():
    data = sf.audit()
    row = data["by_gap"]["quarter"]
    # Integrate the configurational stress around a small circle at the inner tip.
    radius = .009
    theta = (np.arange(128)+.5)*2*pi/128
    n = np.exp(1j*theta)
    w = sf.velocity(.25j+radius*n, .25, .625, row["C"])
    dot = (w*n).real
    traction_y = .5*abs(w)**2*n.imag+w.imag*dot
    assert 2*(2*pi*radius)*traction_y.mean() == pytest.approx(data["work"]["energy_da"], abs=1.e-8)
    contours = data["quarter_contours"]
    assert contours[-1]["min_radius_ratio"] > .989
    assert contours[-1]["max_radius_ratio"] < 1.011
    assert all(row["max_relative_level_error"] < 1.e-10 for row in contours)
    assert all(r["min_radius_ratio"] < s["min_radius_ratio"] and
               r["max_radius_ratio"] > s["max_radius_ratio"]
               for r, s in zip(contours, contours[1:]))


@pytest.mark.parametrize("length", [.125, .25, .5, .75])
def test_placement_second_variation(length):
    a, b = (1-length)/2, (1+length)/2
    h = .0002
    minus, mid, plus = [sf.solve(a+t, b+t) for t in (-h, 0., h)]
    assert mid["through_share"] == pytest.approx(.5)
    assert minus["through_share"]+plus["through_share"] == pytest.approx(1)
    curvature = (plus["excess_energy"]-2*mid["excess_energy"]+minus["excess_energy"])/h**2
    assert curvature > 0
    assert curvature == pytest.approx(sf.curvature(length), rel=3.e-5)
