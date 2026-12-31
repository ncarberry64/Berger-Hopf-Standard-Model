"""Mean pressure balance, canonical rotation and outstanding regularity tests."""
from dataclasses import replace
import json
from pathlib import Path

import numpy as np
import pytest

from bhsm.systems import renewal_stress as rs, mixed_induction as mi
from bhsm.systems import return_contact as rc, support_formation as sf


@pytest.fixture(scope="module")
def source():
    folder = Path(__file__).resolve().parents[1]/"artifacts"/"systems"
    return [json.loads((folder/(k+".json")).read_bytes()) for k in
            ("angular_support", "parent_return", "mixed_flow", "slice_path", "coupled")]


@pytest.fixture(scope="module")
def solution(source):
    c, r, pose, _ = rs.ar.inputs(*source[1:])
    branch = sf.form(c, r, pose)
    pat, coeff = rs.solve(branch, r)
    return branch, pat, coeff


def test_initial_pressure_and_readings(solution):
    branch, pat, _ = solution
    old = replace(pat, layer=branch.layer, pose=branch.state, strain=0*pat.strain)
    energy, grad, load = rs.pressure(old)
    assert energy == pytest.approx(sf.budget(branch, branch.state)[0], abs=1.e-11)
    assert -.5*pat.caps.weight@(grad@rs.AXIS) == pytest.approx(sf.gap(branch, branch.state))
    assert np.max(abs(load)) < 1.e-9
    state, rate = rs.response(old)
    assert rate == pytest.approx(branch.omega, abs=1.e-10)
    np.testing.assert_allclose(state, branch.state, atol=1.e-8)


def test_stationary_maxwell_and_doublet(solution):
    _, pat, _ = solution
    c = pat.caps
    s, zeta = np.cos(c.x), pat.ratio
    h, k, read = pat.samples()
    q, y, v, z, w, scalar, _ = rc.unpack(pat.pose)
    a, b = (read[0]*y).sum(axis=0), (read[1]*z).sum(axis=0)
    rho = scalar/rc.SCALE
    ell = mi.expect(q, mi.T)/2
    hamiltonian = (rc.hamiltonian(c, ell, rho, a, b)+(k-mi.K)*mi.T-pat.omega*mi.S[2]/2)
    assert np.linalg.norm(hamiltonian@q-q@hamiltonian) < 1.e-9
    assert abs(rc.acceleration(c, q, ell, rho, b)) < 1.e-16
    j = -mi.expect(q, mi.Q)
    jn = mi.expect(q, rc.NEUTRAL)-c.inertia*(1+rho)**2*b/4
    weight = c.weight[:, None]
    for pos, vel, load, reading in ((y, v, j, read[0]), (z, w, jn, read[1])):
        speed = c.basis@(weight*h*h*(c.basis.T@vel))
        grad = c.slope.T@pos
        force = c.slope@(weight*grad/(zeta*h)**2)
        force += c.basis@(weight*(2*h/(zeta*s[:, None]))**2*(c.basis.T@pos))
        np.testing.assert_allclose(speed, pat.omega*pos@mi.TURN.T, atol=1.e-10)
        np.testing.assert_allclose(reading*load-force, pat.omega*vel@mi.TURN.T, atol=1.e-9)
    assert np.max(abs(rs.pressure(pat)[2])) < 1.e-9


def test_shape_gradient_and_curvature_hessian(solution):
    _, pat, coeff = solution
    f, df = pat.geometry(len(coeff))
    _, grad, hess = rs.shear(pat, f, df, coeff)
    c = pat.caps
    row = np.zeros_like(coeff)
    row[:3] = [.1, -.09, .05]
    h = 1.e-6
    plus, minus = (rs.shear(pat, f, df, coeff+sign*h*row) for sign in [1, -1])
    assert (plus[0]-minus[0])/(2*h) == pytest.approx(grad@row, abs=1.e-8)
    np.testing.assert_allclose((plus[1]-minus[1])/(2*h), hess@row, atol=1.e-7)
    e, d, _ = rs.pressure(pat)

    def displaced(scale):
        return rs.pressure(replace(pat, strain=pat.strain+scale*(f@row)))[0]

    approx = (displaced(h)-displaced(-h))/(2*h)
    assert approx == pytest.approx(c.weight@((d@rs.AXIS)*(f@row)), abs=1.e-8)
    assert abs(approx+grad@row) < 1.e-8
    assert e > 5.


def test_pressure_on_additional_depth_probes(solution):
    _, pat, coeff = solution
    c = pat.caps
    f, df = pat.geometry(len(coeff))
    q, dq = f@coeff, df@coeff
    s, t = np.cos(c.x), np.sin(c.x)
    _, grad, _ = rs.pressure(pat)
    for power in [2, 4, 6]:
        trial = s**power
        slope = -power*t*s**(power-1)
        shape = 12*s*s*dq*slope+16*(np.exp(8*q)-np.exp(2*q))*trial
        assert abs(c.weight@(np.pi**2*pat.r*shape+(grad@rs.AXIS)*trial)) < 5.e-8


def test_redistribution_detects_remaining_work(solution):
    _, pat, _ = solution
    f, work = rs.redistribution(pat)
    assert max(abs(f)) < .019
    assert abs((pat.caps.weight*pat.layer)@f) < 1.e-12
    plus, minus = (replace(pat, layer=pat.layer*(1+sign*f)) for sign in [1, -1])
    assert abs(plus.ratio-minus.ratio) < 1.e-12
    centered = (rs.pressure(plus)[0]-rs.pressure(minus)[0])/2
    assert work == pytest.approx(centered, abs=1.e-13)
    assert work < -2.e-8


def test_axial_balance_leaves_rotating_pressure_and_polar_forces(source):
    result = rs.audit(*source)
    fine = result["refined"]
    assert fine["peak_axis_stretch"] == pytest.approx(.014014, abs=1.e-6)
    assert fine["source_gap"] > 1.8
    assert abs(fine["constant_residual"]) < 1.e-7
    assert abs(fine["planar_smooth_test"]) > .1
    assert fine["polar_source_coefficient"] < -2.8
    assert result["mean_axial_balance_in_projection"]
    assert not result["instantaneous_pressure_balanced"]
    assert not result["restoration_established"]
