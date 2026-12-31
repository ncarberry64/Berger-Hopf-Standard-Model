"""Check the packed force against the original pressure Hamiltonians."""
import json
from pathlib import Path

import numpy as np
import pytest

from bhsm.systems import recirc_loop, transfer_rays
from bhsm.systems.directional_vertices import Strain, frames
from bhsm.systems.opposing_pair import Pair
from bhsm.systems.preparation_force import Stresses


@pytest.fixture(scope="module", params=[6, 12])
def sample(request):
    root = Path(__file__).resolve().parents[1]
    e = json.loads((root/"artifacts/systems/electron.json").read_bytes())
    pair = Pair(e, recirc_loop.model(*transfer_rays.stationary(e), degree=5), request.param)
    return pair, Stresses(pair)


def test_pressure_and_all_four_flows(sample):
    pair, stress = sample
    rows = [Strain(pair.r, g) for g in frames(pair.r.a, 2)[2]]
    rng = np.random.default_rng(49)
    states = [pair.solve()[0], pair.initial("neutral")[0], rng.normal(size=pair.size)*.003]
    states[-1][:2*pair.r.size] *= 28.
    for x in states:
        jets = [row.jet(x) for row in rows]
        for d in [*np.eye(4), rng.normal(size=4)]:
            pressure, flow = stress.evaluate(x, d)
            assert max(abs(pressure+stress.reference-np.array([j[0] for j in jets]))) < 1.e-10
            assert max(abs(flow-d@np.array([j[1] for j in jets]))) < 1.e-10
    assert max(abs(stress.evaluate(states[0], np.zeros(4))[0])) < 1.e-11


def test_charged_work(sample):
    pair, stress = sample
    rng = np.random.default_rng(123)
    state = pair.initial("neutral")[0]+rng.normal(size=pair.size)*.002
    direction = rng.normal(size=pair.size)
    direction /= np.linalg.norm(direction)
    d = rng.normal(size=4)
    _, flow = stress.evaluate(state, d)
    dx, dy, dp, dv = pair.r.unpack(flow)
    x, y, p, v = pair.r.unpack(direction)
    gradient = 4*(dx@y-dy@x)+2/pair.r.a.lam*(dp@v-dv@p)
    eps = 1.e-5
    step = (stress.evaluate(state+eps*direction, d)[0]
            -stress.evaluate(state-eps*direction, d)[0])/(2*eps)
    assert d@step == pytest.approx(gradient, rel=1.e-8, abs=1.e-8)
