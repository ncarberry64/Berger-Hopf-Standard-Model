"""Independent checks of the formation bounds in optical energy units."""
import json
from pathlib import Path

import numpy as np
import pytest
from scipy.special import roots_legendre

from bhsm.systems import formation_inventory as fi


def data(name):
    p = Path(__file__).resolve().parents[1]/"artifacts"/"systems"/(name+".json")
    return json.loads(p.read_bytes())


def test_launch_series_bound_on_the_full_orbit_diamond():
    t, w = roots_legendre(36)
    x, y = (t[:, None]+t)/2, (t[:, None]-t)/2
    for key in ("matched", "rigid"):
        c = data("formation_flow")["results"]["contact"][key]
        bath, d, b = c["bath"], c["first"], c["second"]
        direct = w@((1+(b*y-d*x)/bath)**.75)@w/4
        floor = fi.launch_floor(bath, d, b)
        assert 0 < direct-floor < 1.e-8
    with pytest.raises(ValueError):
        fi.launch_floor(0., 0., 0.)


def test_sky_that_saturates_the_pressure_bound():
    t, w = roots_legendre(96)
    for p in (.36264182, .46598207):
        q, bound = fi.directional_ceiling(p)
        intensity = (1-q*t*t)**-4
        intensity /= .5*w@intensity
        assert abs(.5*w@(intensity*t*t)-p) < 1.e-12
        assert abs(.5*w@(intensity**.75)-bound) < 1.e-12


def test_normalized_moment_measure():
    # An isotropic unit intensity must give 1 in energy and 1/3 in either longitude.
    row = {"coefficients": {"first_even": [.4], "second_even": [.6]}}
    values = fi.moments(row, {"low_even": [.4]}, 32)
    np.testing.assert_allclose(values, [1., 1/3], atol=1.e-13, rtol=0.)


def test_all_accepted_equilibria_and_equal_energy_variant():
    joint = data("joint_equilibrium")
    report = fi.audit(joint, data("circulation"), data("formation_flow"))
    assert not report["general_formation_excluded"] and not report["physical_prediction"]
    assert 1.4862 < report["smooth_weighted_energy"] < 1.4864
    pairs = {(r["load"], k) for r in report["cases"] for k in r["powers"]}
    assert pairs == {(r["load"], r["power"]) for r in joint["results"]["scale"]["cases"]}
    for key, launch in report["launches"].items():
        assert launch["weighted_energy_floor"] > 1.49997
        assert launch["smooth_inventory_ceiling"] < launch["normalized_floor"]
        for r, need in zip(report["cases"], [1.0231, 1.00116], strict=True):
            assert r["moment_spread"] < 1.e-11
            assert need < r[key]["minimum_energy_ratio"] < need+.00001
            assert r["normalized_ceiling"] < r[key]["matched_energy_launch_floor"]


def test_equal_energy_directional_cap():
    u, w = roots_legendre(48)
    t, floor = .01, .999983
    integral = w@((1-t*u*u)**-3)/2
    cap = (1-(floor**4/integral)**(1/3))/t
    assert 1/3 < cap < .3374
    for row in data("evolving_flow")["results"]["inventory"]["cases"]:
        assert row["pressure_fraction"] > cap
        for key in ("rigid", "matched"):
            assert row[key]["matched_energy_launch_floor"] > floor


def test_smooth_direction_estimate_and_conservative_cut():
    from scipy.interpolate import CubicSpline

    streams = data("circulation")["results"]["streams"]
    s = fi.smooth_witness(streams)
    samples = np.array(streams["samples"])
    idx = streams["sample_columns"].index
    y = samples[:, idx("y")]
    density = samples[:, idx("phase_one_momentum_covariant")]
    # Use rounded coordinates and an independent local interpolant.
    value = CubicSpline(y, density*y).integrate(0., 1.)
    assert abs(value-s["weighted_moment_estimates"][-1]) < 1.e-5
    assert value > s["moment_cut"] and not s["certified_moment"]
    u, weights = roots_legendre(32)
    t = s["witness"]
    amplitude = np.sqrt((1+3*u*u)/4)
    integral = weights@((1-t*np.outer(amplitude, u))**-3)@weights/4
    assert integral < (1+(1-t*t)**-2)/2
    assert s["estimated_ceiling"] < s["conditional_ceiling"] < 0.999983
