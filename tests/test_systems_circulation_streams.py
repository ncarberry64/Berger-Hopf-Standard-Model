"""Independent ray propagation, sky moments and curvature checks for the parent inverse."""
import json
from pathlib import Path

import numpy as np
import pytest

from bhsm.systems import circulation_streams as cs
from bhsm.systems.circulation_moving import Linked, fixed_point_bound


@pytest.fixture(scope="module")
def support():
    record = Path(__file__).resolve().parents[1]/"artifacts/systems/electron.json"
    a = Linked(json.loads(record.read_bytes()), 5)
    return a, a.lam/3, cs.response(a, a.lam/3)


def sky():
    # Full sphere, independent of the 1-D inversion.
    t, w = np.polynomial.legendre.leggauss(30)
    angle = np.arange(88)*np.pi/44
    width = np.sqrt(1-t*t)[:, None]
    dirs = np.stack(np.broadcast_arrays(t[:, None], width*np.cos(angle), width*np.sin(angle)), -1)
    return dirs.reshape(-1, 3), np.repeat(w/176, 88)


def test_constant_weight_on_a_complete_moving_ray(support):
    a, gamma, (_, _, _, flux, _) = support
    v, _ = sky()
    y = .32
    x, z = np.sqrt(y), np.sqrt(1-y)
    base = np.array([x, z])
    tangent = v[:, 0, None]*[z, -x]+1j*v[:, 1:]
    launch = flux.signed(x*v[:, 1], z*v[:, 2])
    for time in (.24, 1.7, 3.4, 5.6, 2*np.pi):
        position = np.cos(time)*base+np.sin(time)*tangent
        rate = -np.sin(time)*base+np.cos(time)*tangent
        l1, l2 = (position.conj()*rate).imag.T
        np.testing.assert_allclose(launch, flux.signed(l1, l2), atol=1.e-10, rtol=0.)
    assert np.ptp(abs(tangent[:, 0])**2) > .95


def test_complete_local_moments_from_positive_geodesic_density(support):
    a, gamma, (_, _, target, flux, _) = support
    v, w = sky()
    C = 1.5/gamma
    assert 138 < cs.minimum(target) < 139 and C-flux.bath > 259.
    for k in (0, 6, 25, 42, 56, 66, 92, 111):
        y = a.y[k]
        mass = C-flux.signed(np.sqrt(y)*v[:, 1], np.sqrt(1-y)*v[:, 2])
        assert min(mass) > C-flux.bath
        assert abs(w@mass+target["energy"][k]-C) < 1.e-9
        p = (w*mass)@v
        np.testing.assert_allclose(p, [0., -target["flow1"][k], -target["flow2"][k]],
                                   rtol=0., atol=1.e-9)
        stress = v.T@((w*mass)[:, None]*v)
        for (i, j), key in [((0, 0), "pressure"), ((1, 1), "p11"),
                            ((2, 2), "p22"), ((1, 2), "p12")]:
            assert abs(stress[i, j]+target[key][k]-(i == j)*C/3) < 1.e-9
        assert max(abs(stress[0, 1:])) < 1.e-10


def test_einstein_tensor_from_log_derivatives(support):
    a, gamma, (f, state, target, flux, c) = support
    u, du, lap, delta = state
    y = a.y
    s = 1+gamma*u
    q = gamma*du/s
    norm = 4*y*(1-y)*q*q
    L = gamma*lap/s-norm
    cosmo = 1.5+gamma*delta
    space = -1+2*L+norm
    h = [L-2*(1-2*y)*q, 2*(1-y)*q, -2*y*q]
    rhs = dict(energy=3-2*L-norm-cosmo*s*s, pressure=space-2*h[0]+2*norm+cosmo*s*s,
               p11=space-2*h[1]+cosmo*s*s, p22=space-2*h[2]+cosmo*s*s)
    for key, value in rhs.items():
        base = (1.5 if key == "energy" else .5)/gamma
        np.testing.assert_allclose(s*s*value/gamma, base+f[key]-target[key], rtol=0., atol=4.e-10)
    assert max(abs(6*(u-lap)-6*(3*u+3*gamma*u*u+gamma**2*u**3)
                   -4*delta*s**3-a.mu*f["scalar"])) < 1.e-13
    assert min(s) > 0 and abs(a.w@u) < 1.e-15
    assert 6-gamma*a.mu*a.w@f["scalar"] > 5.99


def test_occupation_is_not_fixed_by_contact_energy(support):
    a, gamma, (_, state, _, flux, c) = support
    assert abs(a.contrast(a.seed)-.96875) < 1.e-12
    assert .9687 < a.contrast(c) < a.contrast(a.seed)
    # Removing the stream budget violates the phase-one Cauchy inequality.
    _, _, target, _, _ = cs.response(a, gamma)
    C = 100.
    assert min((C-target["energy"])*(C/3-target["p11"])-target["flow1"]**2) < 0.
    assert cs.response(a, gamma/2)[3].bath < 1.5/(gamma/2)


def test_untruncated_fixed_point_constants():
    d = np.arange(2, 10001, dtype=float)
    tail0 = 2/10000
    tail1 = 2/10000
    a = np.sum((d/(d*d-1))**2)+tail0
    b = 1/16+4/81+np.sum(((d+1)/d**2)**2)+tail1
    assert np.sqrt(a+b) < 1.47
    bounds = fixed_point_bound()
    assert bounds["image_upper"] < bounds["radius"] and bounds["lipschitz_upper"] < 1
    assert bounds["equator_contrast_floor"] >= .955


def test_through_flow_has_pressure_without_net_work(support):
    a, gamma, (_, _, _, flux, _) = support
    C = 1.5/gamma
    passage, pressure = cs.crossings(flux, C)
    assert 355 < passage < 356 and 473 < pressure < 474
    # One pole-oriented quadrature on each hemisphere using angle averaging.
    t, w = np.polynomial.legendre.leggauss(32)
    angle = np.arange(96)*2*np.pi/96
    u = np.sqrt((1-((t+1)/2)**2)/2)[:, None]
    intensities = C-flux.signed(u*np.cos(angle), u*np.sin(angle))
    p = ((w*(t+1)**2)@intensities.mean(axis=1))/8
    assert abs(p-pressure) < 1.e-9
    assert abs(passage-((w*(1+t))@intensities.mean(axis=1))/8) < 1.e-9
