"""Single angular account, reprojected contact and free disturbances."""
import json
from pathlib import Path

import numpy as np
import pytest

from bhsm.systems import axial_response as ar, return_contact as rc
from bhsm.systems import support_formation as sf


@pytest.fixture(scope="module")
def source():
    folder = Path(__file__).resolve().parents[1]/"artifacts"/"systems"
    return [json.loads((folder/(key+".json")).read_bytes())
            for key in ("parent_return", "mixed_flow", "slice_path", "coupled")]


@pytest.fixture(scope="module")
def initial(source):
    return ar.inputs(*source)


@pytest.fixture(scope="module")
def branch(initial):
    c, r, pose, _ = initial
    return sf.form(c, r, pose)


def test_floor_for_variable_field_data(initial, source):
    c, r, pose, _ = initial
    eigen, coeff, lower = sf.restricted_floor(c, r, pose)
    s = np.cos(c.x)
    h = 2.1864-.08/s
    # Factor the quadratic form in the actual wave basis.
    mat = (c.basis*(c.weight*h*h))@c.basis.T
    np.linalg.cholesky(np.diag(c.d)-mat-.0004*np.eye(len(c.d)))
    assert eigen > .0004
    assert coeff == pytest.approx(2*np.pi**2*rc.ZETA**2*r/16*(c.weight@(1-s*s)))
    assert lower > 2*max(d["impulse_energy"] for d in source[0]["results"]["contact"]["pulses"].values())


def test_density_and_generator(branch):
    c = branch.caps
    density = c.weight*branch.layer
    assert min(density) > 0
    assert sum(density) == pytest.approx(1.)
    assert density@(1/np.cos(c.x)) == pytest.approx(branch.ratio)
    assert branch.ratio/rc.ZETA == pytest.approx(1.022, abs=.0001)
    total, angular, shift = sf.budget(branch, branch.state)
    assert 5.057 < total < 5.058
    assert shift < 1.e-20 and np.linalg.norm(angular) < 1.e-10
    assert np.max(abs(sf.load(branch, branch.state))) < 1.e-10
    assert np.linalg.norm(sf.derivative(branch, branch.state)) < 1.e-9


def test_carrier_and_stress_are_separate_obstructions(branch):
    assert sf.tip_amplitude(branch) == pytest.approx(1.59408, abs=1.e-5)
    assert np.linalg.norm(sf.tip_load(sf.tip_slopes(branch), branch.state)) < 1.e-9
    assert sf.gap(branch, branch.state) > 1.96


@pytest.mark.parametrize("sign", [-1, 1])
def test_disturbance_varies_one_hamiltonian(branch, sign):
    start = sf.launch(branch, .0004, sign)
    total, angular, _ = sf.budget(branch, start)
    assert total-sf.budget(branch, branch.state)[0] == pytest.approx(.0004, abs=1.e-11)
    assert np.linalg.norm(angular) < 1.e-10
    # Compare the angular energy gradient to the canonical variation.
    c = branch.caps
    base = rc.derivative(c, start, branch.omega)
    correction = sf.derivative(branch, start)-base
    _, dy, dv, dz, dw, *_ = rc.unpack(correction)
    rng = np.random.default_rng(100)
    direction = np.zeros_like(start)
    _, Y, V, Z, W, *_ = rc.unpack(direction)
    for dst in (Y, V, Z, W):
        dst[:] = rng.standard_normal(dst.shape)
    step = 1.e-6
    measured = (sf.budget(branch, start+step*direction)[2]
                -sf.budget(branch, start-step*direction)[2])/(2*step)
    assert measured == pytest.approx(np.sum(dy*V-dv*Y+dz*W-dw*Z), abs=1.e-8)


def test_fixed_return_fails_to_relax(branch, source):
    excess = source[0]["results"]["contact"]["pulses"]["out"]["impulse_energy"]
    rows = sf.trace(branch, excess, 1, 64)
    assert np.ptp(rows[0]) < 3.e-10 and max(rows[1]) < 1.e-9
    assert min(rows[6])/rows[6, 0] > .999
    assert max(rows[-1]) > .001
    assert min(rows[4]) > .05 and min(rows[5]) > .1
