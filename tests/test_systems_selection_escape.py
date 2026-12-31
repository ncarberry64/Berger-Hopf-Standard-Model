"""Conserved angular charge, finite winding, Poisson work and the spectral margin."""
import json
from pathlib import Path

import numpy as np
import pytest

from bhsm.systems import selection_escape as se, selection_modes as sm
from bhsm.systems.circulation_moving import Linked
from bhsm.systems.circulation_streams import response


@pytest.fixture(scope="module")
def branch():
    record = Path(__file__).resolve().parents[1]/"artifacts/systems/electron.json"
    a = Linked(json.loads(record.read_bytes()), 5)
    parent = response(a, a.lam/3)
    v, p, *_ = a.fields(parent[-1])
    s = 1+a.lam/3*parent[1][0]
    return a, parent, [se.column(a, j, v, p, s) for j in (1, 5, 9)]


def test_poisson_energy_for_a_single_harmonic(branch):
    a, _, _ = branch
    for k in (4, 8):
        # y^(k/2) times a linear polynomial orthogonal to the first mode.
        f = a.y**(k/2)*(a.y-(k+1)/(k+2))
        expected = a.w@(f*f)/((k+2)*(k+4))
        assert abs(se.green(a, f, k)-expected) < 1.e-15


def test_conserved_winding_and_distinct_contrast(branch):
    a, parent, modes = branch
    data = se.audit(a, parent)
    phase = np.linspace(0., 2*np.pi, 513)
    numbers = np.array([1., 5., 9.])
    for trial in data["trials"]:
        t = trial["weight"]
        for sign in (-1., 1.):
            weights = np.sqrt([t/2, 1-t, t/2])*[1., 1., sign]
            signal = sum(w*m[-1]*np.exp(1j*k*phase) for w, m, k in zip(weights, modes, numbers))
            winding = np.sum(np.angle(signal[1:]*signal[:-1].conj()))/(2*np.pi)
            assert abs(winding-5) < 1.e-10 and min(abs(signal)) > .5
            assert abs((weights**2)@numbers-5) < 1.e-12
            loss = sum(w**2*m[2] for w, m in zip(weights, modes))
            assert abs(1-loss-modes[1][2]-trial["contrast"]) < 1.e-9


def test_direct_superposition_and_coulomb_cost(branch):
    a, parent, modes = branch
    data = se.audit(a, parent)
    trial = data["trials"][-1]
    t = trial["weight"]
    for sign, label in [(-1., "opposed_change"), (1., "in_phase_change")]:
        weights = np.sqrt([t/2, 1-t, t/2])*[1., 1., sign]
        phase = 2*np.pi*np.arange(40)/40
        wave = sum(w*row[0][:, None, :]*np.exp(1j*n*phase)[None, :, None]
                   for row, w, n in zip(modes, weights, (1, 5, 9)))
        change = np.sum(abs(wave)**2, axis=2)-np.sum(modes[1][0]**2, axis=1)[:, None]
        co = np.fft.fft(change, axis=1)/len(phase)
        assert np.max(abs(co.imag)) < 1.e-12
        assert abs(a.w@co[:, 0]) < 1.e-12
        U = sum(se.green(a, co[:, j].real, j)*(2 if j else 1) for j in [0, 4, 8])
        fixed = (weights**2)@np.array([m[1] for m in modes])-modes[1][1]
        assert abs(fixed+.5*a.lam*U-trial[label]) < 1.e-11


def test_branch_inside_the_unlimited_tail_contour(branch):
    a, parent, _ = branch
    info = sm.contour(a.electron)
    c, _, _ = a.solve()
    fixed = (None, (np.zeros_like(a.y),), None, None, c)
    z, _ = sm.growing(sm.Spectrum(a, fixed, 4, order=13, photon=33))
    assert abs(z-complex(*info["center"])) < info["radius"]
    assert info["correction_bound"] < info["boundary_singular_floor"]
    assert info["center"][1]-info["radius"] > info["conditional_growth_floor"]
    assert not info["finite_inputs_interval_certified"]
