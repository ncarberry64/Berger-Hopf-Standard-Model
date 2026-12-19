"""Independent propagation checks for the conditional source-moment inverse."""

from fractions import Fraction as Q
import json
from pathlib import Path

import numpy as np
import pytest

from bhsm.interface.completion.dtn_heat_kernel_neutrino_kill_screen_v14_57 import (
    diagnostic_bundle, effective_wake_generator,
)
from bhsm.systems.neutral_response import audit, chain_inverse, loss_inverse, source_moments
from neutral_bridge_pmns_source import neutral_operator


def baseline():
    path = Path(__file__).resolve().parents[1] / "artifacts/systems/baseline.json"
    return json.loads(path.read_text(encoding="utf-8"))["results"]


def test_saved_replay():
    data = baseline()
    record = audit(data)
    assert json.loads(json.dumps(record)) == audit(baseline())
    assert not record["physical_prediction"] and record["physical_retarded_response"] is None
    assert record["self_energy_m0_m1_m2"] == ["1/9", "1/3", "325/324"]
    assert record["loss_t2_t4"] == ["1/9", "-341/3888"]
    assert record["slot2_appearance_t4"] == "1/1296"
    assert record["source_gram_determinant"] == "1/2916"
    assert record["recovered_squared_01_12_gap10"] == ["1/9", "1/36", "9"]
    data["capture"]["historical_modes"].reverse()
    with pytest.raises(ValueError, match="slot"):
        audit(data)


@pytest.mark.parametrize("h", [
    neutral_operator(),
    ((3, 1, -2), (1, -5, 7), (-2, 7, 2)),
    ((2, 0, 0), (0, 4, -7), (0, -7, 9)),
])
def test_direct_taylor_and_resolvent_on_noncentered_generators(h):
    # Direct expansion of |exp(-itH)[0,0]|², independent of the Schur reduction.
    h = np.array(h, dtype=object) * Q(1)
    r = [np.linalg.matrix_power(h, order)[0, 0] for order in range(1, 5)]
    loss = r[1] - r[0]**2, -r[3]/12 + r[0]*r[2]/3 - r[1]**2/4
    m = source_moments(h)
    assert m.loss == loss
    assert loss_inverse(*loss) == (m.m0, m.m2, m.m1**2 + m.gram)
    v = h[1:, 0]
    d = h[1:, 1:] - np.eye(2, dtype=int) * h[0, 0]
    assert [v @ np.linalg.matrix_power(d, i) @ v for i in range(3)] == [m.m0, m.m1, m.m2]


def test_loss_is_insufficient_even_to_count_accessible_slots():
    two = source_moments(((0, 1, 0), (1, 1, 0), (0, 0, 2)))
    three = source_moments(((0, 1, 0), (1, 0, 1), (0, 1, 2)))
    assert two.loss == three.loss and two.gram == 0 < three.gram
    assert two.m1**2 == loss_inverse(*two.loss)[2] and three.m1 == 0
    assert chain_inverse(*two.loss, 0, 0) == (1, 0, 1)
    assert chain_inverse(*three.loss, 0, "1/4") == (1, 1, 0)
    # The far diagonal and edge signs remain invisible at these orders.
    assert source_moments(((0, -1, 0), (-1, 0, -1), (0, -1, 99))) == three


def test_dark_source_and_impossible_jets():
    assert chain_inverse(0, 0, 0, 0) == (0, None, None)
    for args in [(-1, 0), (0, -1), (1, 0)]:
        with pytest.raises(ValueError):
            loss_inverse(*args)
    with pytest.raises(ValueError):
        chain_inverse(1, "-1/3", 0, 1)
    with pytest.raises(ValueError):
        source_moments(((0, 0, 0), (1, 1, 0), (0, 0, 0)))
    with pytest.raises(TypeError):
        loss_inverse(1.0, -1)


def test_general_wake_fixture_violates_chain_support():
    # v14.57's synthetic generator has a direct complex 02 channel.
    h = effective_wake_generator(diagnostic_bundle())
    assert abs(h[2, 0]) > 0
    with pytest.raises(ValueError, match="chain"):
        chain_inverse(1, -1, str(abs(h[2, 0])**2), 0)
