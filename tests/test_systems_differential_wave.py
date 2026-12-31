"""Check the shift, the differential rotations and time-dependent transport."""
import json
from pathlib import Path

import numpy as np
import pytest
from scipy.interpolate import CubicSpline

from bhsm.systems import differential_wave as dw, differential_lag as dl

from bhsm.systems import axial_response as ar, renewal_profile as pr
from bhsm.systems import return_contact as rc, mixed_induction as mi


@pytest.fixture(scope="module")
def reference():
    folder = Path(__file__).resolve().parents[1]/"artifacts"/"systems"
    parent, mixed, path, coupled = [json.loads((folder/(k+".json")).read_bytes())
                                    for k in ("parent_return", "mixed_flow", "slice_path", "coupled")]
    c, r, *_ = ar.inputs(parent, mixed, path, coupled)
    return pr.form(c, r)


@pytest.fixture(scope="module")
def trial(reference):
    return dl.branch(reference, .01)


def test_two_directions(reference, trial):
    a = dl.sample(trial)
    b = dl.sample(dl.branch(reference, -.01))
    assert a["signed_inner_generator"] < -.003 < .003 < b["signed_inner_generator"]
    assert a["electric_charge"] == b["electric_charge"] == 0
    assert b["angular_shift_energy"] > 0
    assert np.max(abs(dw.Evolution(trial).derivative(0., trial.contact.pose))) < 1.e-9


def test_cut_measure_and_continuous_tip(trial):
    ev = dw.Evolution(trial)
    x = ev.c.x
    p = trial.material.lam*np.cos(x)
    load = ev.load(ev.start)
    direct = CubicSpline(x, p*load).integrate(0., dw.CUT)
    assert direct == pytest.approx(ev.inside@load, abs=2.e-9)
    assert abs(ev.c.weight@load) < 1.e-9
    assert 2*pr.K-3 > -1 and 4*pr.K-1 > 4*pr.K-5


def test_optimal_velocity_and_zero_total(reference):
    ev = dw.Evolution(reference)
    d, cut, net, metric = ev.velocity_problem()
    constraint = metric@d-cut
    np.testing.assert_allclose(constraint, net*((net@constraint)/(net@net)), atol=1.e-12)
    np.linalg.cholesky(metric)
    assert abs(d@net) < 1.e-12
    excess = .00040389329
    pose = ev.launch(excess, 1, "optimal")
    assert ev.energy(pose)-ev.energy(ev.start) == pytest.approx(excess, abs=1.e-11)
    actual = ev.inside@(ev.load(pose)-ev.load(ev.start))
    assert actual == pytest.approx(np.sqrt(2*excess*cut@d), abs=1.e-10)


def test_hamiltonian_directional_derivative(trial):
    ev = dw.Evolution(trial)
    pose = ev.launch(.0004, 1, "smooth")
    _, dy, dv, dz, du, *_ = rc.unpack(ev.derivative(0., pose))
    change = np.zeros_like(pose)
    rng = np.random.default_rng(9039)
    _, y, v, z, u, *_ = rc.unpack(change)
    for part in (y, v, z, u):
        part[:] = rng.normal(size=y.shape)
    def aug(x):
        return ev.energy(x)-ev.rate*(ev.c.weight@ev.load(x))
    step = 2.e-6
    numeric = (aug(pose+step*change)-aug(pose-step*change))/(2*step)
    assert numeric == pytest.approx(np.sum(dy*v-dv*y+dz*u-du*z), abs=2.e-8)


def test_reversal_of_shift_and_source(trial):
    ev = dw.Evolution(trial)
    x = ev.launch(.0004, -1, "parallel")
    dw.verify_reversal(ev, x)
    assert np.trace(rc.unpack(x)[0]) == pytest.approx(0., abs=1.e-12)
    assert np.linalg.norm(mi.expect(rc.unpack(x)[0], mi.Q)) > .1


@pytest.mark.parametrize("mode", ["smooth", "parallel"])
def test_disturbed_contact_does_not_go_singular(trial, mode):
    ev = dw.Evolution(trial)
    radius, bound = dw.speed_bounds(ev, 5.1)
    assert radius < 5 and bound < 37
    t, rows = dw.trajectory(ev, .00040389329, 1, mode, 384)
    report = dw.describe(ev, t, rows, bound)
    assert report["continuous_margin_before_integration_error"] > 1
    assert min(rows[6]) < 0 < max(rows[6])
    assert rows[5, -1] > .95*rows[5, 0]
