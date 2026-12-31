"""Reproduce the BHSM shared weak interaction study, from 748f1dd9."""
import argparse
from fractions import Fraction as Q
from hashlib import sha256
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/"src"))

from bhsm.systems import (stationary_action, weak_history, weak_inverse, weak_levels,
                          weak_matching, weak_mixing, weak_rates)
from bhsm.systems.gap_metric import require

OUT = Path("artifacts/systems/weak.json")
LOCAL = Path("artifacts/systems/stationary_action.json")
MATRIX = "artifacts/BHSM_PHYSICAL_COMPLETENESS_MATRIX.json"
CURRENT = "artifacts/action_extension/BHSM_AE31_C2_COEXACT_SU2L_CHARGED_CURRENT.json"
PINS = {
    MATRIX: "bc0af92247c5fa736765b8faec5838e97baaa3f7f9553e412fc052ed2e42e90f",
    "artifacts/systems/baseline.json": "94e834f4cd266ebeada4572267946599643694c462f35b21cae7cceadd049dbe",
    "artifacts/systems/state_response.json": "39ef60cd030a01fd0b13f1763b8a6b3ba16f39a1343e15354125da03a56b4759",
    "artifacts/systems/slice_path.json": "c0032f52677271fba63bc9b7a210883657849815773babe391c57f365144a3a0",
    LOCAL.as_posix(): "64af20a84957801846ad36539a97c3cbd126ce6b7ff57ad40748de48e7f59748",
    **weak_mixing.INPUTS,
}

# These links document conditional use. They never change a release classification.
SUPPORT = {
    "UNIVERSAL_ACTION_EXPANSION": ["local"],
    "RETAINED_SM_COMPONENT_ATTACHMENT": ["matching", "mixing"],
    "UNIVERSAL_QUADRATIC_SPECTRUM_AND_PROPAGATORS": ["local", "levels"],
    "UNIVERSAL_CUBIC_AND_QUARTIC_VERTEX_GENERATOR": ["local"],
    "STANDARD_MODEL_GAUGE_VERTEX_TENSORS": ["matching"],
    "ACTION_OWNED_YUKAWA_MASS_AND_MIXING": ["mixing", "rates"],
    "UNIVERSAL_GF_SCALE_MAP": ["matching", "inverse"],
    "PARTICLE_STABILITY_AND_DECAYS": ["levels", "rates", "history"],
    "COLLISION_AND_SCATTERING_PREDICTION": ["rates", "inverse"],
    "BENCHMARK_OBSERVABLE_SUITE": ["rates", "inverse"],
}


def load(root, path):
    raw = (root/path).read_bytes().replace(b"\r\n", b"\n")
    require(sha256(raw).hexdigest() == PINS[path], "changed input "+path)
    return json.loads(raw)


def release_rows(matrix, baseline, results):
    rows = {}
    for row in matrix["records"]:
        key = row["id"]
        links = SUPPORT.get(key, [])
        require(key not in rows and row["prediction_classification"] == "OPEN_INTERNAL_BLOCKER"
                and not row["physical_prediction_materialized"]
                and all(not results[part]["physical_prediction"] for part in links),
                "review physical classification "+key)
        rows[key] = {"conditional_checks": links, "promotion_gate": row["promotion_gate"],
                     "classification": row["prediction_classification"]}
    require(len(rows) == 18 and SUPPORT.keys() <= rows.keys()
            and {k: v["classification"] for k, v in rows.items()} == baseline["release_classifications"]
            and not matrix["FULL_BHSM_COMPLETE"], "physical matrix changed")
    return rows


