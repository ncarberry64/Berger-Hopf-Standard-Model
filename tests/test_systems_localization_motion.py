"""Harmonics, signed action, time evolution and the no-cutoff comparison."""
import json
from pathlib import Path

import numpy as np
import pytest

from bhsm.systems import axial_response as ar, localization_field as field
from bhsm.systems import localization_motion as motion, renewal_profile as pr


@pytest.fixture(scope="module")
def sol():
    folder = Path(__file__).resolve().parents[1]/"artifacts"/"systems"
    old, r, *_ = ar.inputs(*(json.loads((folder/(name+".json")).read_bytes())
                            for name in ("parent_return", "mixed_flow", "slice_path", "coupled")))
    return pr.form(old, r, n=40, order=288, shapes=28)


def test_transform_and_characters():
    grid = motion.Transform(4, np.zeros((9, 9)))
    labels = grid.labels
    rng = np.random.default_rng(540)
    c = rng.normal(size=(len(labels), 3))+1j*rng.normal(size=(len(labels), 3))
    assert np.max(abs(grid.analyze(grid.synthesize(c))-c)) < 1.e-13
    n, i, j = labels.T
    t = grid.z.real
    chi = np.stack([np.ones_like(t), 2*t, 4*t*t-1, 8*t**3-4*t, 16*t**4-12*t*t+1])
    for k in range(5):
        vec = ((i == j) & (n == k))/np.sqrt(k+1)
        assert np.max(abs(grid.synthesize(vec)[..., 0]-chi[k, :, :, None])) < 1.e-13


def test_density_variation(sol):
    grid = motion.Transform(4, field.green(sol, 8))
    psi = motion.initial(sol, grid.labels, True)
    rng = np.random.default_rng(100)
    shift = rng.normal(size=psi.shape)+1j*rng.normal(size=psi.shape)
    step = 1.e-6

    def energy(a):
        _, _, c, p = grid.fields(a)
        return .5*np.vdot(c, p).real

    diff = (energy(psi+step*shift)-energy(psi-step*shift))/(2*step)
    signed = (1j*grid.feedback(psi)).reshape(-1, 2)*np.array([1., -1.])
    assert abs(diff-2*np.vdot(shift, signed).real) < 2.e-9


def test_frame_transport_and_current(sol):
    grid = motion.Transform(5, field.green(sol, 10))
    flow = motion.Transport(sol, grid, 1.e-5)
    state = motion.initial(sol, grid.labels, False)
    run = flow.advance(state)
    assert np.linalg.norm(flow.linear(state, True)*(-1j)-(run-state)/flow.dt) < 2.e-4
    after = motion.measure(flow, run, grid)
    assert after[5] < 1.e-12
    assert .08 < after[-1]/flow.dt < .11
    for H, _, u, _ in flow.blocks:
        assert np.max(abs(H-H.conj().T)) < 1.e-12
        assert np.max(abs(u@u.conj().T-np.eye(len(u)))) < 1.e-12


def test_free_refocusing():
    from scipy.linalg import expm
    from bhsm.systems.mixed_induction import S, T
    for n in range(9):
        d = n+1
        up = np.diag(np.sqrt(np.arange(1, d)*np.arange(n, 0, -1)), -1)
        J = (up+up.T, (up-up.T)/1j, np.diag(np.arange(-n, n+1, 2)))
        H = 1.5*np.kron(np.eye(d), T)+sum(np.kron(L, T@s) for L, s in zip(J, S))
        assert np.max(abs(expm(-1j*np.pi*H)-1j*(-1)**n*np.kron(np.eye(d), T))) < 2.e-12


def test_full_kernel_constant():
    k = np.arange(1, 100000)
    partial = np.sum(((k+1.)/(k*(k+2.)))**2)
    assert 0. < np.pi**2/12+1/16-partial < 1.01e-5


def test_midpoint_and_motion_control(sol):
    grid = motion.Transform(10, field.green(sol, 20))
    flow = motion.Transport(sol, grid, np.pi/128)
    state = motion.initial(sol, grid.labels, True)
    bound = motion.comparison(sol, flow, state, 128, True)
    assert .74 < bound["midpoint_ceiling"] < .76
    assert .1 < bound["extra_impulse_for_90_percent"] < .13
    assert bound["initial_error"] < .022
    run = motion.trajectory(sol, field.green(sol, 12), 6, 64, True)
    assert .44 < run["tv_mid"] < .46
    assert run["tv_end"] > .99


def test_lifespan(sol):
    result = motion.lifetime(sol)
    d = np.arange(1., 100001.)
    assert np.sum(d*d/(d*d+6)**2) < result["shifted_sum_bound"]
    assert 3.98 < result["comparison_blowup_time"] < 4.0
    assert 16.46 < result["initial_squared_norm"] < 16.48


def test_joint_readings():
    p = Path(__file__).resolve().parents[1]/"artifacts"/"systems"/"localization.json"
    saved = json.loads(p.read_bytes())
    assert saved["checkpoint"].startswith("cd54cfdf")
    assert not saved["physical_electron_derived"]
    joint = saved["results"]["joint"]
    assert joint["overall_charge"] == 0 and joint["angular_launch_charge"] == -1
    assert abs(joint["midpoint_added_spin"]+joint["midpoint_added_orbit"]+.5) < .0002
    assert joint["peak_sampled_together"] < .024 < joint["together_ceiling"] < .16
    assert .45 < joint["midpoint_apart"] < .46 < joint["midpoint_ceiling"] < .76
    assert joint["returned_charge_cosine"] > 1.6
