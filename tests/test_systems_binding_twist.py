"""Independent checks on the oriented contact, fiber rearrangements and width test."""
import json
from pathlib import Path

import numpy as np
import pytest
from scipy.integrate import quad

from bhsm.systems import axial_response as ar, binding_twist as bt, renewal_profile as pr
from bhsm.systems import return_contact as rc


def saved(key):
    path = Path(__file__).resolve().parents[1]/"artifacts"/"systems"/(key+".json")
    return json.loads(path.read_bytes())


@pytest.fixture(scope="module")
def sol():
    old, r, *_ = ar.inputs(*map(saved, ("parent_return", "mixed_flow", "slice_path", "coupled")))
    return pr.form(old, r, n=40, order=288, shapes=28)


def test_normalization_and_unit_fiber():
    norm = quad(lambda t: 2*(t-.5)**4*np.sqrt(1-t*t)/np.pi, .5, 1., epsabs=1.e-13)[0]
    assert abs(norm-bt.normalization(.5)) < 1.e-13
    assert abs(bt.normalization(0.)-1/16) < 1.e-14
    expected = quad(lambda a: (np.cos(a)-.5)**4/norm, 0., np.pi/3)[0]
    assert abs(bt.mass(1.)-expected) < 1.e-9


def test_gauss_primitive():
    u = np.linspace(.03, .99, 25)
    dt = 1.e-5
    for theta in [.12, .61, 1.20]:
        d = (bt.primitive(u, theta+dt)-bt.primitive(u, theta-dt))/(2*dt)
        rho = np.maximum(np.sqrt(u)*np.cos(theta)-.5, 0.)**4/bt.normalization(.5)
        assert np.max(abs(d-rho)) < 3.e-8
        d = (bt.opposite(u, theta+dt)-bt.opposite(u, theta-dt))/(2*dt)
        assert np.max(abs(d-16*np.cos(theta)**4*bt.mass(u)/(3*np.pi))) < 1.e-8
    assert np.max(abs(bt.opposite(u, np.pi/2)-bt.mass(u))) < 1.e-12


def test_compensation_moves_only_between_mismatched_fibers():
    cut, moved, *_ = bt.angular(58)
    v = np.linspace(.001, 1., 100)
    diff = bt.mass(v)/np.pi-3*v**2
    assert np.all((v-cut)*diff > 0.)
    u, w = bt.chart(.25, cut, 64)
    missing = cut**3-w@bt.mass(u)/np.pi
    assert abs(missing-moved) < 1.e-11
    assert .25 < moved < .26


def test_pressure_storage_by_independent_phase_quadrature():
    u, w = bt.chart(.25, 1., 48)
    stop = np.arccos(.5/np.sqrt(u))
    theta, d = bt.chart(0., stop, 64)
    amp = (np.sqrt(u[:, None])*np.cos(theta)-.5)**4/bt.normalization(.5)
    # Integral of F_cum^2 = double integral of F(a)F(b)(pi/2-max(a,b)).
    # Use the ordered triangle, first integrating the smaller phase.
    z, weights = bt.chart(0., theta, 48)
    integral = np.sum(weights*(np.sqrt(u[:, None, None])*np.cos(z)-.5)**4, axis=-1)
    near = 2*w@np.sum(d*amp*integral*(np.pi/2-theta), axis=1)/bt.normalization(.5)/np.pi
    assert abs(near-bt.angular(60)[3]) < 1.e-10


def test_contact_and_tied_bound(sol):
    ratio, envelope, C, floor = bt.radial(sol)
    assert 0 < ratio <= envelope and floor < C
    cap = sol.contact.caps
    _, _, v, *_ = rc.unpack(sol.contact.pose)
    V = cap.basis.T@v[:, 1]
    peak = bt.mass(1.)
    D = rc.radial.CAP*sol.contact.r*sol.contact.ratio**2
    delta = sol.contact.layer/np.sqrt(D)
    assert min(V-peak*delta) < 0.
    assert min((V-np.pi*delta)/V) > .80
    assert min((V-bt.mass(np.cos(np.deg2rad(64.)))*delta)/V) > 0.


def test_winding_and_density_change_are_distinct():
    # Occupied rank-two example. Its relative map is fixed while the charge contrast falls.
    I = np.eye(2, dtype=complex)
    Q = np.array([[.3+.4j, np.sqrt(.75)], [-np.sqrt(.75), .3-.4j]])
    for c in [.01, .25, .95, 1.]:
        A = np.sqrt(c/2)*I
        B = np.sqrt(c/2)*Q.conj().T
        def polar(x):
            u, _, vh = np.linalg.svd(x)
            return u@vh
        assert np.allclose(polar(B).conj().T@polar(A), Q)
        assert abs(np.linalg.norm(np.vstack([A, B]))**2-2*c) < 1.e-12


def test_alignment_and_energy(sol):
    data = bt.audit(saved("relaxation"), sol)
    assert not data["broadening_excluded_by_direction"]
    assert data["fixed_orbit_mean_angle_threshold_degrees"][0] > 63.
    assert data["fixed_orbit_mean_contrast_threshold"][1] < .91
    E = data["electric_increment_path"]
    assert abs(E[0]-4*E[1]) < 3.e-9 and E[2] == 0.
    assert abs(sum(data["integrated_electric_stress_increment"])-E[0]) < 1.e-9
    assert E[0] > data["electric_increment_floor"] > .038
