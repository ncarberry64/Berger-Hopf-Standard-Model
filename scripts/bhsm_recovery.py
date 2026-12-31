"""Joint launch and local winding during initial recovery after 7fc5330e."""
import argparse
from fractions import Fraction as Q
from hashlib import sha256
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/"src"))

from bhsm.systems import (recovery_joint, recovery_margin, recovery_metric,
                          recovery_pressure, recovery_scalar, recovery_weights)
from bhsm.systems.gap_metric import require

BASE = Path("artifacts/systems")
OUTPUT = BASE/"recovery.json"
SAVED = "d9329c2c51944b45d97b13fd89b5506516be8e05a6d51d036c9df0d2f49c05c3"
BASELINE = "94e834f4cd266ebeada4572267946599643694c462f35b21cae7cceadd049dbe"


def inputs(root):
    digests = {}

    def read(key, digest):
        rel = BASE/(key+".json")
        raw = (root/rel).read_bytes().replace(b"\r\n", b"\n")
        require(sha256(raw).hexdigest() == digest, "changed input "+key)
        digests[rel.as_posix()] = digest
        return json.loads(raw)

    saved = read("restoration", SAVED)
    earlier = [read(k, saved["inputs_sha256_lf"][(BASE/(k+".json")).as_posix()])
               for k in ("induction", "parent_response", "finite_surface")]
    return (saved, *earlier, read("baseline", BASELINE)), digests


def audit(root):
    items, hashes = inputs(root)
    saved = items[0]
    metric = recovery_metric.audit(*items[:4])
    scalar = recovery_scalar.audit(*items)
    joint = recovery_joint.audit(*items)
    weights = recovery_weights.audit(*items)
    margin = recovery_margin.audit(*items[:4])
    pressure = recovery_pressure.audit(*items)
    bounds = joint["continuum"]
    lo, hi = map(Q, bounds["outward_gamma_range_closed"])
    wlo, whi = map(Q, weights["nonlinear"]["gamma_closed"])
    require(wlo <= lo < hi <= whi and Q(weights["nonlinear"]["derivative_in_s_strictly_below"]) < 0,
            "no common response range")
    require(pressure["example_if_same_projected_trace"]["R0_pressure"] == scalar["equal_weights"]["trace"]
            and scalar["longitudinal_energy_ratio"] == "16/15", "different neutral controls")
    require(Q(bounds["nonlinear_initial_Dirac_budget_below"]) < Q(margin["limits"]["Dirac_disturbance"])
            and Q(bounds["nonlinear_initial_Maxwell_metric_budget_below"])
            < Q(margin["limits"]["Maxwell_disturbance_with_one_derivative"]),
            "initial field budgets")
    return {
        "checkpoint": "7fc5330eb7b9eab9405365ac6931a21b379cdb8c",
        "inputs_sha256_lf": hashes, "reference_action": saved["reference_action"],
        "scope": "Local recovery in the intrinsic system, with separate folded material compatibility test",
        "results": {"scalar": scalar, "metric_control": metric, "combined_launch": joint,
                    "relative_weights": weights, "finite_time": margin, "material": pressure},
        "joint_conclusion": {
            "preserves_degree": -1, "s_interval_open": saved["results"]["weights"]["degree_minus_one_open_interval"],
            "gamma_closed": bounds["outward_gamma_range_closed"],
            "initial_relative_weight_error_decreases": True,
            "assumes_common_smooth_development": True,
            "duration": "some common positive time, no numerical duration claimed",
            "full_return_established": False,
        },
        "open": ["physical coupling and reference prescription",
                 "control of the evolving metric and neutral response throughout recovery",
                 "motion and pressure of the higher-dimensional material at both poles",
                 "a localized charged electron and repeated recovery"],
        "parent_solved": False, "physical_electron_derived": False, "formal_promotion": False,
        "physical_prediction": False,
    }


def encode(root):
    return (json.dumps(audit(root), sort_keys=True, indent=2, allow_nan=False)+"\n").encode()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--check", action="store_true")
    group.add_argument("--write", action="store_true")
    args = parser.parse_args()
    payload = encode(ROOT)
    if args.check or args.write:
        require(encode(ROOT) == payload, "nonrepeatable recovery record")
        if args.write:
            (ROOT/OUTPUT).write_bytes(payload)
        require((ROOT/OUTPUT).read_bytes().replace(b"\r\n", b"\n") == payload, "recovery record differs")
        print("Verified", OUTPUT.as_posix())
    else:
        print(payload.decode(), end="")
