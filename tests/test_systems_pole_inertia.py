"""Exact checks on real, reduced dispersion jets. No physical pole assumed."""

from fractions import Fraction as Q
import json
from pathlib import Path

import pytest

from bhsm.systems.pole_inertia import audit, project


def saved():
    path = Path(__file__).parents[1]/"artifacts/systems/shared_response.json"
    return json.loads(path.read_bytes())["results"]


def test_replay_and_independent_scalar_elimination():
    data = saved()
    report = audit(data)
    assert json.dumps(report, sort_keys=True) == json.dumps(audit(data), sort_keys=True)
    assert report["physical_inertia"] is report["physical_moment"] is None
    assert report["conditional_local"]["log_tree_moment_magnitude_ratios"] == [
        ["-64", "-8"], ["35", "1"]]
    a, b = report["exact_control"].values()
    # E = sqrt((1+x)^2+p^2-2B) for the first control.
    assert (a["inertia_change"], a["moment_change"]) == ([["1"]], "-1")
    # Eliminating the second channel gives -(p+x)^2/(1+e).
    # Hence E_px=1, E_ppx=1, E_ppp=3, E_Bx=-1 and E_Bp=1.
    assert b["rest_momentum_change"] == ["-1"]
    assert b["inertia_change"] == [[str(-(1-3))]]
    assert b["moment_change"] == str(-(-1-1))
    assert b["energy_times_moment_change"] == "3"
    data["mass_magnetic"]["d_t"][0] += 1
    with pytest.raises(ValueError):
        audit(data)


def test_anisotropic_velocity_map():
    # E=m+v(x)p+1/2 p^T [[2,1],[1,2]] p+x*p1*p2-B*(2+3p1).
    jet = {(0, 0, 0, 0, 0): [[0]], (1, 0, 0, 0, 0): [[1]],
           (0, 0, 0, 2, 0): [[-1]], (0, 0, 0, 1, 1): [[-1]],
           (0, 0, 0, 0, 2): [[-1]], (0, 1, 0, 1, 1): [[-1]],
           (0, 1, 0, 1, 0): [[-1]], (0, 0, 1, 0, 0): [[2]],
           (0, 0, 1, 1, 0): [[3]]}
    result = project(jet, rest_energy=7, left=[-2], right=[5])
    assert result["kinetic_pairing"] == "-10"
    assert result["inertia"] == [["2/3", "-1/3"], ["-1/3", "2/3"]]
    assert result["rest_momentum_change"] == ["-2/3", "1/3"]
    assert result["inertia_change"] == [["4/9", "-5/9"], ["-5/9", "4/9"]]
    assert result["moment_change"] == "-2"


def test_moving_leg_and_kernel_rescaling_invariance():
    # Nonsymmetric left/right propagation. Multiplying every entry by
    # 2+3*e+4*x cannot change any root through the retained order.
    jet = {(0, 0, 0, 0): [[0, 0], [0, 2]], (1, 0, 0, 0): [[3, 0], [0, -2]],
           (0, 1, 0, 0): [[-1, 0], [3, 2]], (0, 0, 1, 0): [[1, 1], [0, 2]],
           (0, 0, 0, 1): [[0, 1], [2, 0]]}
    base = project(jet, rest_energy=1, left=[1, 0], right=[1, 0])
    assert base["inertia"] == [["3/2"]]
    scaled = {}
    for (a, x, b, p), matrix in jet.items():
        for i, j, factor in ((0, 0, 2), (1, 0, 3), (0, 1, 4)):
            target = scaled.setdefault((a+i, x+j, b, p), [[0, 0], [0, 0]])
            for row in range(2):
                for col in range(2):
                    target[row][col] += matrix[row][col]*factor
    check = project(scaled, rest_energy=1, left=[Q(1, 7), 0], right=[-4, 0])
    assert check.pop("kinetic_pairing") != base.pop("kinetic_pairing")
    assert check == base


@pytest.mark.parametrize("bad, error", [
    ({(1, 0, 0, 0): [[0]]}, ValueError),
    ({(0, 0, 0, 0): [[1]]}, ValueError),
    ({(0, 0, 0, 1): [[1]]}, ValueError),
    ({(0, 0, 0, 2): [[1]]}, ValueError),
    ({(0, 0, 0, 2): [[0]]}, ValueError),
    ({(0, 0, 0, 4): [[0]]}, ValueError),
    ({(0, 0, 0, 2): [[-0.5]]}, TypeError),
])
def test_reject_invalid_jets(bad, error):
    jet = {(0, 0, 0, 0): [[0]], (1, 0, 0, 0): [[1]], (0, 0, 0, 2): [[-1]]}
    with pytest.raises(error):
        project(jet | bad, rest_energy=1, left=[1], right=[1])


def test_reject_two_null_legs():
    jet = {(0, 0, 0, 0): [[0, 0], [0, 0]], (1, 0, 0, 0): [[1, 0], [0, 1]]}
    with pytest.raises(ValueError, match="singular"):
        project(jet, rest_energy=1, left=[1, 0], right=[1, 0])
