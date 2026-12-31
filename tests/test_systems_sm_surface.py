"""Spatial contrast, meridian impulse, pressure and recovery at fixed saved data."""
import json

import numpy as np
import pytest
from scipy.integrate import solve_ivp

from bhsm.systems import sm_surface_arc as arc
from bhsm.systems import sm_surface_face as face
from bhsm.systems import sm_surface_response as response
from bhsm.systems import sm_surface_shape as shape
from bhsm.systems.equilibrium_memory import parts
from bhsm.systems.organize_flow import environment
from scripts import bhsm_sm_surface as driver


def data(name):
    return json.loads((driver.ROOT/"artifacts"/"systems"/(name+".json")).read_bytes())


@pytest.fixture(scope="module")
def results():
    return data("sm_surface")["results"]


@pytest.fixture(scope="module")
def coeff(results):
    flux = results["flux"]["cases"]["fine"]
    d = np.zeros(max(flux["odd_degrees"])+1)
    d[flux["odd_degrees"]] = flux["source"]
    return d


@pytest.fixture(scope="module")
def release():
    return environment(data("electron"), 5, 7, 10), data("equilibrium_history")["cases"]["fine"]["restart"]


def test_arc_operator(results):
    assert abs(arc.concentration(2, np.pi/2)-(.5+1/np.pi)) < 1.e-13
    a = results["arc"]
    assert [r["count"] for r in a["required_consecutive_frequencies"]] == [8, 6, 4, 3]
    for test in a["required_consecutive_frequencies"]:
        assert test["previous"] < a["target"] < test["allowed"]


def test_real_sidebands_balance():
    y = np.linspace(.001, .999, 99)
    waves, sq = arc.carrier(y, 8, .5)
    amps = np.hstack([waves[:, :0:-1], waves])
    assert max(abs(amps**2@np.arange(-8, 9))) < 1.e-13
    assert max(abs(np.sum(amps**2, axis=1)-1)) < 1.e-13
    for amp, row in zip(amps, sq):
        np.testing.assert_allclose(np.convolve(amp, amp)[16:], row, atol=1.e-13)


def test_endpoint_geometry(coeff, results):
    assert arc.positive_half(coeff) > 1.4
    assert abs(arc.cap(coeff, np.pi/2, 8, 0.)) < 1.e-10
    table = results["flux"]["cases"]["fine"]
    np.testing.assert_allclose(table["ball_charge"][1:4], results["arc"]["unmodified"][:3], atol=3.e-9)
    assert abs(arc.cap(coeff, np.pi/3, 8, .5)-.823902913) < 1.e-8
    assert all(.77 < v["hemisphere_power_8"] < .78 for v in results["arc"]["snapshot"].values())


def test_direct_hemisphere(coeff):
    from scipy.special import roots_legendre
    t, w = roots_legendre(100)
    r = (t+1)/2
    y = r*r
    rho = np.polynomial.legendre.legval(2*y-1, coeff)
    def weight(angles):
        return (1+.5*((2*y-1)*r)[:, None]*np.cos(angles))**16@w
    frac = .5*weight(t*np.pi/2)/weight(t*np.pi)
    assert abs((w*r)@(rho*frac)-arc.cap(coeff, np.pi/2, 8, .5)) < 2.e-10


def test_energy_cost_is_even(coeff, results):
    left = arc.energies(coeff, 1., 8, -.5, 30, 130)
    right = arc.energies(coeff, 1., 8, .5, 55, 180)
    assert 0 < left[0] <= right[0]+1.e-11 <= sum(left[:2])+2.e-11
    assert arc.energies(coeff, 1., 8, 0.)[0] < 1.e-24
    for r in results["arc"]["trials"]:
        assert 0 < r["additional_gauss"] < .004
        assert r["change_under_refinement"] < 1.e-11


def test_meridian_rotation_and_cancellation(release):
    layer, restart = release
    state = np.array(restart["state"])
    before = face.probe(layer, restart, 64)
    delta = .743
    pos = parts(layer, state)[3]
    pos[0] += delta*layer.loop.scale
    trial = face.probe(layer, dict(restart, state=state), 64)
    assert np.max(abs(trial-before*np.exp(1j*delta))) < 1.e-13
    pos[0] += (np.pi-delta)*layer.loop.scale
    assert np.max(abs(face.probe(layer, dict(restart, state=state), 64)+before)) < 1.e-13
    pos[1:] = 0.
    zero = face.record(layer, dict(restart, state=state))
    assert zero["inward_fraction"] < 1.e-12


def test_odd_advective_probe(coeff, results):
    ref = results["face"]["endpoints"]["fine"]
    # A unit derivative of F^2 is twice the infinitesimal convergence profile.
    step = 1.e-5
    plus, minus = [arc.cap(coeff, np.pi/2, 1, x) for x in (step, -step)]
    assert abs((plus-minus)/(4*step)-ref["hemisphere_slope"]) < 1.e-8
    assert .00010 < ref["inward_fraction"] < .00011
    assert ref["cosine_work"] < 0 and ref["inward_sine_work"] < 0


def test_flat_radius_and_modes():
    for c, f, tension, p in [(1., 2., .5, 0.), (.4, .1, .2, 2.), (.3, 0., 1., 1.)]:
        r = response.radius(c, f, tension, p)
        u = p*r/tension
        w = f/(4*np.pi*tension*r**3)
        row = response.local(0., u, w)
        assert abs(row["electric"]-c/(4*np.pi*tension*r**3)) < 1.e-8
        assert abs(row["radial"]-6-4*u) < 1.e-7
        assert abs(row["quadrupole"]-2*(w-u)) < 1.e-8


def test_curved_radius_and_center():
    for x in (.01, .4, 1.):
        s, c = np.sin(x), np.cos(x)
        assert abs(response.volume_ratio(x)-2*s**3/(x-c*s)) < 1.e-9
        for w in (0., .25, .75):
            row = response.local(x, .25, w)
            assert row["radial"] > 0 and row["relative_center"] < 0
            assert (row["quadrupole"] > 0.) == (.25-w < shape.pressure_cap(x))


def test_feedback_boundaries():
    for rate in (.1, 1., 10.):
        for slope in (-1., 0., 2., 7., 8.):
            r = response.feedback(7., 1., rate, slope)
            assert r["stable"] == (slope == 2.)
            if slope in (0., 7.):
                assert abs(r["largest_real_part"]) < 1.e-9
            else:
                assert r["stable"] == (r["largest_real_part"] < 0.)


def test_recovery_work():
    def rhs(t, x):
        u, v, h, heat = x
        return v, -7*u+.75*h, 4*u-h, .75/4*(h-4*u)**2
    sol = solve_ivp(rhs, (0., 40.), [.1, 0., 0., 0.], rtol=1.e-10, atol=1.e-12)
    u, v, h, heat = sol.y
    energy = (v*v+4*u*u+.75/4*(h-4*u)**2)/2
    assert sol.success and max(abs(energy+heat-energy[0])) < 1.e-10
    assert energy[-1] < 1.e-5*energy[0]


def test_branches_remain_distinct(results):
    assert not results["arc"]["self_generated"] and not results["response"]["source_law_derived"]
    assert not results["face"]["source_transferred_to_charged_state"]
    assert not results["labels"]["geometry_selects_block"]
    for row in results.values():
        assert not row["physical_prediction"]
    main = data("sm_surface")
    assert not main["sm_derived"] and not main["encapsulation_proved"]
    assert not main["formal_promotion"] and not main["FULL_BHSM_COMPLETE"]
