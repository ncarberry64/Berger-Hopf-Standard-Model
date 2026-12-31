"""The common inputs, response ordering and distinct regimes of the transition study."""
from copy import deepcopy
from fractions import Fraction as Q
import json
from math import sqrt

import pytest

from scripts import bhsm_transitions as study
from bhsm.systems import transition_crossing


@pytest.fixture(scope="module")
def saved():
    return study.audit()


def test_replay_and_claim_boundary(saved):
    assert study.encode(saved) == (study.ROOT/study.OUTPUT).read_bytes().replace(b"\r\n", b"\n")
    assert not saved["formal_promotion"] and not saved["physical_prediction"]
    assert set(saved["results"]) == set(study.SECTIONS)
    assert not any(v["physical_prediction"] for v in saved["results"].values())
    assert not saved["results"]["joint"]["cap_response_inserted_as_constant_contact"]
    assert not saved["results"]["motion"]["omitted_channel_leakage_controlled"]


def test_pin(tmp_path):
    target = tmp_path/study.SOURCE
    target.parent.mkdir(parents=True)
    target.write_text("{}")
    with pytest.raises(ValueError, match="weak record"):
        study.audit(tmp_path)


def test_wrong_domain(saved):
    weak = json.loads((study.ROOT/study.SOURCE).read_bytes())
    changed = deepcopy(saved["results"])
    changed.pop("joint")
    changed["kernel"]["parent_factor_determined"] = True
    with pytest.raises(ValueError, match="validity domains"):
        study.integrate(weak, changed)
    changed["kernel"]["enclosure"]["dressed_longitudinal_pole_q2_open"][1] = "9.3"
    with pytest.raises(ValueError, match="pole domain"):
        transition_crossing.audit(weak, changed["kernel"])


def test_earlier_crossing_for_either_path(saved):
    weak = json.loads((study.ROOT/study.SOURCE).read_bytes())["results"]
    bounds = saved["results"]["crossing"]["heavy_longitudinal_crossing_vR_open"]
    for key, row in weak["levels"]["channels"].items():
        parent = key.split("_")[0]
        y = float(Q(weak["rates"]["inputs_Y"][parent]))
        lo, hi = bounds[parent]
        assert float(row["first_vR"]) > hi
        for q in [3, 4, 6, 8.8]:
            assert lo < sqrt(2*(q+3*sqrt(q)))/y < hi
    assert set(bounds) == {"tau", "mu"}


@pytest.mark.parametrize("power", [0, 6])
def test_invert_signed_projection_with_common_alpha(saved, power):
    channels = saved["results"]["kernel"]["channels"]
    b = {}
    for key in ("mu_e", "tau_e"):
        e = channels[key]
        alpha = Q(7, 3)*(4/Q(e["four_over_vR_squared"]))**(power//2)
        c, d = Q(e["c"]), Q(e["d"])
        l = Q(e["shooting_L_N"][0])
        factor = (1-c*alpha*l)/(1-d*alpha*l)
        b[key] = transition_crossing.normalized_suppression(factor, c/d)
    ratio = b["mu_e"]/b["tau_e"]
    if power == 0:
        assert Q(".0021") < ratio < Q(".0062")
    else:
        assert 45000 < ratio < 131000