def audit(root=ROOT):
    baseline = load(root, "artifacts/systems/baseline.json")
    state = load(root, "artifacts/systems/state_response.json")
    path = load(root, "artifacts/systems/slice_path.json")
    require(all(PINS[k] == state["inputs_sha256_lf"][k]
                for k in ("artifacts/systems/baseline.json", "artifacts/systems/slice_path.json")),
            "mismatched history")
    local = load(root, LOCAL.as_posix())
    require(local["sha256"] == stationary_action.SHA256 and local["archive"] == stationary_action.ARCHIVE
            and local["node_count"] == 371 and local["velocity_fourth_sign_reversed_at_each_node"]
            and local["sampled_extrema"]["S4_lifted"]["maximum"][-1] < 0
            < local["sampled_extrema"]["S4"]["minimum"][-1]
            and not local["applicable_to_weak_couplings_without_attachment"]
            and not local["history_and_seam_assembled"], "local action scope")
    matching, mixing = weak_matching.audit(), weak_mixing.audit(root)
    current = load(root, CURRENT)
    rep = current["representation_attachment"]
    require(rep["three_family_trace_Tminus_Tplus"] == matching["retained"]["charged_current_count"]
            and rep["family_action"] == "I3" and not rep["independent_family_matrix_inserted"]
            and current["action_version"] == "BHSM-AE-3.1.0" and not mixing["physical_CKM"],
            "retained current")
    rates = weak_rates.audit(baseline, matching)
    levels = weak_levels.audit(baseline, matching, state)
    history = weak_history.audit(baseline, matching, state, path, levels)
    inverse = weak_inverse.audit(rates)
    require(levels["channels"].keys() == history["channels"].keys() == rates["channels"].keys()
            and all(Q(levels["channels"][key]["first_MR_squared"]) ==
                    weak_levels.threshold2(Q(entry["r"])) for key, entry in rates["channels"].items()),
            "common mass ratios")
    results = dict(local=local, matching=matching, mixing=mixing, rates=rates,
                   inverse=inverse, levels=levels, history=history)
    return {
        "checkpoint": "748f1dd9609b8ba8b8d4b2f5978eab387300afcf",
        "scope": "AE2 local action and separate conditional AE3.1 tree exchange",
        "inputs_sha256_lf": PINS, "results": results,
        "requirements": release_rows(load(root, MATRIX), baseline, results),
        "open": ["single matched action, history and charged propagator",
                 "normalized physical states and zero-momentum limit",
                 "finite-volume to continuum limit and complete channels"],
        "empirical_reference": None, "relative_error": None,
        "physical_prediction": False, "formal_promotion": False, "FULL_BHSM_COMPLETE": False,
    }


def encode(data):
    return (json.dumps(data, indent=2, sort_keys=True, allow_nan=False)+"\n").encode()


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    mode = ap.add_mutually_exclusive_group()
    mode.add_argument("--write", action="store_true")
    mode.add_argument("--check", action="store_true")
    ap.add_argument("--recompute-action", action="store_true",
                    help="also verify the separate AE2 local record from the full checkout with JAX")
    ap.add_argument("--section", choices=["local", "matching", "mixing", "rates", "inverse",
                                          "levels", "history", "requirements"])
    args = ap.parse_args()
    if args.recompute_action:
        built = encode(stationary_action.audit(ROOT))
        require(built == encode(stationary_action.audit(ROOT)), "local action changed between runs")
        require(sha256(built).hexdigest() == PINS[LOCAL.as_posix()], "local action digest")
        if args.write:
            (ROOT/LOCAL).write_bytes(built)
        require(built == (ROOT/LOCAL).read_bytes().replace(b"\r\n", b"\n"), "local action mismatch")
    result = audit()
    raw = encode(result)
    if args.write or args.check:
        require(raw == encode(audit()), "weak study changed between runs")
        if args.write:
            (ROOT/OUT).write_bytes(raw)
        require(raw == (ROOT/OUT).read_bytes().replace(b"\r\n", b"\n"), "weak study mismatch")
        print("Verified", OUT.as_posix())
    if args.section:
        print(encode(result["requirements"] if args.section == "requirements"
                     else result["results"][args.section]).decode())
    elif not (args.check or args.write):
        print("Conditional results:", ", ".join(result["results"]))
        print("18 open physical requirements. No physical predictions issued.")


if __name__ == "__main__":
    main()
