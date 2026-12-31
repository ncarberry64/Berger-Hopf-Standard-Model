"""Cross-check the earlier BHSM mass records without solving any trajectories."""
import json
from math import exp, log
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


def read(path):
    return json.loads((ROOT / path).read_bytes())


MUON = read("artifacts/systems/operation_muon_family_pauli_20261215.json")
HISTORY = read("docs/BHSM_COMPLETION_GAP_CLOSURE_V2.json")["lepton_eta"]
CANDIDATE = HISTORY["preferred_candidate"]
KEYS = ("e_tau", "mu_tau")
TREE = tuple(float(MUON["family"][key]) for key in KEYS)
SCREEN = tuple(CANDIDATE[key + "_prediction"] for key in KEYS)
REFERENCE = tuple(float(MUON["post_comparison"][key]) for key in KEYS)


def test_intrinsic_action_and_archived_comparisons_share_the_tree_ratios():
    action = read("artifacts/action_extension/BHSM_AE31_C2_INTRINSIC_M4_LEPTON_ACTION.json")
    tree = action["conditional_tree_mass_operator"]
    tau, mu, e = tree["eigenvalues_GeV_heavy_middle_light"]
    assert (e / tau, mu / tau) == pytest.approx(TREE, rel=2e-14, abs=0)
    bare = next(row for row in HISTORY["rows"] if row["candidate"] == "baseline_no_dressing")
    for key, t, s, p in zip(KEYS, TREE, SCREEN, REFERENCE):
        assert bare[key + "_prediction"] == pytest.approx(t, rel=2e-14, abs=0)
        assert t > p > s
        assert t / p - 1 == pytest.approx(bare[key + "_relative_error"])
        assert 1 - s / p == pytest.approx(CANDIDATE[key + "_relative_error"])
    ratios = [mu / e for e, mu in (TREE, SCREEN, REFERENCE)]
    assert ratios == pytest.approx([202.072911, 207.570294, 206.768283], abs=5e-7)


def test_historical_mode_costs_and_pole_check():
    assert CANDIDATE["candidate"] == "screened_8alpha_over_9pi"
    assert CANDIDATE["candidate_only"] and not CANDIDATE["derived"]
    costs = [(k - 2*j)**2 + j**2 for k, j in reversed(MUON["family"]["slots"])]
    assert costs == [18, 5, 0]
    eta = CANDIDATE["eta_l"]
    ze, zm = [s / t for s, t in zip(SCREEN, TREE)]
    assert (ze, zm) == pytest.approx([exp(-eta*n) for n in costs[:2]], rel=2e-14)
    assert ze / zm**9 == pytest.approx(exp(27*eta), rel=2e-14)
    assert exp(27*eta) == pytest.approx(1.057330851, abs=5e-10)

    pole = read("artifacts/action_extension/BHSM_AE31_CHARGED_LEPTON_POLE_DRESSING_INVARIANT.json")
    target = pole["frozen_on_shell_reference_target"]["required_multiplicative_dressing_invariant"]
    le, lm = [log(t / p) for t, p in zip(TREE, REFERENCE)]
    assert exp(9*lm - le) == pytest.approx(target, rel=2e-14)
    assert le / lm == pytest.approx(3.2471934, abs=5e-8)
    assert le / lm < costs[0] / costs[1]


@pytest.mark.parametrize("part,expected", [("total", 0.93935), ("parent_with_coupling", 0.94028)])
def test_saved_parent_cannot_supply_the_remainder_by_direct_addition(part, expected):
    stationary = read("artifacts/systems/parent_energy.json")["results"]["stationary"]
    e, mu, tau = [stationary["cases"][f][part] - stationary["empty"][part]
                  for f in ("e", "mu", "tau")]
    # Renormalizing to tau changes the direction when the starting ratios change.
    a, b = e - SCREEN[0]*tau, mu - SCREEN[1]*tau
    assert 0 < b < a
    assert b / a == pytest.approx(expected, abs=5e-6)
    de, dm = [p - s for p, s in zip(REFERENCE, SCREEN)]
    assert 0 < de < dm
    assert dm / de == pytest.approx(5.31438, abs=5e-6)
