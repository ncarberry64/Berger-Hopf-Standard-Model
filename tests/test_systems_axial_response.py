"""Check the constraint, variational couplings and drive separately from the saved numbers."""
import json

import numpy as np
import pytest
from scipy.linalg import expm
from scipy.integrate import quad

from bhsm.systems import axial_bounds as bound, axial_drive as drive
from bhsm.systems import axial_response as ar, axial_shift as sh, return_contact as rc
from scripts import bhsm_axial_response as driver


@pytest.fixture(scope="module")
def case():
    _, parent, mixed, path, coupled = [driver.load(driver.ROOT, k) for k in driver.INPUTS]
    return ar.equilibria(parent, mixed, path, coupled)


def test_work_and_fixed_position_dual(case):
    c, r, pose, omega, op, new, rate, angular, increment = case
    assert sh.launch_floor(c, r, pose)[3] > .001004
    assert .0010267 < increment < .0010268
    assert abs(rate-2.1114565) < 1.e-7
    assert sh.residual(c, new, rate, angular) < 1.e-9
    assert np.linalg.norm(rc.budget(c, new)[1]) < 1.e-10
    q, y, v, z, w, s, ds = rc.unpack(pose)
    # A redistribution of velocities at zero angular cost.
    form = np.sin(c.x)**2
    share = (c.basis*(c.weight*form))@c.basis.T
    tangent = np.vstack([y, z])@drive.TURN.T
    trial = np.vstack([share@y, share@z])@drive.TURN.T
    trial -= tangent*np.sum(trial*tangent)/np.sum(tangent*tangent)
    trial *= -.06
    dv, dw = np.vsplit(trial, 2)
    after = rc.pack(q, y, v+dv, z, w+dw, s, ds)
    assert abs(rc.budget(c, after)[1][2]) < 1.e-11
    energy = sh.extra(c, op, after)+rc.budget(c, after)[0].sum()-rc.budget(c, pose)[0].sum()
    assert energy > sh.launch_floor(c, r, pose)[3]


def test_shift_integral_and_variation(case):
    c, r, pose, omega, op, new, rate, angular, _ = case
    kernel = sh.tail_matrix(c.x, 128)
    for idx in (0, 53, 126, 173):
        def integrand(x):
            s = np.cos(x)
            return s*(1-((2*x+np.sin(2*x))/np.pi)**2)*s**2
        exact = quad(integrand, c.x[idx], np.pi/2)[0]
        assert abs(kernel[idx]@(np.cos(c.x)**2)-exact) < 3.e-14
    rng = np.random.default_rng(732)
    probe = rng.normal(size=len(new))
    probe[:32] = 0
    diff = sh.momentum(c, new+probe)-sh.momentum(c, new-probe)
    deriv = c.weight@((diff*angular).sum(axis=1))/2
    step = 1.e-6
    numeric = (sh.extra(c, op, new+step*probe)-sh.extra(c, op, new-step*probe))/(2*step)
    assert numeric == pytest.approx(deriv, abs=2.e-8)


def test_second_variation_against_metric_exponential(case):
    c, r, pose, omega, *_ = case
    model = drive.assemble(c, pose, omega, r, 6, 4)
    n, m, size = drive.indices(model)
    rng = np.random.default_rng(137)
    state = rng.normal(size=2*size)/8
    p, v = state.reshape(2, -1)
    h = np.einsum("ta,aij->tij", model.F@p[6*n:].reshape(m, -1), model.axes)
    eigen, frame = np.linalg.eigh(h)
    lam = 1-((2*c.x+np.sin(2*c.x))/np.pi)**2
    beta = c.weight*15*lam/(2*np.pi*drive.Z)
    spin = rc.mi.expect(rc.unpack(pose)[0], rc.mi.T)
    mass = np.repeat(model.shear, len(model.axes))
    vel = v[6*n:]-model.gyro@p[6*n:]
    free = vel@vel+mass@p[6*n:]**2

    def energy(eps):
        expand = (frame*np.exp(eps*eigen)[:, None, :])@frame.transpose(0, 2, 1)
        contract = (frame*np.exp(-eps*eigen)[:, None, :])@frame.transpose(0, 2, 1)
        total = spin/2*(beta@np.exp(2*eps*eigen).sum(axis=1))

        def apply(mat, field):
            return np.einsum("tij,tj->ti", mat, field)

        for k, (u, speed, ux, j) in enumerate(model.fields):
            which = slice(3*n*k, 3*n*(k+1))
            pos = p[which].reshape(n, 3)
            potential = u+eps*(model.E@pos)
            electric = apply(expand, speed+eps*(model.E@v[which].reshape(n, 3)))
            radial = apply(contract, ux+eps*(model.Ex@pos))/drive.Z
            mag = 2*apply(expand, potential)/(drive.Z*np.cos(c.x[:, None]))
            total += c.weight@((electric**2+radial**2+mag**2).sum(axis=1))/2
            total -= beta@(apply(contract, potential)@j)
        return total
    step = 1.e-4
    direct = (energy(step)+energy(-step)-2*energy(0.))/step**2
    assert direct+free == pytest.approx(state@model.H@state, rel=2.e-7)


