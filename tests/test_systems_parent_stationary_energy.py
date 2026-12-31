"""Tests of the stationary parent and its zero-excitation reference."""
import json
from pathlib import Path

import numpy as np
import pytest

from bhsm.systems import parent_stationary_energy as study
from bhsm.systems.organize_cost import Reduced


@pytest.fixture(scope="module")
def inputs():
    folder = Path(__file__).resolve().parents[1]/"artifacts"/"systems"
    return [json.loads((folder/(name+".json")).read_bytes())
            for name in ("electron", "operation_muon_family_pauli_20261215")]


def test_empty_requires_removing_the_compensation(inputs):
    empty = study.model(inputs[0], 1.5, empty=True)
    zero = np.zeros(empty.layer.size)
    assert all(x == 0 for x in study.ledger(empty, zero, occupied=False).values())
    wrong = study.model(inputs[0], 1.5)
    assert wrong.minimum(zero, np.zeros(7)) > .02
    with pytest.raises(ValueError, match="angular inventory"):
        study.ledger(wrong, zero, occupied=False)


def test_recovered_raw_stress_and_two_sided_saddle(inputs):
    response = study.model(inputs[0], .09)
    layer = response.layer
    reduced = Reduced(layer)
    state, level = study.solve(response)
    result = study.ledger(response, state)
    assert reduced.cost(state) == pytest.approx(result["total"], abs=1.e-11)
    assert result["tensor_net"] < 0 < result["material"]
    assert result["relative_flex_norm"] > 0 > result["coordinate_rate"]
    # Keep the norm and angular inventory, change the imaginary part of the column.
    energies, basis = np.linalg.eigh(layer.r.base)
    x = state[:len(energies)]
    for i in [0, -1]:
        trial = state.copy()
        trial[:len(x)] *= np.sqrt(1-1.e-6)
        trial[len(x):2*len(x)] = .001*basis[:, i]
        assert (reduced.cost(trial)-result["total"])*(energies[i]-level) > 0


def test_uniform_free_projector_estimate(inputs):
    archive = study.saved()
    bound = study.branch_bound(inputs[0], archive)
    response = study.model(inputs[0], 1.501)
    layer = response.layer
    levels = study.Levels(layer)
    e = layer.r.base
    state = np.zeros(layer.size)
    c = layer.r.a.seed
    state[:len(c)] = c
    potential = study.matrix(response, levels, state)
    assert np.linalg.norm(potential, 2) < .034
    lo, hi = np.zeros_like(state), np.zeros_like(state)
    lo[0], hi[layer.r.a.m] = 1., 1.
    interp = c[0]**2*study.matrix(response, levels, lo)
    interp += c[layer.r.a.m]**2*study.matrix(response, levels, hi)
    assert np.max(abs(interp-potential)) < 1.e-13
    state, level = study.solve(response)
    x = state[:len(c)]
    w = np.roll(x, len(c)//2)
    v = study.matrix(response, levels, state)
    assert level*(w@x) == pytest.approx(1.501+w@v@x, abs=1.e-11)
    assert np.linalg.norm(v, 2) < bound["potential_norm_upper"]
    assert np.max(abs((e+v)@x-level*x)) < 1.e-10


def test_embedded_energies_and_held_out_spacing(inputs):
    result = study.audit(*inputs)
    values = result["cases"]
    assert 13.027 < values["e"]["total"] < 13.028
    assert values["tau"]["total"] > values["mu"]["total"] > values["e"]["total"]
    assert 1.e-6 < result["mu_minus_e"]["parent_difference"] < 1.1e-6
    assert 1 < result["mu_minus_e"]["representative_ratio"] < 1.0001
    energies = [3.21*values[k]["total"]-.4 for k in ("e", "mu", "tau")]
    assert np.diff(energies)[0]/np.diff(energies)[1] == pytest.approx(result["spacing"], abs=1.e-8)
    assert result["spacing"] < result["spacing_upper"] < .062
    assert not any(result[k] for k in ("physical_prediction", "pole_mass_derived",
                                       "global_minimum", "stability_derived"))
