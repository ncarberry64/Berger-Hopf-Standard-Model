"""Independent launch checks from spatial spinors, Gauss data and level projections."""
from itertools import product
import json
from pathlib import Path

import numpy as np
import pytest

from bhsm.systems.induction_winding import audit, data
from bhsm.systems.parent_excited import texture, rest


FOLDER = Path(__file__).resolve().parents[1]/"artifacts/systems"
INPUTS = [json.loads((FOLDER/(name+".json")).read_bytes())
          for name in ("induction", "parent_response", "finite_surface")]
MU = float(INPUTS[0]["mu0"])
# Equal masses on the eight axes and sixteen hypercube points integrate
# sphere polynomials through degree five exactly.
POINTS = np.concatenate([np.eye(4), -np.eye(4), np.array(list(product((-1., 1.), repeat=4)))/2])
T = np.array([texture(w) for w in POINTS])
X = -POINTS[:, 3]
LAM = 1/(32*np.pi**2)


def test_degree_thresholds_from_minimum_singular_values():
    row = data(MU, 0)
    half = MU/2*(1/np.hypot(1.5, MU)-1/np.hypot(2.5, MU))
    for s in (row["lower"], -half, 0, half, row["upper"], MU/4):
        a = rest(1.5, MU)*np.sqrt((1+s)/2)
        b = rest(2.5, MU)*np.sqrt((1-s)/2)
        values = [np.linalg.svd(u*np.eye(2)+v*T, compute_uv=False).min()
                  for u, v in zip(a, b)]
        np.testing.assert_allclose(values, abs(abs(a)-abs(b)), atol=1.e-15)
        predicted = None if min(values) < 1.e-15 else int(abs(a[0]) < abs(b[0]))-int(abs(a[1]) < abs(b[1]))
        assert data(MU, s)["degree"] == predicted
    assert [data(MU, s)["degree"] for s in (-half, half)] == [0, -1]
    assert data(MU, half)["charge_dipole"] == data(MU, -half)["charge_dipole"]


@pytest.mark.parametrize("s", [0., MU/30, MU/4, .3])
def test_full_initial_level_acceleration(s):
    p = (1+s)/2
    c = np.array([np.sqrt(p)*rest(1.5, MU), np.sqrt(1-p)*rest(2.5, MU)])
    H = np.array([[[MU, -k], [-k, -MU]] for k in [1.5, 2.5]])
    spin = np.stack([np.broadcast_to([1., 0.], T[:, :, 0].shape), T[:, :, 0]], axis=1)
    psi = np.einsum("nlk,lr->nrk", spin, c)
    # For both spins the density is constant plus the same first harmonic.
    density = np.sum(abs(psi)**2, axis=(1, 2))
    signed = 4*(density-1)
    v = LAM*signed/3
    Hc = np.einsum("lij,lj->li", H, c)
    hpsi = np.einsum("nlk,lr->nrk", spin, Hc)+v[:, None, None]*psi
    def project(y):
        return np.einsum("nlk,nrk->lr", spin.conj(), y)/len(X)
    d = -1j*project(hpsi)
    dd = -np.einsum("lij,lj->li", H, project(hpsi))-project(v[:, None, None]*hpsi)
    acc = 2*np.sum(abs(d)**2+np.real(c*dd), axis=1)
    trial = data(MU, s)
    assert -acc.sum() == pytest.approx(trial["loss_acceleration"], abs=2.e-14)
    assert acc[0]-acc[1]-s*acc.sum() == pytest.approx(trial["normalized_weight_acceleration"],
                                                     abs=2.e-14)


def test_constant_energy_path_and_pressure():
    for s in np.linspace(0, MU/4, 11):
        trial = data(MU, s)
        velocity = np.column_stack([np.zeros(len(X)), POINTS[:, 2], -POINTS[:, 1], np.zeros(len(X))])
        field = trial["constant_energy_field"]*velocity*X[:, None]
        gradient = np.array([0., 0., 0., -1.])-X[:, None]*POINTS
        np.testing.assert_allclose((gradient*field).sum(axis=1), 0, atol=1.e-15)
        power = np.mean(np.sum(field**2, axis=1))/(2*LAM)
        assert trial["R_energy"]+power == pytest.approx(data(MU, 0)["R_energy"], abs=4.e-15)
        assert trial["R_pressure_trace"]+power == pytest.approx(
            data(MU, 0)["R_pressure_trace"]-trial["constant_energy_trace_drop"], abs=5.e-15)


def test_review_scope():
    result = audit(*INPUTS)
    assert result["short_interval"]["duration"] == "1/2000"
    assert not any(result[k] for k in ("physical_prediction", "sustained_restoration_proved",
                                       "dynamical_transition_proved"))