def test_shift_hessian_independent_angular_density(case):
    c, r, _, _, op, pose, rate, angular, _ = case
    model = drive.assemble(c, pose, rate, r, 5, 3)
    n, m, size = drive.indices(model)
    state = np.random.default_rng(9).normal(size=2*size)/7
    pos, vel = state.reshape(2, -1)
    linear, quadratic = np.zeros_like(angular), np.zeros_like(angular)
    for k, (u, v, _, _) in enumerate(model.fields):
        sl = slice(k*3*n, (k+1)*3*n)
        du, dv = (model.E@a[sl].reshape(n, 3) for a in (pos, vel))
        linear += np.cross(u, dv)+np.cross(du, v)
        quadratic += np.cross(du, dv)
    h, p = (model.F@a[6*n:].reshape(m, -1) for a in (pos, vel))
    for i in range(3):
        g = drive.generator(model.axes, sh.ROT[i])
        quadratic[:, i] += ((h@g.T)*p).sum(axis=1)*np.cos(c.x)**2*drive.Z*sh.tensor.inertia(r*drive.Z)
    actual = np.sum((op@linear)**2)+2*c.weight@((angular*quadratic).sum(axis=1))
    assert state@sh.quadratic(model, op, angular)@state == pytest.approx(actual, abs=1.e-11)


@pytest.mark.parametrize("completed", [False, True])
def test_odd_transfer_and_positive_form(case, completed):
    c, r, pose, omega, op, other, rate, angular, _ = case
    if completed:
        model = sh.complete(drive.assemble(c, other, rate, r), op, angular)
    else:
        model = drive.assemble(c, pose, omega, r)
    q, slow = bound.positive(model)
    assert 0 < slow < .03
    assert np.linalg.eigvalsh(q).min() > .004
    assert np.linalg.norm(model.A.T@q+q@model.A) < 1.e-9
    n, m, size = drive.indices(model)
    # Tilt initially drives an odd potential curvature with zero incoming fields.
    tilt = drive.initials(model)["tilt"]
    assert np.all(tilt[:size+6*n] == 0.)
    assert np.linalg.norm((model.A@model.A@tilt)[2:3*n:3]) > .1
    assert np.max(abs(model.E.T@model.c.weight)) > .1  # one cap only
    mesh = np.r_[model.E[:, 0], -model.E[::-1, 0]]
    assert abs(np.r_[c.weight, c.weight[::-1]]@mesh) < 1.e-13
    evolved = expm(2.2*model.A)@tilt
    assert abs(evolved@model.K@evolved-1) < 1.e-11
    assert abs(evolved@q@evolved-tilt@q@tilt) < 1.e-11
    assert abs(evolved@model.H@evolved-1-2*model.omega*evolved[size:]@model.G@evolved[:size]) < 1.e-11
    assert drive.indices(model) == (12, 8, 112)


def test_summary_and_scope():
    data = json.loads((driver.ROOT/driver.OUTPUT).read_text(encoding="utf8"))
    assert data["inputs_sha256_lf"] == driver.INPUTS
    assert data["checkpoint"].startswith("b6750f84")
    assert not data["physical_prediction"] and not data["FULL_BHSM_COMPLETE"]
    summary = data["results"]["joint"]
    assert summary["required_drive"] > 47000*summary["available_drive_below"]
    assert summary["minimum_extra_fixed_positions"] > 2.48*max(summary["disturbance_budgets"])
    assert not summary["recovery_established"]
