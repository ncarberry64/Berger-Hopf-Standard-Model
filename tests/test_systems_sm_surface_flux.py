"""Independent checks of the geometric cut, pressure and optical dilation."""
import json
from pathlib import Path

import numpy as np
import pytest
from scipy.special import roots_legendre

from bhsm.systems.organize_flow import environment
from bhsm.systems.sm_surface_flux import audit, ball, flux_bound, profiles, shell


@pytest.fixture(scope="module")
def data():
    folder = Path(__file__).resolve().parents[1]/"artifacts/systems"
    e, h = [json.loads((folder/(s+".json")).read_bytes()) for s in ("electron", "equilibrium_history")]
    layer = environment(e, 5, 7, 10)
    restart = h["cases"]["fine"]["restart"]
    state = np.array(restart["state"][:layer.size])
    return layer, state, audit(e, h)


def test_sphere_vs_torus(data):
    _, _, result = data
    for case in result["cases"].values():
        assert abs(case["norm"]-1) < 1.e-7 and abs(case["net"]) < 1.e-13
        assert case["torus"] > .89
        assert .274 < max(case["ball_charge"]) < case["all_balls_upper"] < .290
        assert abs(case["ball_charge"][-1]) < 1.e-12
        assert case["gauss_error"] < 1.e-11 and case["max_error"] < 1.e-9
    assert not result["measured_pressure_jump"] and not result["physical_prediction"]


def test_arbitrary_center_and_complement(data):
    layer, state, _ = data
    _, density, _ = profiles(layer, state)
    j = layer.r.scalar
    arc = np.linspace(0., np.pi, 121)[:, None]
    center = np.linspace(0., 1., 32)
    q = ball(j, density, arc, center)
    assert np.max(abs(q)) < flux_bound(j, density)
    assert np.max(abs(q+q[::-1])) < 1.e-12
    assert np.max(abs(q+q[:, ::-1])) < 1.e-12
    assert np.max(abs(q)) < .5


def test_direct_ball_volume_from_amplitudes(data):
    layer, state, _ = data
    r = layer.r
    a = r.a
    x, y, _, _ = r.unpack(state)
    upper, lower = a.spin(x+1j*y)
    f = np.sum(abs(a.u@upper)**2+abs(a.d@lower)**2, axis=1)
    # Reconstruct f by interpolation on the optical grid and integrate on
    # spherical shells with center z1=1. No use of the scalar Gauss matrix.
    poly = np.polynomial.Legendre.fit(a.y, f, 25, domain=[0., 1.])
    _, density, _ = profiles(layer, state)
    mu, w = roots_legendre(64)
    for angle in (.23, .81, 1.31):
        t = (1+mu)*angle/2
        z = np.cos(t[:, None])**2+np.sin(t[:, None])**2*mu**2
        direct = angle/(2*np.pi)*(w*np.sin(t)**2)@((poly(z)-poly(1-z))@w)
        assert abs(direct-ball(r.scalar, density, angle)) < 1.e-10


def test_uniform_dilation_at_fixed_mass(data):
    layer, state, result = data
    a = layer.r.a
    x, y, p, w = layer.r.unpack(state)
    rho, current, _ = layer.sources(state)
    c = x+1j*y

    def value(scale):
        z = np.zeros_like(a.y)
        h = a.matter(z, z, scale=scale)
        magnetic = -2*p@current
        gauss = a.lam/2*(rho@(rho/layer.r.gauss))
        transverse = (w@w+p@(layer.r.omega2*p))/a.lam
        return (2*np.vdot(c, h@c).real+magnetic+gauss+transverse)/scale

    step = 1.e-5
    derivative = (value(1+step)-value(1-step))/(2*step)
    fine = result["cases"]["fine"]
    assert abs(derivative+fine["trace"]) < 1.e-7
    assert abs(4*fine["mean_pressure"]-fine["minus_log_size_derivative"]) < 1.e-7


def test_spherical_stress_integration(data):
    layer, state, result = data
    coeff, _, _ = profiles(layer, state)
    pair = result["cases"]["fine"]
    for i, angle in enumerate(pair["angles"]):
        q, em, matter, total = shell(coeff, layer.r.a.lam, angle, order=120)
        assert abs(q-pair["ball_charge"][i]) < 1.e-7
        assert abs(total-pair["total_normal"][i]) < 1.e-6
        assert em+matter == total and 0 < em < matter
