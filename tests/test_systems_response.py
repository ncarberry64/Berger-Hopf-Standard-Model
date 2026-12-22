"""Independent forward/reverse controls for the shared-response calculations."""
from fractions import Fraction as F
import json
from pathlib import Path
import subprocess
import sys

import numpy as np
import pytest
from sympy import Matrix

from bhsm.interface.ae4_mixed_event_response import solve_retarded_event_kkt_mixed_jet
from bhsm.systems.observable_response import mixed, recover
from bhsm.systems.shared_response import cell_release, family_audit, mass_magnetic_join

ROOT = Path(__file__).resolve().parents[1]
REPORT = json.loads((ROOT / "artifacts/systems/shared_response.json").read_bytes())
DATA = REPORT["results"]


def test_duals_and_unit_changes_in_a_rank_deficient_shared_system():
    a = [[1, 2, 0], [2, 4, 0], [1, 0, 1]]
    b = [3, 6, 5]
    p = [[1,0,0], [0,1,0], [0,0,1], [2,2,1]]
    out = recover(a, b, p)
    assert out["free_coordinates"] == 1
    assert len(out["determined_basis"]) == 3
    assert out["individual"][3]["value"] == "8"
    for cert in out["determined_basis"]:
        w, y = (Matrix(list(map(F, cert[key]))).T for key in ("weights", "equation_weights"))
        assert w*Matrix(p) == y*Matrix(a)
        assert (y*Matrix(b))[0] == F(cert["value"])
        assert F(cert["residual_gain_l1"]) == sum(map(abs, y))
    for i in range(3):
        h = Matrix(list(map(F, out["individual"][i]["unit_change"])))
        assert not any(Matrix(a)*h)
        assert (Matrix(p)*h)[i] == 1


def test_incompatible_and_approximate_rows_fail():
    with pytest.raises(ValueError, match="incompatible"):
        recover([[1], [2]], [2, 3], [[1]])
    with pytest.raises(TypeError):
        recover([[0.1]], [1], [[1]])
    assert recover([[0]], [0], [[1]])["individual"][0]["value"] is None
    assert recover([[0]], [0], [[0]])["individual"][0]["value"] == "0"


def test_moving_observation_of_singular_system():
    # Only x + u*y is known, including all derivatives. Its mixed
    # derivative is fixed even though x_uv itself is arbitrary.
    a = [[[1,0]], [[0,1]], [[0,0]], [[0,0]]]
    b = [[2],[3],[5],[7]]
    assert mixed(a, b, a)["individual"][0]["value"] == "7"
    frozen = [a[0], a[2], a[2], a[2]]
    assert mixed(a, b, frozen)["individual"][0]["value"] is None
    with pytest.raises(ValueError):
        mixed(a, b[:-1], a)


def test_unreduced_reverse_response_agrees_with_ae4_forward_schur_solve():
    # Differential of a moving observation with nonzero child, mixed
    # coupling, two parent components, and one moving constraint.
    parent = [[[5,1],[1,3]], [[1,0],[0,2]], [[0,-1],[-1,1]], [[2,0],[0,1]]]
    link = [[[1],[2]], [[0],[1]], [[1],[1]], [[-1],[2]]]
    child = [[[4]], [[1]], [[2]], [[-1]]]
    constraint = [[[1,0]], [[1,2]], [[1,1]], [[2,-1]]]
    source = [[3,1], [1,2], [5,0], [-2,5]]
    target = [[1], [2], [1], [3]]
    fwd = solve_retarded_event_kkt_mixed_jet(
        parent_jet=parent, coupling_jet=link, child_retarded_jet=child,
        response_jet=constraint, source_jet=source, response_target_jet=target)
    zero = np.zeros((1, 1), dtype=int)
    a = [np.block([[p,g,c.T], [g.T,ell,zero], [c,zero,zero]]).tolist()
         for p,g,ell,c in zip(*map(np.array, (parent,link,child,constraint)))]
    b = [[-x,-y,0,d[0]] for (x,y),d in zip(source,target)]
    probes = [[[1,2,3,0]], [[0,1,1,0]], [[2,0,3,-1]], [[-1,-1,1,1]]]
    got = mixed(a, b, probes)["individual"][0]["value"]
    state = np.column_stack([fwd[x] for x in (
        "parent_trace_jet","future_child_state_jet","response_multiplier_jet")])
    expected = sum(np.dot(row[0], x) for row,x in zip(probes, reversed(state)))
    assert float(F(got)) == pytest.approx(expected, rel=1e-12)


def test_family_weight_identities_and_minimax():
    f = DATA["family"]
    for (a,b), (u,s) in zip(f["cost_rows"],f["log_weights_on_u_t_and_s_b"]):
        assert 120*F(u)+48*F(s) == a and 64*F(u) == b
    z = f["candidate_only"]
    w = z["dual_contrast"]
    assert F(w[2],sum(map(abs,w))) == max(abs(F(x)) for x in z["signed_errors"]) == F(6,11)
    a = json.loads((ROOT/"docs/frozen_predictions.json").read_bytes())
    a["dressing_rule"]["factor"] = 1
    with pytest.raises(ValueError):
        family_audit(json.loads((ROOT/"artifacts/systems/baseline.json").read_bytes())["results"],a)


def test_mass_and_magnetic_observation_and_free_transverse_term():
    f, l = DATA["family"], DATA["lepton"]
    joined = mass_magnetic_join(f, l)
    assert F(joined["determinant_lower_R_C2"]) > 549
    for k in (0, 1):
        a, b = [F(pair[k]) for pair in joined["muon_C2_row_bounds"]]
        x, y = recover([[216,0],[a,b]], [0,b], [[1,0],[0,1]])["individual"]
        assert (x["value"],y["value"]) == ("0","1")
        result = recover([[216,0,0],[a,b,1]], [0,b], [[0,1,0]])
        assert result["individual"][0]["value"] is None
    with pytest.raises(ValueError):
        mass_magnetic_join(f, dict(l, order=["e","mu","tau"]))


def test_open_cell_trace_and_shear():
    c = DATA["matter_cycle"]
    assert c["isotropic"]["individual"][0]["value"] == "3"
    shear = c["same_trace_with_shear"]["individual"][0]
    assert shear == dict(value=None, unit_change=["0","0","0","2","0","0","1"])
    assert c["shear_plus_diagonal_probe"]["individual"][0]["value"] == "4"
    # No motion information is needed for a cell without work.
    zero = [[0]*3]*3
    args = dict(volume=3, density_rate="2/3", net_in=1)
    assert cell_release([], zero, **args)["individual"][0]["value"] == "1"
    with pytest.raises(ValueError):
        cell_release([((1,0,0),1), ((2,0,0),3)], zero, **args)
    with pytest.raises(ValueError):
        cell_release([], [[0,1,0],[0,0,0],[0,0,0]], **args)


def test_portable_replay_and_claim_boundaries(tmp_path):
    result = subprocess.check_output([sys.executable, "-B", str(ROOT/"scripts/bhsm_response.py"),
                                      "--json"], cwd=tmp_path)
    assert json.loads(result) == REPORT
    assert REPORT["physical_prediction"] is REPORT["common_physical_state_selected"] is False
    assert DATA["boundary"]["physical_terminal_load"] is None
    assert DATA["neutral"]["physical_retarded_response"] is None
    assert DATA["mass_magnetic"]["physical_moment"] is None
    assert DATA["motion_light"]["empirical_reference"] is None
