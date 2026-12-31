"""Independent checks of local pressure, a finite-work floor and moving magnetic disks."""
import json
from pathlib import Path

import numpy as np
import pytest
from scipy.interpolate import CubicHermiteSpline
from scipy.special import eval_jacobi, roots_legendre

from bhsm.systems import forward_transfer as ft
from bhsm.systems.recirc_loop import T


@pytest.fixture(scope="module")
def inputs():
    base = Path(__file__).resolve().parents[1]/"artifacts"/"systems"
    return [json.loads((base/(n+".json")).read_bytes()) for n in
            ("electron", "particle_identity", "particle_identity_history")]


@pytest.mark.parametrize("side", [1, -1])
def test_scatter_via_rest_frame(side):
    s = np.linspace(-1., 1., 151)
    for v in [-.8, -.15, 0., .45, .86]:
        pressure, derivative = ft.response(side, s, v)
        gamma = 1/np.sqrt(1-v*v)
        energy, normal = gamma*(1-v*s), gamma*(s-v)
        outgoing, projected = gamma*(energy-v*normal), gamma*(-normal+v*energy)
        hits = np.maximum(0., side*(s-v))
        np.testing.assert_allclose(pressure, hits*(s-projected), atol=1.e-12)
        np.testing.assert_allclose(v*pressure, hits*(1-outgoing), atol=1.e-12)
        np.testing.assert_allclose(outgoing**2-projected**2, 1-s*s, atol=1.e-12)
        assert np.all(derivative <= 0.)


def test_isotropic_floor():
    z, w = roots_legendre(8)
    for v in [-.8, -.125, .0, .55]:
        both = 0.
        for side in (1, -1):
            s = v+side*(1-side*v)*(1+z)/2
            both += (1-side*v)/4*(w@ft.response(side, s, v)[0])
        assert abs(both+2*v*(1+v*v/3)/(1-v*v)) < 1.e-12


def test_tilt_from_cartesian_normal():
    rays = np.array([[.6, 0., .8], [0., .8, -.6], [-.6, .8, 0.], [.8, .48, .36]])
    weights = np.array([1., .2, .3, .47])
    slope, speed = np.array([.4, -.12]), .23

    def pressure(h, side):
        normal = np.r_[-h*slope, 1.]
        norm = np.linalg.norm(normal)
        return weights@ft.response(side, rays@normal/norm, h*speed/norm)[0]

    for side in (1, -1):
        p, drag, drift = ft.linear(weights, rays, side)
        assert abs(p-pressure(0., side)) < 1.e-12
        assert np.linalg.norm(drift) <= drag
        h = 1.e-6
        slope_fd = (pressure(h, side)-pressure(-h, side))/(2*h)
        assert abs(slope_fd+drag*speed+drift@slope) < 1.e-7


@pytest.mark.parametrize("tag", ["quarter", "half"])
def test_work_lower_than_interpolated_cost(inputs, tag):
    identity = inputs[1]
    data = ft.required_work(identity, tag)
    row = identity["native_trace"][tag]
    y = np.array(row["y"])
    t = np.linspace(0., T, len(y))
    speed = -2*np.sqrt(y*(1-y))*np.array(row["speed"])
    path = CubicHermiteSpline(t, y, speed)
    start, stop = data["crossing_times"]
    times = np.linspace(start, stop, 4097)
    a = path(times)
    assert abs(a[-1]-a[0]) < 1.e-10
    area = 2*np.sqrt(a*(1-a))
    v = -path(times, 1)/area
    cost = area*2*v**2*(1+v**2/3)/(1-v**2)
    # Lower bound is independent of the interpolating curve between samples.
    integrated = np.sum((cost[1:]+cost[:-1])/2*np.diff(times))
    assert integrated > data["isotropic_cost_lower"] > data["elementary_lower"] > 0.
    kin = area/np.sqrt(1-v*v)
    assert abs(kin[-1]-kin[0]-data["positive_work"]) < 1.e-10


def test_disk_by_direct_potential_and_differentiated_energy():
    p = np.array([.4, -.1, .03, .07, -.05])
    dp = np.array([.12, .73, -.19, .6, -.07])
    b, rate, coupling = .42, -.21, 1.2
    obs = ft.disk(b, rate, p, dp, coupling)
    x, w = roots_legendre(24)
    k = np.arange(len(p))

    def integrated(t):
        q = b+t*rate
        z = q*(1+x)/2

        def potential(s):
            return s*(eval_jacobi(k, 0., 1., 2*s[..., None]-1)@(np.sqrt(2*k+2)*(p+t*dp)))

        def field(s):
            return 2*np.sqrt(1-s)*potential(s+1.e-16j).imag/1.e-16

        both = np.array([field(z), field(1-z)])
        return np.r_[potential(np.asarray(q)), both**2@w/(4*coupling)]

    np.testing.assert_allclose(integrated(0.), np.r_[obs["flux_over_2pi"], obs["energy_density"]])
    h = 1.e-6
    d = (integrated(h)-integrated(-h))/(2*h)
    np.testing.assert_allclose(d, np.r_[obs["flux_rate"]*obs["flux_over_2pi"],
                                       obs["energy_density_derivative"]], atol=1.e-9)


def test_all_five_stops(inputs):
    result = ft.audit(*inputs)
    assert not result["physical_prediction"] and not result["magnetic_origin_derived"]
    assert len(result["field"]) == 5
    for row in result["field"].values():
        first, last = row["stationary"]
        assert abs(first["volume_rate"])+abs(last["volume_rate"]) < 1.e-9
        assert first["total_density_rate"] > .67 and last["total_density_rate"] < -.93
        assert row["local_zero_shift"] < 1.e-7
        third = row["occupations"][2]
        assert third["flux_rate"] < -7 and third["volume_rate"] < -3
        assert third["energy_density_rate"][0] < -6 and third["energy_density_rate"][1] > 6
        assert 0 < third["total_density_rate"] < .05
        for sector in row["stationary"]+row["occupations"]:
            assert abs(sector["field_rate"]+sector["disk_rate"]-sector["flux_rate"]) < 1.e-12
            assert abs(sector["speed"]) < 1
